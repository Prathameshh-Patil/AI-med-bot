# Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Node.js 16+ (for frontend)
- Python 3.10+ (for backend)
- pip (Python package manager)

### Option 1: Quick Development Setup

**Terminal 1 - Backend**:
```bash
cd backend
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload
```
Backend runs at http://localhost:8000

**Terminal 2 - Frontend**:
```bash
cd frontend
npm install
npm run dev
```
Frontend opens at http://localhost:3000

**That's it!** The app is running.

### Option 2: Docker Setup (Easiest)

```bash
docker-compose -f docker-compose.full.yml up
```

Accesses:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## First Steps

1. **Register an account**:
   - Click "Register" on login page
   - Fill in username, email, password, full name
   - Click "Register"

2. **Login**:
   - Enter credentials
   - Click "Login"
   - Redirected to chat page

3. **Send a message**:
   - Type: "What is hypertension?"
   - Click "Send" or press Enter
   - Wait for response from RAG

4. **Try voice input**:
   - Click "Voice Input" button
   - Speak clearly
   - Transcript appears in input field
   - Click "Send" or press Enter

5. **See results**:
   - Bot response shows:
     - Answer text
     - Source documents
     - Confidence score
     - Response time

## Common Commands

```bash
# Backend
python3 -m uvicorn app.main:app --reload      # Dev with auto-reload
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000  # Production

# Frontend
npm run dev                                     # Start dev server
npm run build                                   # Build for production
npm run preview                                 # Test production build
npm run lint                                    # Check code quality
npm run format                                  # Auto-format code

# Docker
docker-compose -f docker-compose.full.yml up   # Start all services
docker-compose -f docker-compose.full.yml down # Stop all services
docker-compose -f docker-compose.full.yml logs -f backend  # View logs
```

## Configuration

### Backend (.env)
```env
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=sqlite:///./healthcare.db
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=your-secret-key-change-in-production
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Frontend (.env.local)
```env
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
VITE_LOG_LEVEL=info
```

## API Testing

### Using cURL

**Register**:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
  }'
```

**Login**:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

**Send Query** (with token):
```bash
curl -X POST http://localhost:8000/api/v1/chat/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "query": "What is diabetes?"
  }'
```

### Using Swagger UI
Visit http://localhost:8000/docs

## Troubleshooting

### Backend won't start
```bash
# Check Python version
python3 --version  # Should be 3.10+

# Check if port 8000 is in use
lsof -i :8000

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Frontend won't compile
```bash
# Clear cache
rm -rf node_modules package-lock.json

# Reinstall
npm install

# Check Node version
node --version  # Should be 16+
```

### Can't connect to backend
```bash
# Check backend is running
curl http://localhost:8000/health

# Verify API URL in .env.local
cat frontend/.env.local

# Check CORS settings in backend config
# Allow frontend origin in CORS_ORIGINS
```

### Redis connection error
```bash
# Start Redis
redis-server

# Or with Docker
docker run -d -p 6379:6379 redis:7-alpine

# App works without Redis (just slower)
# Check logs for "Redis cache is not available"
```

## Development Workflow

### Making changes to backend
1. Edit Python files in `backend/app/`
2. Uvicorn auto-reloads on save
3. Refresh browser to test
4. Check logs for errors

### Making changes to frontend
1. Edit JSX files in `frontend/src/`
2. Vite auto-reloads on save
3. Page updates automatically
4. Open DevTools to debug

### Adding new API endpoint
1. Create route in `backend/app/routers/`
2. Add method to `frontend/src/services/apiService.js`
3. Create component to call it
4. Test in frontend

### Adding new component
1. Create file in `frontend/src/components/`
2. Import in parent component
3. Use context hooks if needed
4. Add styling with Tailwind classes

## Testing the Full Flow

1. **Open http://localhost:3000**
2. **Register**: username=demo, email=demo@test.com, password=demo123
3. **Login** with those credentials
4. **Type query**: "What causes diabetes?"
5. **Send** and wait for response
6. **Click Voice Input** and speak a question
7. **View results** with sources and confidence
8. **Try again** - response should come from cache (faster)
9. **Logout** to test auth flow

## Performance Tips

- First query might be slow (RAG initializing)
- Identical queries are cached (sub-100ms)
- Voice input only works in Chrome/Edge/Safari
- Running backend on same machine as frontend is fastest
- Use production build for better performance

## Next Steps

1. **Read documentation**:
   - `frontend/README.md` - Frontend guide
   - `backend/README.md` - Backend guide
   - `PROJECT_SUMMARY.md` - Architecture overview

2. **Customize**:
   - Update RAG model in `backend/app/core/config.py`
   - Change UI colors in `frontend/tailwind.config.js`
   - Add custom components

3. **Deploy**:
   - Build production images
   - Push to Docker registry
   - Deploy to cloud (AWS, GCP, Azure)

4. **Monitor**:
   - Check logs in `/var/log/healthcare-chatbot/`
   - Monitor Redis with redis-cli
   - Use Swagger UI for API testing

## Support

If issues arise:
1. Check relevant README.md file
2. Review DEVELOPMENT.md for detailed docs
3. Check application logs
4. Verify environment configuration
5. Clear cache (`rm -rf node_modules`, `pip cache purge`)

---

**You now have a fully functional healthcare chatbot!** 🏥🤖

**To stop services**:
- Backend: Ctrl+C in terminal
- Frontend: Ctrl+C in terminal
- Docker: `docker-compose down`

**To start again**:
- Same commands as above
- Services will resume from previous state
