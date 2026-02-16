"""
RAG (Retrieval Augmented Generation) service using FAISS and sentence-transformers.
Provides semantic search over medical documents and knowledge base.
Features lazy initialization and dependency injection support.
"""
import os
from typing import List, Optional

import faiss
import numpy as np
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings
from app.core.logging import logger


class RAGSearchResult(BaseModel):
    """Structured response for RAG search results."""
    document: str
    similarity_score: float
    rank: int


class RAGSearchResponse(BaseModel):
    """Structured response for RAG search operation."""
    query: str
    results: List[RAGSearchResult]
    total_results: int
    max_score: float
    execution_time_ms: float


class RAGIndexStats(BaseModel):
    """Statistics about the RAG index."""
    total_documents: int
    total_vectors: int
    embedding_dimension: int
    model_name: str
    index_path: str
    is_initialized: bool


class RAGService:
    """
    Service for RAG operations using FAISS and embeddings.
    Implements lazy initialization and dependency injection.
    """
    
    def __init__(self):
        """Initialize the RAG service (without loading model)."""
        self.settings = get_settings()
        self.embedding_model: Optional[SentenceTransformer] = None
        self.index: Optional[faiss.Index] = None
        self.documents: List[str] = []
        self.index_path = self.settings.RAG_INDEX_PATH
        self._initialized = False
        self._status = "not_started"  # not_started, initializing, ready, failed
        
        logger.info("RAG service instantiated (lazy initialization)")
    
    async def initialize(self) -> None:
        """
        Initialize the RAG service by loading model and index.
        Call this during application startup via lifespan event.
        """
        if self._initialized:
            logger.info("RAG service already initialized, skipping")
            return
        
        self._status = "initializing"
        
        try:
            logger.info(f"Initializing RAG service with model: {self.settings.RAG_MODEL_NAME}")
            
            # Load embedding model once
            self.embedding_model = SentenceTransformer(
                self.settings.RAG_MODEL_NAME,
                device="cpu"  # Change to "cuda" for GPU
            )
            logger.info("Embedding model loaded successfully")
            
            # Create data directory
            os.makedirs(
                os.path.dirname(self.index_path) if os.path.dirname(self.index_path) else ".",
                exist_ok=True
            )
            
            # Load or create FAISS index
            if os.path.exists(self.index_path):
                self._load_index()
            else:
                self._initialize_index()
            
            self._initialized = True
            self._status = "ready"
            logger.info("RAG service initialized successfully")
        except Exception as e:
            self._status = "failed"
            logger.error(f"Failed to initialize RAG service: {str(e)}")
            raise
    
    def _initialize_index(self) -> None:
        """Initialize a new FAISS index."""
        try:
            self.index = faiss.IndexFlatL2(self.settings.RAG_EMBEDDING_DIM)
            self.documents = []
            logger.info(f"Created new FAISS index with dimension {self.settings.RAG_EMBEDDING_DIM}")
        except Exception as e:
            logger.error(f"Error initializing FAISS index: {str(e)}")
            raise
    
    def _load_index(self) -> None:
        """Load existing FAISS index and documents from disk."""
        try:
            self.index = faiss.read_index(self.index_path)
            
            # Load documents metadata
            docs_path = self.index_path.replace(".index", "_docs.txt")
            if os.path.exists(docs_path):
                with open(docs_path, "r", encoding="utf-8") as f:
                    self.documents = [line.strip() for line in f if line.strip()]
            
            logger.info(
                f"Loaded FAISS index: {self.index.ntotal} vectors, "
                f"{len(self.documents)} documents"
            )
        except Exception as e:
            logger.error(f"Error loading FAISS index: {str(e)}")
            self._initialize_index()
    
    def _ensure_initialized(self) -> None:
        """Ensure service is initialized before operations."""
        if not self._initialized or self.embedding_model is None:
            raise RuntimeError(
                "RAG service not initialized. Call await rag_service.initialize() at startup."
            )
    
    def add_documents(
        self,
        documents: List[str],
        batch_size: int = 32,
        cache_hook: Optional[callable] = None
    ) -> dict:
        """
        Add documents to the RAG index.
        
        Args:
            documents: List of document texts to index
            batch_size: Batch size for embedding encoding
            cache_hook: Optional callback for cache invalidation
            
        Returns:
            Status dictionary with operation results
        """
        self._ensure_initialized()
        
        if not documents:
            logger.warning("No documents provided to add")
            return {"success": False, "message": "No documents provided"}
        
        try:
            logger.info(f"Adding {len(documents)} documents to RAG index")
            
            # Encode documents in batches
            embeddings = self.embedding_model.encode(
                documents,
                batch_size=batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
            )
            
            # Ensure embeddings are float32
            embeddings = embeddings.astype(np.float32)
            
            # Add to FAISS index
            self.index.add(embeddings)
            self.documents.extend(documents)
            
            # Save index to disk
            self._save_index()
            
            # Call cache invalidation hook if provided
            if cache_hook:
                cache_hook()
                logger.info("Cache invalidation hook executed")
            
            logger.info(
                f"Successfully added {len(documents)} documents. "
                f"Total documents: {len(self.documents)}"
            )
            
            return {
                "success": True,
                "documents_added": len(documents),
                "total_documents": len(self.documents),
                "total_vectors": self.index.ntotal,
            }
        except Exception as e:
            logger.error(f"Error adding documents to RAG index: {str(e)}")
            return {"success": False, "message": str(e)}
    
    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None,
    ) -> RAGSearchResponse:
        """
        Search for similar documents using semantic search.
        
        Args:
            query: Search query text
            top_k: Number of results to return
            similarity_threshold: Minimum similarity score threshold
            
        Returns:
            Structured RAG search response
        """
        import time
        
        self._ensure_initialized()
        
        start_time = time.time()
        
        # Use defaults if not provided
        top_k = top_k or self.settings.RAG_TOP_K
        similarity_threshold = similarity_threshold or self.settings.RAG_SIMILARITY_THRESHOLD
        
        try:
            # Handle empty index
            if not self.index or self.index.ntotal == 0:
                logger.warning("FAISS index is empty")
                return RAGSearchResponse(
                    query=query,
                    results=[],
                    total_results=0,
                    max_score=0.0,
                    execution_time_ms=round((time.time() - start_time) * 1000, 2),
                )
            
            # Encode query
            query_embedding = self.embedding_model.encode(
                [query],
                convert_to_numpy=True,
            ).astype(np.float32)
            
            # Search FAISS index
            distances, indices = self.index.search(query_embedding, top_k)
            
            # Process and filter results
            results = []
            max_score = 0.0
            
            for rank, (distance, idx) in enumerate(zip(distances[0], indices), 1):
                # Convert L2 distance to similarity score (normalized)
                similarity = 1.0 / (1.0 + float(distance))
                
                # Check bounds and threshold
                if idx >= 0 and idx < len(self.documents) and similarity >= similarity_threshold:
                    results.append(
                        RAGSearchResult(
                            document=self.documents[int(idx)],
                            similarity_score=round(similarity, 4),
                            rank=rank,
                        )
                    )
                    if similarity > max_score:
                        max_score = similarity
            
            execution_time = round((time.time() - start_time) * 1000, 2)
            logger.debug(f"Query '{query}' returned {len(results)} results in {execution_time}ms")
            
            return RAGSearchResponse(
                query=query,
                results=results,
                total_results=len(results),
                max_score=round(max_score, 4),
                execution_time_ms=execution_time,
            )
        except Exception as e:
            logger.error(f"Error searching RAG index: {str(e)}")
            raise
    
    def _save_index(self) -> None:
        """Save FAISS index and documents metadata to disk."""
        try:
            # Create directory if needed
            index_dir = os.path.dirname(self.index_path)
            if index_dir:
                os.makedirs(index_dir, exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, self.index_path)
            
            # Save documents metadata
            docs_path = self.index_path.replace(".index", "_docs.txt")
            with open(docs_path, "w", encoding="utf-8") as f:
                f.write("\n".join(self.documents))
            
            logger.debug(f"Saved FAISS index to {self.index_path}")
        except Exception as e:
            logger.error(f"Error saving FAISS index: {str(e)}")
    
    def get_stats(self) -> RAGIndexStats:
        """
        Get statistics about the current RAG index.
        
        Returns:
            RAG index statistics
        """
        return RAGIndexStats(
            total_documents=len(self.documents),
            total_vectors=self.index.ntotal if self.index else 0,
            embedding_dimension=self.settings.RAG_EMBEDDING_DIM,
            model_name=self.settings.RAG_MODEL_NAME,
            index_path=self.index_path,
            is_initialized=self._initialized,
        )
    
    def clear_index(self, cache_hook: Optional[callable] = None) -> dict:
        """
        Clear all documents and reset index.
        
        Args:
            cache_hook: Optional callback for cache invalidation
            
        Returns:
            Status dictionary
        """
        try:
            logger.warning("Clearing RAG index")
            self._initialize_index()
            
            # Call cache invalidation hook
            if cache_hook:
                cache_hook()
            
            return {"success": True, "message": "Index cleared"}
        except Exception as e:
            logger.error(f"Error clearing index: {str(e)}")
            return {"success": False, "message": str(e)}


# Global RAG service instance for dependency injection
rag_service = RAGService()


async def get_rag_service() -> RAGService:
    """
    Dependency injection function for RAG service.
    Use in FastAPI route dependencies.
    
    Returns:
        Initialized RAG service instance
    """
    if not rag_service._initialized:
        raise RuntimeError(
            "RAG service not initialized. "
            "Ensure rag_service.initialize() is called during app startup."
        )
    return rag_service
