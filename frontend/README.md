# Healthcare Chatbot Frontend

Production-ready React frontend for the healthcare chatbot with JWT authentication, real-time chat, and voice input.

## Features

- ✅ **JWT Authentication** - Secure login/register with token management
- ✅ **Modular Components** - Reusable UI components with Tailwind CSS
- ✅ **Service Layer** - Axios HTTP client with interceptors
- ✅ **Voice Input** - Web Speech API integration for voice queries
- ✅ **State Management** - Context API for auth and chat state
- ✅ **Loading States** - Spinner and loading indicators throughout
- ✅ **Error Handling** - Comprehensive error messages and recovery
- ✅ **Environment Config** - Flexible API configuration via .env
- ✅ **Responsive Design** - Mobile-friendly UI
- ✅ **Development Tools** - Vite, ESLint, Prettier

## Setup

### Prerequisites
- Node.js 16+ and npm/yarn
- Running backend server (default: http://localhost:8000)

### Installation

```bash
cd frontend
npm install
```

### Development

Create `.env.local`:
```bash
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
VITE_LOG_LEVEL=info
```

Start development server:
```bash
npm run dev
```

Opens at http://localhost:3000

### Build

```bash
npm run build
```

Output in `dist/`

## Project Structure

```
src/
├── components/          # Modular UI components
│   ├── ui/             # Reusable primitives (Button, Input, etc.)
│   └── Chat/           # Chat-specific components
├── pages/              # Full page components
├── context/            # React Context (Auth, Chat)
├── services/           # Axios API service layer
├── config/             # Configuration files
├── utils/              # Utilities (logger, token manager)
├── App.jsx             # Main app with routing
└── main.jsx            # Entry point
```

## Key Components

### UI Components (`src/components/ui/`)
- **Button** - Styled button with variants and loading state
- **Input** - Text input with error handling
- **Alert** - Info/success/warning/error messages
- **Spinner** - Loading indicator

### Chat Components (`src/components/Chat/`)
- **ChatMessage** - Individual message with sources and confidence
- **ChatInput** - Input field + send button
- **VoiceInput** - Web Speech API voice recording

### Pages (`src/pages/`)
- **LoginPage** - JWT login form
- **RegisterPage** - User registration
- **ChatPage** - Main chat interface

### Services (`src/services/`)
- **apiService** - Axios instance with interceptors
  - Auto-adds JWT token to requests
  - Handles 401 unauthorized responses
  - Error logging and recovery

### Context (`src/context/`)
- **AuthContext** - User auth state + login/logout
- **ChatContext** - Messages and chat operations

### Utilities
- **tokenManager** - JWT token storage/retrieval
- **logger** - Structured logging to console

## API Integration

API endpoints automatically configured via `VITE_API_URL`:

### Auth Endpoints
- `POST /api/v1/auth/register` - Create account
- `POST /api/v1/auth/login` - Get JWT tokens
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user

### Chat Endpoints
- `POST /api/v1/chat/query` - Send query (cached)
- `POST /api/v1/chat/documents/add` - Index documents
- `GET /api/v1/chat/index/stats` - Get index stats
- `POST /api/v1/chat/cache/clear` - Clear query cache
- `POST /api/v1/chat/index/clear` - Reset index

### Health Endpoints
- `GET /health` - Full health check
- `GET /health/live` - Liveness probe
- `GET /health/ready` - Readiness probe

## Web Speech API

Voice input uses native Web Speech API:

```javascript
const recognition = new (window.SpeechRecognition || 
  window.webkitSpeechRecognition)()
recognition.start()  // Start listening
recognition.stop()   // Stop listening
```

Supported in Chrome, Edge, Safari. Firefox support limited.

## Environment Variables

```
VITE_API_URL=http://localhost:8000    # Backend API URL
VITE_API_TIMEOUT=30000                # Request timeout (ms)
VITE_LOG_LEVEL=info                   # Log level (debug/info/warn/error)
```

## Error Handling

- **401 Unauthorized** - Auto-clears tokens, redirects to login
- **4xx Client Errors** - User-friendly error messages
- **5xx Server Errors** - Server error alert with logging
- **Network Errors** - Connection failure handling

## Performance

- Lazy loading via React Router
- Optimized re-renders with Context
- Axios request/response caching via backend
- Gzip compression in production build

## Security

- JWT tokens stored in localStorage
- Auto token refresh on 401
- CORS configured on backend
- Input validation on forms
- Content Security Policy ready

## Development

Format code:
```bash
npm run format
```

Lint code:
```bash
npm run lint
```

## Production Deployment

Build and deploy:
```bash
npm run build
# Deploy dist/ folder to CDN/static hosting
```

Update backend CORS in production:
```python
CORS_ORIGINS = ["https://yourdomain.com"]
```

## Browser Support

- Chrome/Edge 90+
- Safari 15+
- Firefox 88+ (limited voice input)
- Mobile browsers (iOS Safari, Chrome Android)

## License

MIT
