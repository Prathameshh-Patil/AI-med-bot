"""
Chat router for healthcare chatbot endpoints.
Implements hybrid RAG + LLM pipeline for intelligent responses.
Uses structured responses from RAG service and LLM service.
"""
from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.core.logging import logger
from app.services.cache_service import cache_service
from app.services.llm_service import get_llm_service, llm_service
from app.services.rag_service import (
    RAGIndexStats,
    RAGSearchResponse,
    get_rag_service,
    rag_service,
)

router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"],
)


class ChatQuery(BaseModel):
    """Schema for chat query request."""
    query: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    """Schema for chat response with sources."""
    answer: str
    sources: List[str]
    confidence: float
    execution_time_ms: float
    model_used: str = "hybrid_rag_llm"


class DocumentRequest(BaseModel):
    """Schema for adding documents to RAG index."""
    documents: List[str] = Field(..., min_items=1, max_items=1000)
    
    class Config:
        """Validation config."""
        json_schema_extra = {
            "example": {
                "documents": [
                    "Hypertension is elevated blood pressure above 140/90 mmHg",
                    "Diabetes type 2 is a metabolic disorder affecting glucose regulation"
                ]
            }
        }


def _get_cache_invalidation_hook():
    """Get cache invalidation hook for RAG operations."""
    def invalidate_cache():
        cache_service.clear_pattern("chat_query:*")
    return invalidate_cache


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatQuery,
    rag: Annotated[RAGIndexStats, Depends(get_rag_service)] = None,
) -> ChatResponse:
    """
    Query the healthcare chatbot using hybrid RAG + LLM pipeline.
    
    Pipeline:
    1. Search RAG index for relevant documents
    2. If documents found: LLM generates answer with context
    3. If no documents: LLM generates answer with safety prompt
    
    Results are cached for improved performance on repeated queries.
    
    Args:
        request: Chat query request
        rag: Injected RAG service
        
    Returns:
        Chat response with AI-generated answer, sources, and confidence
    """
    import time
    start_time = time.time()
    
    # Check cache first
    cache_key = f"chat_query:{request.query.lower()}"
    cached_response = cache_service.get_cache(cache_key)
    if cached_response:
        return ChatResponse(**cached_response)
    
    try:
        # Step 1: RAG retrieval
        rag_response: RAGSearchResponse = rag_service.search(request.query)
        
        # Step 2: Hybrid LLM generation
        if rag_response.results:
            # RAG + LLM: Generate answer with context
            sources = [result.document for result in rag_response.results]
            llm_response = await llm_service.generate_response(
                query=request.query,
                context=sources,
            )
            
            response = ChatResponse(
                answer=llm_response.answer,
                sources=sources,
                confidence=round(llm_response.confidence, 4),
                execution_time_ms=round((time.time() - start_time) * 1000, 2),
                model_used=llm_response.model_used,
            )
        else:
            # LLM-only: Fallback with safety prompt
            llm_response = await llm_service.generate_response(
                query=request.query,
                context=None,
            )
            
            response = ChatResponse(
                answer=llm_response.answer,
                sources=[],
                confidence=round(llm_response.confidence, 4),
                execution_time_ms=round((time.time() - start_time) * 1000, 2),
                model_used=f"{llm_response.model_used}_no_context",
            )
        
        # Cache response
        cache_service.set_cache(cache_key, response.model_dump())
        
        return response
    except Exception as e:
        logger.error(f"Chat query failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat query: {str(e)}",
        )


@router.post("/documents/add", status_code=status.HTTP_201_CREATED)
async def add_documents(
    request: DocumentRequest,
    rag: Annotated[RAGIndexStats, Depends(get_rag_service)] = None,
) -> dict:
    """
    Add medical documents to the RAG index for semantic search.
    Automatically invalidates cached responses after indexing.
    
    Args:
        request: Documents to add
        rag: Injected RAG service
        
    Returns:
        Status dictionary with operation results
    """
    try:
        # Add documents with cache invalidation hook
        result = rag_service.add_documents(
            request.documents,
            cache_hook=_get_cache_invalidation_hook(),
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("message", "Failed to add documents"),
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error adding documents: {str(e)}",
        )


@router.get("/index/stats", response_model=RAGIndexStats)
async def get_index_stats(
    rag: Annotated[RAGIndexStats, Depends(get_rag_service)] = None,
) -> RAGIndexStats:
    """
    Get statistics about the RAG index.
    
    Returns:
        RAG index statistics including document count and embedding dimension
    """
    return rag_service.get_stats()


@router.post("/cache/clear", status_code=status.HTTP_200_OK)
async def clear_cache(
    rag: Annotated[RAGIndexStats, Depends(get_rag_service)] = None,
) -> dict:
    """
    Clear all cached chat responses.
    
    Returns:
        Clearing status with number of entries removed
    """
    cleared = cache_service.clear_pattern("chat_query:*")
    return {
        "status": "success",
        "entries_cleared": cleared,
    }


@router.post("/index/clear", status_code=status.HTTP_200_OK)
async def clear_index(
    rag: Annotated[RAGIndexStats, Depends(get_rag_service)] = None,
) -> dict:
    """
    Clear all documents and reset the RAG index.
    WARNING: This operation cannot be undone.
    
    Returns:
        Operation status
    """
    result = rag_service.clear_index(
        cache_hook=_get_cache_invalidation_hook(),
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result.get("message", "Failed to clear index"),
        )
    
    return result

