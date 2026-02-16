# Healthcare Chatbot API - Architecture & Design Document

## Executive Summary

This is a **production-grade FastAPI backend** for a healthcare chatbot implementing:
- **Clean Architecture** with separation of concerns
- **JWT Authentication** with secure token management
- **SQLite (dev) / PostgreSQL (prod)** with SQLAlchemy ORM
- **Redis Caching** for performance optimization
- **RAG Pipeline** using FAISS + sentence-transformers for semantic search
- **Dependency Injection** for testability
- **Structured Logging** with JSON format
- **Global Exception Handling** and validation
- **Kubernetes-compatible** health checks
- **Environment-based Configuration** for multiple deployment scenarios

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Application                      │
│                     (app/main.py)                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Global Exception Handlers                    │  │
│  │  • Unhandled exceptions                                  │  │
│  │  • Validation errors                                    │  │
│  │  • Custom error responses                               │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   API Routers                             │  │
│  │  ┌────────────────┐      ┌────────────────┐            │  │
│  │  │  auth.py       │      │  chat.py       │            │  │
│  │  │ • /register    │      │ • /query       │            │  │
│  │  │ • /login       │      │ • /documents   │            │  │
│  │  │ • /me          │      │ • /index/stats │            │  │
│  │  │ • /logout      │      │ • /cache/clear │            │  │
│  │  └────────────────┘      └────────────────┘            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  Services Layer                           │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐             │  │
│  │  │  Auth    │  │  Cache   │  │   RAG    │             │  │
│  │  │ Service  │  │ Service  │  │ Service  │             │  │
│  │  └──────────┘  └──────────┘  └──────────┘             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                 External Services                         │  │
│  │  ┌────────────┐  ┌──────────┐  ┌──────────────┐        │  │
│  │  │ Database   │  │  Redis   │  │ FAISS Index  │        │  │
│  │  │(SQLAlchemy)│  │ (Caching)│  │ (Embeddings) │        │  │
│  │  └────────────┘  └──────────┘  └──────────────┘        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
backend/
├── app/                              # Main application
│   ├── __init__.py
│   ├── main.py                       # FastAPI app factory
│   │
│   ├── core/                         # Core configurations
│   │   ├── config.py                 # Pydantic settings
│   │   ├── logging.py                # Structured logging
│   │   └── security.py               # JWT & password
│   │
│   ├── db/                           # Data access layer
│   │   └── session.py                # SQLAlchemy setup
│   │
│   ├── models/                       # ORM models
│   │   └── user.py                   # User entity
│   │
│   ├── routers/                      # HTTP route handlers
│   │   ├── __init__.py
│   │   ├── auth.py                   # Auth endpoints
│   │   └── chat.py                   # Chat endpoints
│   │
│   ├── schema/                       # Pydantic schemas
│   │   ├── __init__.py
│   │   └── user.py                   # User DTOs
│   │
│   └── services/                     # Business logic
│       ├── __init__.py
│       ├── auth_service.py           # User management
│       ├── cache_service.py          # Redis operations
│       └── rag_service.py            # RAG pipeline
│
├── tests/                            # Test suite
│   ├── conftest.py                   # Pytest configuration
│   ├── test_auth.py                  # Auth tests
│   └── test_health.py                # Health tests
│
├── .env.example                      # Example env file
├── .gitignore                        # Git ignore rules
├── Dockerfile                        # Container image
├── docker-compose.yml                # Multi-container
├── requirements.txt                  # Python deps
├── pyproject.toml                    # Tool configs
├── README.md                         # Project overview
├── DEVELOPMENT.md                    # Dev guide
└── ARCHITECTURE.md                   # This file
```

---

## Core Architectural Decisions

### 1. **Clean Architecture / Layered Architecture**

**Principle**: Separation of concerns with explicit layer boundaries.

**Layers**:
```
┌──────────────────────────────────┐
│   HTTP Layer (Routers)           │  Controllers - Handle HTTP
├──────────────────────────────────┤
│   Service Layer                  │  Business Logic
├──────────────────────────────────┤
│   Data Access Layer              │  Database Operations
├──────────────────────────────────┤
│   External Services              │  Redis, FAISS
└──────────────────────────────────┘
```

**Benefits**:
- Easy to test each layer independently
- Clear responsibilities
- Easy to swap implementations (e.g., Redis → Memcached)
- Better code maintainability

**Example** - Authentication flow:
```python
# Router (HTTP)
@router.post("/login")
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    # Router calls service
    user = AuthService.authenticate_user(db, credentials.username, credentials.password)
    
    # Service calls data access layer
    # AuthService.authenticate_user() -> db.query(User)
```

---

### 2. **Dependency Injection (DI)**

**Principle**: Dependencies are injected rather than created.

**Implementation**:
```python
# Database dependency
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Route using injected dependency
@router.post("/login")
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    # db is provided by FastAPI, not created here
    user = AuthService.authenticate_user(db, ...)
```

**Benefits**:
- Testability - Easy to mock dependencies
- Flexibility - Swap implementations at runtime
- Reusability - Same dependency used across routes
- Loose coupling - Routes don't know about database creation

---

### 3. **JWT Authentication**

**Token Types**:
- **Access Token**: Short-lived (30 min), used for API requests
- **Refresh Token**: Long-lived (7 days), used to get new access tokens

**Security**:
```python
# Password hashing
hashed_password = hash_password("plaintext")  # bcrypt
verify_password("plaintext", hashed_password)  # Compare

# Token generation
access_token = create_access_token({"sub": user.username})
payload = verify_token(access_token)  # Decode & validate
```

**Flow**:
```
1. User sends credentials
2. Server validates & creates tokens
3. Client stores tokens locally
4. Client sends access token in header: Authorization: Bearer <token>
5. Server validates token on each request
```

---

### 4. **Database Design**

**ORM Approach** (SQLAlchemy):
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
```

**Advantages**:
- Type safety in Python
- Automatic SQL generation
- Protection from SQL injection
- Easy migrations with Alembic

**Development vs Production**:
- **Dev**: SQLite (file-based, simple setup)
- **Prod**: PostgreSQL (concurrent writes, better performance)

---

### 5. **Caching Strategy**

**Implementation**:
```python
# Cache frequently accessed data
cache_key = f"chat_query:{query.lower()}"
cached = cache_service.get_cache(cache_key)
if cached:
    return cached

# If not cached, compute and cache
result = rag_service.search(query)
cache_service.set_cache(cache_key, result)
```

**Behavior**:
- Reduces RAG query latency
- Graceful degradation if Redis unavailable
- Pattern-based invalidation (cache_service.clear_pattern())

**TTL Management**:
```python
# Default: 1 hour
cache_service.set_cache(key, value)

# Custom TTL
cache_service.set_cache(key, value, ttl=3600)
```

---

### 6. **RAG (Retrieval Augmented Generation) Pipeline**

**Components**:

```
Document Input
    ↓
Embedding Model (sentence-transformers)
    ↓
FAISS Index (similarity search)
    ↓
Query Processing
    ↓
Semantic Search → Top-K Results
    ↓
Filtered by Similarity Threshold
    ↓
Response
```

**Implementation Details**:

```python
# 1. Initialize with embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# 2. Add documents
embeddings = model.encode(documents)  # Shape: (n_docs, 384)
faiss_index.add(embeddings)

# 3. Query
query_embedding = model.encode([query])  # Shape: (1, 384)
distances, indices = faiss_index.search(query_embedding, k=5)

# 4. Return top-K results
results = [(documents[idx], 1/(1+distance)) for idx, distance in zip(indices, distances)]
```

**Why FAISS?**
- Fast similarity search on large-scale embeddings
- Efficient memory usage
- GPU acceleration available
- Industry standard (Meta, DeepMind, etc.)

---

### 7. **Structured Logging**

**JSON Format** (Production):
```json
{
  "timestamp": "2024-02-13 10:30:45,123",
  "level": "INFO",
  "logger": "healthcare_chatbot",
  "message": "User authenticated successfully: john_doe",
  "module": "auth_service",
  "function": "authenticate_user",
  "line": 75
}
```

**Benefits**:
- Easy to parse programmatically
- Integrates with logging aggregation (ELK, Datadog, CloudWatch)
- Structured context (request_id, user_id, etc.)

**Standard Format** (Development):
```
2024-02-13 10:30:45 - healthcare_chatbot - INFO - User authenticated successfully
```

---

### 8. **Global Exception Handling**

**Exception Hierarchy**:
```python
Exception
├── RequestValidationError (Pydantic)
│   └── Return 422 with field details
├── HTTPException (FastAPI)
│   └── Return appropriate status code
└── Unhandled Exception
    └── Return 500 with generic message
```

**Example**:
```python
@app.exception_handler(RequestValidationError)
async def validation_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "type": "validation_error"}
    )

@app.exception_handler(Exception)
async def general_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": "server_error"}
    )
```

---

### 9. **Configuration Management**

**Environment-Based Settings**:

```python
class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "change-in-production"
    DATABASE_URL: str = "sqlite:///./healthcare.db"
    REDIS_URL: str = "redis://localhost:6379"
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"

# Get cached settings
settings = get_settings()  # Uses @lru_cache
```

**Configuration Priority**:
1. Environment variables
2. `.env` file
3. Default values in code

**Environment Profiles**:
```
Development   → SQLite, DEBUG=True, verbose logging
Testing       → Separate DB, mocked services
Production    → PostgreSQL, DEBUG=False, JSON logging
```

---

### 10. **Health Checks**

**Multiple Endpoints for Kubernetes**:

```
GET /health           # Full health check with component status
GET /health/live      # Liveness - is app running?
GET /health/ready     # Readiness - can it handle traffic?
```

**Response**:
```json
{
  "status": "healthy",
  "app_name": "Healthcare ChatBot API",
  "environment": "production",
  "components": {
    "database": "available",
    "cache": "available",
    "rag": "available"
  }
}
```

---

## Data Flow Examples

### User Registration Flow

```
1. User submits registration form
   POST /api/v1/auth/register
   {
     "username": "john_doe",
     "email": "john@example.com",
     "password": "secure123",
     "full_name": "John Doe"
   }

2. Router validation (Pydantic)
   - Check password length
   - Validate email format

3. AuthService.create_user()
   - Query: check if username/email exists
   - Hash password with bcrypt
   - Create user record
   - Return User object

4. Router converts to schema
   UserResponse.model_validate(user)

5. Return 201 Created with user data
   {
     "id": 1,
     "username": "john_doe",
     "email": "john@example.com",
     "full_name": "John Doe",
     "is_active": true
   }
```

### Chat Query Flow

```
1. User sends query
   POST /api/v1/chat/query
   {"query": "What is hypertension?"}

2. Check cache
   cache_key = "chat_query:what is hypertension?"
   cached_response = cache_service.get_cache(cache_key)
   if cached_response: return it

3. Search RAG index
   query_embedding = model.encode("What is hypertension?")
   results = faiss_index.search(query_embedding, k=5)
   Filter by similarity_threshold

4. If no results
   Return: "Could not find relevant information"

5. If results found
   sources = [result[0] for result in results]
   confidence = results[0][1]  # Top result score
   answer = format_response(sources)

6. Cache response
   cache_service.set_cache(cache_key, response)

7. Return response
   {
     "answer": "Hypertension is elevated blood pressure...",
     "sources": ["Medical reference 1", "Medical reference 2"],
     "confidence": 0.89
   }
```

---

## Technology Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| Framework | FastAPI | Modern, async, automatic docs |
| ASGI Server | Uvicorn | Production-grade, standard |
| Database | SQLAlchemy | Type-safe ORM |
| DB (Dev) | SQLite | Lightweight, no setup |
| DB (Prod) | PostgreSQL | Scalable, concurrent |
| Authentication | JWT | Stateless, scalable |
| Password Hash | bcrypt | Industry standard, slow by design |
| Cache | Redis | Fast, distributed, production-ready |
| Embeddings | sentence-transformers | 384-dim, fast, accurate |
| Similarity Search | FAISS | O(1) lookup, GPU accelerated |
| Logging | Python logging | Built-in, flexible |
| Validation | Pydantic | Type hints, JSON schema generation |

---

## Performance Optimization

### 1. **Database**
- Connection pooling (SQLAlchemy)
- Indexes on frequent queries (username, email)
- Lazy loading where appropriate

### 2. **Caching**
- Redis layer for chat responses
- TTL-based expiration
- Pattern-based invalidation

### 3. **RAG**
- Batch encoding (8 documents at a time)
- FAISS uses LSH for fast search
- Similarity threshold to filter irrelevant results

### 4. **Async**
- FastAPI handles concurrent requests
- async/await for I/O operations
- Non-blocking throughout

### 5. **Resource Usage**
- Streaming responses for large data
- Connection pooling limits
- Memory-efficient FAISS index

---

## Security Considerations

### Authentication & Authorization
✓ Passwords never stored in plain text (bcrypt)
✓ JWT tokens with expiration
✓ Refresh token rotation possible
✓ HTTPS enforced in production

### Data Protection
✓ Input validation (Pydantic)
✓ SQL injection prevention (SQLAlchemy ORM)
✓ CORS configuration
✓ No sensitive data in logs

### Operational Security
✓ Non-root user in Docker
✓ Environment variable management
✓ Health checks for monitoring
✓ Structured error responses (no stack traces to clients)

---

## Testing Strategy

### Unit Tests
```python
# Test authentication
def test_authenticate_user():
    user = AuthService.authenticate_user(db, "john", "correct_password")
    assert user is not None
    
    user = AuthService.authenticate_user(db, "john", "wrong_password")
    assert user is None
```

### Integration Tests
```python
# Test full auth flow
def test_register_and_login(client):
    # Register
    response = client.post("/api/v1/auth/register", json={...})
    assert response.status_code == 201
    
    # Login
    response = client.post("/api/v1/auth/login", json={...})
    assert "access_token" in response.json()
```

### Coverage
```bash
pytest --cov=app --cov-report=html
# Target: 80%+ coverage
```

---

## Deployment & Scaling

### Docker
```bash
docker build -t healthcare-chatbot:1.0 .
docker run -p 8000:8000 healthcare-chatbot:1.0
```

### Docker Compose (Local)
```bash
docker-compose up --build
# Starts app + Redis + volumes
```

### Kubernetes
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: healthcare-chatbot
spec:
  containers:
  - name: app
    image: healthcare-chatbot:1.0
    livenessProbe:
      httpGet:
        path: /health/live
        port: 8000
    readinessProbe:
      httpGet:
        path: /health/ready
        port: 8000
```

### Scaling Strategies

**Horizontal**:
- Run multiple FastAPI instances behind load balancer
- Use Redis for session sharing
- PostgreSQL for concurrent writes

**Vertical**:
- Increase CPU/memory per instance
- Optimize FAISS index (GPU acceleration)
- Connection pooling tuning

---

## Future Enhancements

1. **OAuth2 Integration**
   - Google, GitHub login
   - Multi-tenant support

2. **API Rate Limiting**
   - Per-user rate limits
   - Token bucket algorithm

3. **Advanced RAG**
   - Hybrid search (keyword + semantic)
   - Document metadata filtering
   - Conversation memory

4. **Monitoring**
   - Prometheus metrics
   - Grafana dashboards
   - Distributed tracing (Jaeger)

5. **Search Analytics**
   - Track popular queries
   - Improve RAG with feedback

---

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM Tutorial](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss/wiki)
- [Redis Python Client](https://redis-py.readthedocs.io/)
- [12 Factor App](https://12factor.net/)
- [Clean Code & Architecture](https://blog.cleancoder.com/)
