# Healthcare ChatBot API - Development Guide

## Project Structure

```
backend/
├── app/                          # Main application package
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # FastAPI application factory
│   ├── core/                    # Core configurations
│   │   ├── config.py            # Pydantic settings management
│   │   ├── logging.py           # Structured logging setup
│   │   └── security.py          # JWT & password utilities
│   ├── db/                      # Database layer
│   │   └── session.py           # SQLAlchemy session factory
│   ├── models/                  # ORM models
│   │   └── user.py              # User model
│   ├── routers/                 # API endpoint handlers
│   │   ├── auth.py              # Authentication routes
│   │   └── chat.py              # Chat/RAG routes
│   ├── schema/                  # Pydantic schemas
│   │   └── user.py              # User request/response schemas
│   └── services/                # Business logic layer
│       ├── auth_service.py      # User & token management
│       ├── cache_service.py     # Redis caching
│       └── rag_service.py       # FAISS RAG pipeline
├── tests/                       # Test suite
│   ├── conftest.py             # Pytest configuration
│   ├── test_auth.py            # Auth endpoint tests
│   └── test_health.py          # Health check tests
├── .env.example                # Example environment file
├── .gitignore                  # Git ignore rules
├── Dockerfile                  # Container image definition
├── docker-compose.yml          # Multi-container setup
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Tool configurations
└── README.md                   # Project documentation
```

## Development Workflow

### 1. Initial Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Create data directories
mkdir -p logs data
```

### 2. Running the Application

```bash
# Start Redis (in another terminal)
redis-server

# Run FastAPI
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Access API documentation
# http://localhost:8000/docs
```

### 3. Database Operations

The database is automatically initialized on startup. To reset it:

```bash
# Delete existing database
rm healthcare.db

# Run app again to reinitialize
```

### 4. RAG Index Management

Add documents to the index via API:

```bash
curl -X POST "http://localhost:8000/api/v1/chat/documents/add" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      "Hypertension is elevated blood pressure...",
      "Diabetes type 2 is a chronic disease..."
    ]
  }'
```

### 5. Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v

# Run with asyncio support
pytest -v --asyncio-mode=auto
```

### 6. Code Quality

```bash
# Format code
black app/

# Check linting
flake8 app/

# Type checking
mypy app/

# All checks
black app/ && flake8 app/ && mypy app/
```

## Key Implementation Details

### Authentication Flow

1. User registers with username, email, and password
2. Password is hashed using bcrypt (not stored in plain text)
3. On login, password is verified against hash
4. Access token (JWT) generated for subsequent requests
5. Refresh token stored for token renewal

### RAG Pipeline

1. Documents are encoded using sentence-transformers
2. Embeddings stored in FAISS index for fast similarity search
3. Query embeddings computed and matched against index
4. Top-K results returned with confidence scores
5. Response cached in Redis for future identical queries

### Caching Strategy

- Query responses cached with TTL
- Pattern-based invalidation when documents added
- Graceful fallback if Redis unavailable
- Cache keys based on normalized query text

### Error Handling

- Global exception handler for unhandled exceptions
- Validation error handler with field details
- Proper HTTP status codes for different error types
- Structured error responses with error types

## Adding New Features

### Adding a New Router

1. Create `app/routers/new_feature.py`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/new", tags=["NewFeature"])

@router.get("/endpoint")
async def get_endpoint():
    return {"message": "success"}
```

2. Include in `app/main.py`:

```python
from app.routers import new_feature_router
app.include_router(new_feature_router)
```

### Adding a New Service

1. Create `app/services/new_service.py`:

```python
class NewService:
    @staticmethod
    def do_something(param: str) -> str:
        return f"Did something with {param}"
```

2. Use in routers:

```python
from app.services.new_service import NewService

result = NewService.do_something("test")
```

### Adding a New Model

1. Create in `app/models/new_model.py`:

```python
from sqlalchemy import Column, String, Integer
from app.db.session import Base

class NewModel(Base):
    __tablename__ = "new_models"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True)
```

2. Create schema in `app/schema/new_model.py` for validation

## Environment Variables

Required variables in `.env`:

```
ENVIRONMENT=development|production|testing
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///./healthcare.db
REDIS_URL=redis://localhost:6379
```

## Performance Tips

1. **Batch Document Encoding**: RAG service encodes in batches
2. **Connection Pooling**: SQLAlchemy manages connection pool
3. **Caching**: Redis layer reduces RAG query latency
4. **Async Operations**: FastAPI handles concurrent requests
5. **FAISS Indexing**: O(1) lookup after initial indexing

## Debugging

### Enable Debug Logging

```python
# In .env
LOG_LEVEL=DEBUG
LOG_FORMAT=standard  # Easier to read than JSON for debugging
```

### Access Database

```python
from app.db.session import SessionLocal
db = SessionLocal()
# Query directly
users = db.query(User).all()
```

### Test Service in REPL

```python
from app.services.rag_service import rag_service
rag_service.add_documents(["test document"])
results = rag_service.search("test query")
```

## Production Deployment

### Docker

```bash
# Build image
docker build -t healthcare-chatbot:1.0 .

# Run container
docker run -p 8000:8000 \
  -e ENVIRONMENT=production \
  -e SECRET_KEY=your-secret-key \
  healthcare-chatbot:1.0
```

### Docker Compose

```bash
docker-compose up --build
```

### Database Migration (Production)

If using Alembic for migrations:

```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## Troubleshooting

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping`
- Check REDIS_URL in .env
- App functions without Redis but with reduced performance

### Database Locked
- SQLite doesn't support concurrent writes
- For production: migrate to PostgreSQL
- For development: close other connections

### FAISS Index Error
- Ensure data directory exists: `mkdir -p data`
- Check disk space for large indices
- Embeddings saved in `data/faiss_index`

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Redis Python](https://redis-py.readthedocs.io/)
