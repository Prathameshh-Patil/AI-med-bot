# Healthcare ChatBot API

Production-grade FastAPI backend for healthcare chatbot with RAG pipeline.

## Features

- **Clean Architecture**: Separation of concerns with routers, services, and models
- **JWT Authentication**: Secure user authentication with access and refresh tokens
- **SQLite + SQLAlchemy**: Lightweight database with ORM for development
- **Redis Caching**: Distributed caching layer for performance
- **RAG Pipeline**: Semantic search using FAISS and sentence-transformers
- **Dependency Injection**: FastAPI dependencies for loose coupling
- **Structured Logging**: JSON formatted logs for production monitoring
- **Global Exception Handling**: Comprehensive error handling and validation
- **Health Checks**: Kubernetes-compatible health check endpoints
- **Environment-based Configuration**: Settings management for multiple environments

## Architecture Overview

```
app/
├── core/              # Core configurations
│   ├── config.py      # Environment-based settings
│   ├── logging.py     # Structured logging setup
│   └── security.py    # JWT and password utilities
├── db/                # Database layer
│   └── session.py     # SQLAlchemy session management
├── models/            # ORM models
│   └── user.py        # User model
├── routers/           # API route handlers
│   ├── auth.py        # Authentication endpoints
│   └── chat.py        # Chat/RAG endpoints
├── schema/            # Pydantic validation schemas
│   └── user.py        # Request/response schemas
├── services/          # Business logic layer
│   ├── auth_service.py    # User authentication logic
│   ├── cache_service.py   # Redis caching operations
│   └── rag_service.py     # RAG pipeline implementation
└── main.py            # FastAPI application factory
```

## Architectural Decisions

### 1. **Clean Architecture**
- **Routers**: Handle HTTP requests and responses
- **Services**: Encapsulate business logic and external service interactions
- **Models**: SQLAlchemy ORM models for database operations
- **Schema**: Pydantic models for request/response validation

**Benefits**: Easy to test, maintain, and scale

### 2. **Dependency Injection**
- Uses FastAPI's `Depends()` for database sessions and current user
- Services receive dependencies rather than creating them
- Enables easy mocking for testing

**Example**:
```python
@router.post("/login")
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, ...)
```

### 3. **JWT Authentication**
- Access tokens (short-lived: 30 min) for API requests
- Refresh tokens (long-lived: 7 days) for token renewal
- Passwords hashed with bcrypt using passlib

**Security**: Tokens validated on each protected request

### 4. **Database Layer**
- SQLAlchemy ORM for type-safe database operations
- Connection pooling and session management
- Automatic timestamp tracking (created_at, updated_at)

**Production Ready**: Easy migration to PostgreSQL

### 5. **Redis Caching**
- Caches frequent chat responses
- Pattern-based cache invalidation
- Graceful degradation if Redis is unavailable

**Performance**: Reduces RAG query latency

### 6. **RAG Pipeline**
- **Embeddings**: sentence-transformers for semantic understanding
- **Indexing**: FAISS for fast similarity search
- **Top-K Retrieval**: Returns most relevant documents
- **Similarity Threshold**: Confidence filtering

**Healthcare Use Case**: Semantic search over medical knowledge base

### 7. **Structured Logging**
- JSON format for production (easy parsing)
- Standard format for development
- Rotating file handlers with size limits
- Request-scoped contextual information

### 8. **Error Handling**
- Global exception handlers for uncaught errors
- Validation error responses with field details
- Appropriate HTTP status codes

### 9. **Configuration Management**
- Environment-based settings with pydantic-settings
- `.env` file support for local development
- Separate configs for development, testing, production

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `GET /api/v1/auth/me` - Get current user (requires auth)

### Chat/RAG
- `POST /api/v1/chat/query` - Query chatbot
- `POST /api/v1/chat/documents/add` - Add documents to RAG index
- `GET /api/v1/chat/index/stats` - Get RAG index statistics
- `POST /api/v1/chat/cache/clear` - Clear response cache

### Health Checks
- `GET /health` - Full health check
- `GET /health/live` - Liveness probe (Kubernetes)
- `GET /health/ready` - Readiness probe (Kubernetes)

## Getting Started

### Development Setup

1. **Clone and install**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Create `.env` file**:
```bash
cp .env.example .env
```

3. **Start Redis** (in another terminal):
```bash
redis-server
```

4. **Run application**:
```bash
python -m uvicorn app.main:app --reload
```

Access API docs: `http://localhost:8000/docs`

### Docker Deployment

1. **Build and run**:
```bash
docker-compose up --build
```

2. **Run migrations** (if using Alembic):
```bash
docker-compose exec app alembic upgrade head
```

## Production Checklist

- [ ] Change `SECRET_KEY` in environment
- [ ] Set `DEBUG=false`
- [ ] Configure `CORS_ORIGINS` for your domain
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set up Redis in production
- [ ] Configure logging aggregation (CloudWatch, ELK, etc.)
- [ ] Set up monitoring and alerting
- [ ] Use HTTPS/TLS
- [ ] Configure rate limiting
- [ ] Set up database backups
- [ ] Implement API key or OAuth2 for service-to-service auth

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_auth.py
```

## Performance Optimization

1. **Caching**: Redis layer for chat responses
2. **Database**: Connection pooling in SQLAlchemy
3. **RAG**: FAISS similarity search is O(1) after indexing
4. **Async**: FastAPI handles concurrent requests
5. **Batch Processing**: RAG document encoding in batches

## Monitoring and Observability

- **Structured Logs**: JSON format for easy parsing
- **Health Checks**: Kubernetes-compatible endpoints
- **Request Logging**: All requests logged with timing
- **Error Tracking**: Exception details in logs

## Security Best Practices

1. Password hashing with bcrypt
2. JWT token validation on protected routes
3. CORS configuration
4. Input validation with Pydantic
5. SQL injection prevention (SQLAlchemy ORM)
6. Non-root user in Docker container
7. Environment variable management

## License

MIT
