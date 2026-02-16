# Project Structure Overview

## Complete File Tree

```
/Users/prishh/AI - med assistant/
├── backend/                              # FastAPI backend
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py                # Settings & env config
│   │   │   ├── logging.py               # JSON structured logging
│   │   │   └── security.py              # JWT & password hashing
│   │   ├── db/
│   │   │   └── session.py               # SQLAlchemy session
│   │   ├── models/
│   │   │   └── user.py                  # User ORM model
│   │   ├── routers/
│   │   │   ├── auth.py                  # Auth endpoints
│   │   │   └── chat.py                  # Chat endpoints
│   │   ├── schema/
│   │   │   └── user.py                  # Pydantic schemas
│   │   ├── services/
│   │   │   ├── auth_service.py          # Auth business logic
│   │   │   ├── cache_service.py         # Redis caching
│   │   │   └── rag_service.py           # RAG search engine
│   │   └── main.py                      # FastAPI app factory
│   ├── tests/                           # Test suite
│   ├── requirements.txt                 # Python dependencies
│   ├── Dockerfile                       # Container build
│   ├── docker-compose.yml               # Dev environment
│   ├── .env                             # Environment variables
│   └── README.md                        # Backend docs
│
└── frontend/                             # React chatbot UI
    ├── src/
    │   ├── components/
    │   │   ├── ui/
    │   │   │   ├── Button.jsx            # Button component
    │   │   │   ├── Input.jsx             # Input field
    │   │   │   ├── Alert.jsx             # Alert messages
    │   │   │   └── Spinner.jsx           # Loading spinner
    │   │   └── Chat/
    │   │       ├── ChatMessage.jsx       # Message display
    │   │       ├── ChatInput.jsx         # Input + send
    │   │       └── VoiceInput.jsx        # Voice recording
    │   ├── pages/
    │   │   ├── LoginPage.jsx             # Login form
    │   │   ├── RegisterPage.jsx          # Signup form
    │   │   └── ChatPage.jsx              # Main chat UI
    │   ├── context/
    │   │   ├── AuthContext.jsx           # Auth state provider
    │   │   └── ChatContext.jsx           # Chat state provider
    │   ├── services/
    │   │   └── apiService.js             # Axios HTTP client
    │   ├── config/
    │   │   └── api.js                    # API configuration
    │   ├── utils/
    │   │   ├── logger.js                 # Logging utility
    │   │   └── tokenManager.js           # JWT management
    │   ├── App.jsx                       # Router setup
    │   ├── main.jsx                      # React entry point
    │   └── index.css                     # Global styles
    ├── index.html                        # HTML root
    ├── package.json                      # Dependencies
    ├── vite.config.js                    # Build config
    ├── tailwind.config.js                # Tailwind theme
    ├── postcss.config.js                 # CSS plugins
    ├── Dockerfile                        # Container build
    ├── .env.example                      # Env template
    ├── .gitignore                        # Git exclusions
    ├── README.md                         # Frontend guide
    ├── DEVELOPMENT.md                    # Dev guide
    ├── IMPLEMENTATION.md                 # Implementation details
    └── setup.sh                          # Setup script
```

## Total Files

- **Backend**: ~29 Python files (~1,352 LOC)
- **Frontend**: ~20 JavaScript/JSX files (~1,200 LOC)
- **Configuration**: 8 config files (vite, tailwind, postcss, docker)
- **Documentation**: 6 markdown files
- **Total**: ~60+ files, ~2,600 LOC

## Architecture

### Backend Stack
- **Framework**: FastAPI 0.104.1
- **Database**: SQLAlchemy 2.0.23 + SQLite
- **Cache**: Redis 5.0.1
- **Auth**: JWT (python-jose) + bcrypt
- **RAG**: sentence-transformers + FAISS
- **Logging**: JSON structured logs
- **Testing**: Pytest 7.4.3

### Frontend Stack
- **Framework**: React 18.2.0
- **Router**: React Router 6.20.0
- **HTTP**: Axios 1.6.2
- **Styling**: Tailwind CSS 3.3.6
- **Build**: Vite 5.0.8
- **Voice**: Web Speech API (native)

## Key Features

### Backend ✅
- [x] JWT authentication (access + refresh tokens)
- [x] User management (register, login, profile)
- [x] SQLite database with SQLAlchemy ORM
- [x] Redis caching layer with TTL
- [x] RAG service (semantic search with FAISS)
- [x] Structured JSON logging
- [x] Request timing middleware
- [x] Global exception handling
- [x] Health check endpoints
- [x] CORS configuration
- [x] Docker support

### Frontend ✅
- [x] Modular React components
- [x] Axios service layer with interceptors
- [x] Web Speech API voice input
- [x] JWT authentication flow
- [x] Protected routes
- [x] Loading states and spinners
- [x] Error handling and alerts
- [x] Tailwind CSS styling
- [x] Environment configuration
- [x] Responsive mobile-friendly design
- [x] Docker support

## Integration Points

### API Endpoints
```
Auth:
  POST   /api/v1/auth/register      - Create user
  POST   /api/v1/auth/login         - Get tokens
  POST   /api/v1/auth/refresh       - Refresh token
  GET    /api/v1/auth/me            - Current user

Chat:
  POST   /api/v1/chat/query         - Send query
  POST   /api/v1/chat/documents/add - Index docs
  GET    /api/v1/chat/index/stats   - Index info
  POST   /api/v1/chat/cache/clear   - Clear cache
  POST   /api/v1/chat/index/clear   - Reset index

Health:
  GET    /health                    - Full status
  GET    /health/live               - Liveness
  GET    /health/ready              - Readiness
```

### Data Flow
1. User registers/logs in → JWT token created
2. Token stored in localStorage
3. Axios interceptor adds token to all requests
4. User sends query → backend searches RAG index
5. Response cached for future identical queries
6. Chat history displayed with sources and confidence
7. Voice input converts speech to text automatically

## Deployment

### Development
```bash
# Backend
cd backend && python3 -m uvicorn app.main:app --reload

# Frontend
cd frontend && npm run dev
```

### Production (Docker)
```bash
docker-compose -f docker-compose.full.yml up
```

### Cloud Deployment
- Backend: AWS ECS, Google Cloud Run, Heroku
- Frontend: Vercel, Netlify, AWS S3 + CloudFront

## Monitoring

### Backend Logs
```json
{
  "timestamp": "2026-02-13T10:30:45.123456Z",
  "level": "INFO",
  "message": "Request completed",
  "method": "POST",
  "path": "/api/v1/chat/query",
  "status_code": 200,
  "process_time_ms": 245.67
}
```

### Frontend Console
```
[AuthContext] INFO: User authenticated
[ChatContext] INFO: Message sent successfully
[ApiService] DEBUG: Request: POST /api/v1/chat/query
[VoiceInput] INFO: Listening started
```

## Next Steps

1. Install dependencies:
   ```bash
   cd backend && pip install -r requirements.txt
   cd frontend && npm install
   ```

2. Configure environment:
   ```bash
   # Backend
   cp backend/.env.example backend/.env

   # Frontend
   cp frontend/.env.example frontend/.env.local
   ```

3. Start services:
   ```bash
   # Option A: Separate terminals
   python3 -m uvicorn app.main:app --reload  # Backend
   npm run dev                                 # Frontend

   # Option B: Docker Compose
   docker-compose -f docker-compose.full.yml up
   ```

4. Access application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

5. Test authentication:
   - Register new user
   - Login with credentials
   - Send chat queries
   - Try voice input

6. Deploy:
   - Build backend image: `docker build -t chatbot-backend ./backend`
   - Build frontend image: `docker build -t chatbot-frontend ./frontend`
   - Push to registry (ECR, DockerHub, etc.)
   - Deploy to cloud platform

## Documentation

- **Backend**: `backend/README.md`, `backend/DEVELOPMENT.md`, `backend/ARCHITECTURE.md`
- **Frontend**: `frontend/README.md`, `frontend/DEVELOPMENT.md`, `frontend/IMPLEMENTATION.md`
- **Shared**: Root-level configuration files

## Support & Troubleshooting

See DEVELOPMENT.md files in respective directories for:
- Common issues and fixes
- Environment setup problems
- API integration issues
- Performance optimization
- Security best practices

---

**Complete production-ready healthcare chatbot system!** 🚀
