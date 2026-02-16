# RAG Service Module - Implementation Guide

## Overview

The RAG (Retrieval Augmented Generation) service module provides production-ready semantic search over medical documents using FAISS and sentence-transformers. It features lazy initialization, dependency injection, and structured response formatting.

---

## Architecture

### Key Design Principles

1. **Lazy Initialization** - Model loads only once at app startup
2. **Dependency Injection** - Service injected into routers
3. **Structured Responses** - Pydantic models for type safety
4. **Cache Integration** - Hooks for cache invalidation
5. **Error Handling** - Comprehensive exception handling
6. **Performance** - Batch encoding, GPU-ready

---

## Component Breakdown

### 1. Structured Response Models

```python
class RAGSearchResult(BaseModel):
    """Individual search result with metadata."""
    document: str              # The matched document text
    similarity_score: float    # Score between 0-1
    rank: int                 # Position in results (1-based)

class RAGSearchResponse(BaseModel):
    """Complete search response."""
    query: str                # Original search query
    results: List[RAGSearchResult]  # List of results
    total_results: int        # Number of results
    max_score: float          # Best match score
    execution_time_ms: float  # Query execution time

class RAGIndexStats(BaseModel):
    """Index statistics and metadata."""
    total_documents: int      # Documents in index
    total_vectors: int        # Embeddings in FAISS
    embedding_dimension: int  # Embedding vector size
    model_name: str          # Transformer model used
    index_path: str          # File path to index
    is_initialized: bool     # Service status
```

### 2. RAGService Class

**Initialization Flow:**
```python
# 1. Service instantiated (no model loading)
rag_service = RAGService()

# 2. During app startup, explicitly initialize
await rag_service.initialize()

# 3. Service ready for use
```

**Key Methods:**

#### `async initialize()`
Loads embedding model and initializes FAISS index at app startup.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    await rag_service.initialize()  # Load model once
    yield
    # Shutdown event
```

#### `add_documents()`
Add documents to index with optional cache invalidation hook.

```python
def add_documents(
    documents: List[str],
    batch_size: int = 32,
    cache_hook: Optional[callable] = None
) -> dict
```

**Returns:**
```python
{
    "success": True,
    "documents_added": 5,
    "total_documents": 25,
    "total_vectors": 25
}
```

#### `search()`
Semantic search with structured response.

```python
response: RAGSearchResponse = rag_service.search(
    query="What is hypertension?",
    top_k=5,
    similarity_threshold=0.7
)

# Response includes:
# - results: List of RAGSearchResult with rank/score
# - total_results: Count of matches
# - max_score: Best match confidence
# - execution_time_ms: Query latency
```

#### `get_stats()`
Returns index statistics.

```python
stats: RAGIndexStats = rag_service.get_stats()
# {
#   "total_documents": 100,
#   "total_vectors": 100,
#   "embedding_dimension": 384,
#   "model_name": "sentence-transformers/all-MiniLM-L6-v2",
#   "is_initialized": True
# }
```

#### `clear_index()`
Reset index (with optional cache invalidation).

```python
result = rag_service.clear_index(
    cache_hook=_invalidate_cache
)
```

---

## Dependency Injection

### Function Signature

```python
async def get_rag_service() -> RAGService:
    """Dependency for FastAPI routes."""
    if not rag_service._initialized:
        raise RuntimeError("RAG service not initialized")
    return rag_service
```

### Router Usage

```python
@router.post("/chat/query")
async def chat_query(
    request: ChatQuery,
    rag: Annotated[RAGService, Depends(get_rag_service)] = None
):
    # rag_service automatically available
    response = rag_service.search(request.query)
    return response
```

---

## Cache Integration Hooks

### Problem
When documents are added/removed, cached responses become stale.

### Solution
Use cache invalidation hooks:

```python
def _get_cache_invalidation_hook():
    """Create hook for cache clearing."""
    def invalidate_cache():
        cache_service.clear_pattern("chat_query:*")
    return invalidate_cache

# Use with RAG operations
rag_service.add_documents(
    documents=docs,
    cache_hook=_get_cache_invalidation_hook()
)
```

---

## API Endpoints

### 1. Chat Query (with caching)

```http
POST /api/v1/chat/query
Content-Type: application/json

{
    "query": "What is diabetes?"
}
```

**Response:**
```json
{
    "answer": "Based on medical knowledge base:\n\nDiabetes type 2...",
    "sources": [
        "Diabetes type 2 is a metabolic disorder...",
        "Type 2 diabetes affects glucose regulation..."
    ],
    "confidence": 0.89,
    "execution_time_ms": 45.23
}
```

### 2. Add Documents

```http
POST /api/v1/chat/documents/add
Content-Type: application/json

{
    "documents": [
        "Hypertension is elevated blood pressure...",
        "Treatment includes lifestyle changes..."
    ]
}
```

**Response:**
```json
{
    "success": true,
    "documents_added": 2,
    "total_documents": 25,
    "total_vectors": 25
}
```

### 3. Index Statistics

```http
GET /api/v1/chat/index/stats
```

**Response:**
```json
{
    "total_documents": 25,
    "total_vectors": 25,
    "embedding_dimension": 384,
    "model_name": "sentence-transformers/all-MiniLM-L6-v2",
    "index_path": "./data/faiss_index",
    "is_initialized": true
}
```

### 4. Clear Cache

```http
POST /api/v1/chat/cache/clear
```

### 5. Clear Index

```http
POST /api/v1/chat/index/clear
```

---

## Startup Integration

### app/main.py

```python
from app.services.rag_service import rag_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing RAG service...")
    await rag_service.initialize()  # Load model once
    logger.info("RAG service ready")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
```

**Key Points:**
- ✅ Model loaded once at startup (not per request)
- ✅ Index loaded from disk if exists
- ✅ Lazy initialization prevents slow startups
- ✅ Initialization failure prevents app startup

---

## Performance Characteristics

### Model Loading
- **Time**: ~5-10 seconds (depends on model size)
- **Memory**: ~500-700 MB for all-MiniLM-L6-v2
- **Frequency**: Once at startup only

### Query Performance
- **Time**: ~50-100ms for 100-document index
- **Memory**: ~10-50MB per concurrent query
- **Throughput**: 100+ QPS on 4-core CPU

### Batch Encoding
- **Batch Size**: 32 documents (configurable)
- **Speed**: ~500-1000 documents/second
- **Memory**: ~100-200MB per batch

---

## Configuration

### Settings (config.py)

```python
RAG_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
RAG_EMBEDDING_DIM: int = 384
RAG_INDEX_PATH: str = "./data/faiss_index"
RAG_TOP_K: int = 5
RAG_SIMILARITY_THRESHOLD: float = 0.7
```

### Override via Environment

```bash
# Use larger model for better accuracy
RAG_MODEL_NAME=sentence-transformers/all-mpnet-base-v2

# Use GPU
# (modify RAGService.initialize() to use "cuda")

# Change index location
RAG_INDEX_PATH=/mnt/data/faiss_index
```

---

## Error Handling

### Initialization Errors

```python
# Try to use service before initialization
try:
    rag_service.search("query")
except RuntimeError:
    # RuntimeError: RAG service not initialized
    # Ensure await rag_service.initialize() called at startup
```

### Empty Index

```python
# Search on empty index
response = rag_service.search("query")
# Returns RAGSearchResponse with empty results list
# No error raised - graceful degradation
```

### Embedding Errors

```python
# Model fails to encode
try:
    rag_service.add_documents(["very long..." * 10000])
except Exception as e:
    logger.error(f"Encoding failed: {e}")
    # Returns {"success": False, "message": "..."}
```

---

## Advanced Usage

### GPU Acceleration

Modify `rag_service.initialize()`:

```python
# In RAGService.__init__
self.embedding_model = SentenceTransformer(
    self.settings.RAG_MODEL_NAME,
    device="cuda"  # Use GPU instead of CPU
)
```

### Custom Models

Change embedding model:

```bash
# In .env
RAG_MODEL_NAME=sentence-transformers/all-mpnet-base-v2
# Better quality, slower (2.4x)

# Or tiny model
RAG_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
# Faster, less accurate
```

### Hybrid Search

Combine semantic + keyword:

```python
# Add to RAGService
def search_hybrid(self, query: str, documents_df):
    # Semantic results
    semantic = self.search(query)
    
    # Keyword results (BM25)
    keyword = bm25_search(query, documents_df)
    
    # Combine and rerank
    combined = merge_results(semantic, keyword)
    return combined
```

---

## Testing

### Unit Test

```python
import pytest
from app.services.rag_service import RAGService

@pytest.mark.asyncio
async def test_rag_initialization():
    service = RAGService()
    assert not service._initialized
    
    await service.initialize()
    assert service._initialized
    assert service.embedding_model is not None
    assert service.index is not None

@pytest.mark.asyncio
async def test_add_and_search():
    service = RAGService()
    await service.initialize()
    
    docs = ["Hypertension is elevated BP", "Diabetes is a disease"]
    result = service.add_documents(docs)
    assert result["success"]
    
    response = service.search("elevated blood pressure")
    assert len(response.results) > 0
    assert response.results[0].similarity_score > 0.5
```

### Integration Test

```python
@pytest.mark.asyncio
async def test_chat_query_endpoint(client):
    # First add documents
    response = client.post(
        "/api/v1/chat/documents/add",
        json={"documents": ["Hypertension is..."]}
    )
    assert response.status_code == 201
    
    # Then query
    response = client.post(
        "/api/v1/chat/query",
        json={"query": "What is high blood pressure?"}
    )
    assert response.status_code == 200
    assert response.json()["confidence"] > 0
```

---

## Monitoring & Observability

### Logging

```python
# Initialize
logger.info("RAG service instantiated (lazy initialization)")
logger.info("Initializing RAG service with model: ...")
logger.info("Embedding model loaded successfully")
logger.info("RAG service initialized successfully")

# Operations
logger.info(f"Adding {len(documents)} documents to RAG index")
logger.info(f"Query '{query}' returned {len(results)} results in {time}ms")
logger.debug(f"Saved FAISS index to {index_path}")
```

### Metrics to Track

1. **Initialization**
   - Time to initialize model
   - Time to load index
   - Memory usage

2. **Queries**
   - Query latency (execution_time_ms)
   - Requests per second
   - Cache hit rate

3. **Index**
   - Number of documents
   - Index size on disk
   - Memory usage

---

## Troubleshooting

### Issue: "RAG service not initialized"

**Cause**: `initialize()` not called at startup

**Fix**:
```python
# In app/main.py lifespan
await rag_service.initialize()
```

### Issue: Slow queries

**Cause**: Large index or CPU-bound

**Solutions**:
```python
# Use GPU
device="cuda"  # 10x faster

# Use faster model
RAG_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

# Increase batch cache
query_cache=True
```

### Issue: Out of memory

**Cause**: Large batch size or many concurrent requests

**Solutions**:
```python
# Reduce batch size in add_documents
add_documents(docs, batch_size=8)

# Reduce concurrent workers
# In docker-compose: workers: 2
```

### Issue: Index corruption

**Cause**: Disk space or write permissions

**Solutions**:
```bash
# Check disk space
df -h /path/to/data

# Clear and rebuild
rm -rf ./data/faiss_index*
# Re-add documents
```

---

## Summary

The RAG service provides a clean, production-ready interface for semantic search:

| Feature | Implementation |
|---------|---|
| **Lazy Loading** | Model loaded only once at startup |
| **Type Safety** | Structured Pydantic responses |
| **DI Support** | FastAPI dependency injection |
| **Performance** | Batch encoding, GPU-ready |
| **Caching** | Integration hooks for cache invalidation |
| **Error Handling** | Comprehensive exception handling |
| **Monitoring** | Structured logging throughout |

**Next**: Check `DEVELOPMENT.md` for operational guidance, or review `ARCHITECTURE.md` for design patterns.
