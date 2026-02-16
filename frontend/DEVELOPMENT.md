# Development Guide - React Frontend

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

Opens at http://localhost:3000

## Project Structure

### Configuration
- `vite.config.js` - Vite build config
- `tailwind.config.js` - Tailwind CSS customization
- `postcss.config.js` - PostCSS plugins
- `tsconfig.json` - TypeScript config (if using TS)
- `.env.example` - Environment template

### Source Code (`src/`)

#### `config/`
- `api.js` - API configuration from environment variables

#### `utils/`
- `logger.js` - Structured logging utility
- `tokenManager.js` - JWT token storage and management

#### `services/`
- `apiService.js` - Axios HTTP client with interceptors
  - Automatically adds JWT token to requests
  - Handles 401/403/5xx errors
  - Provides typed API methods

#### `context/`
- `AuthContext.jsx` - User authentication state
  - `user` - Current user object
  - `isAuthenticated` - Auth status
  - `login(username, password)` - Login method
  - `register(...)` - Register method
  - `logout()` - Logout method
  - `useAuth()` hook

- `ChatContext.jsx` - Chat state management
  - `messages` - Array of messages
  - `sendMessage(query)` - Send query to RAG
  - `fetchIndexStats()` - Get RAG index info
  - `clearChat()` - Clear messages
  - `clearIndex()` - Reset RAG index
  - `useChat()` hook

#### `components/`

**UI Components** (`components/ui/`)
- `Button.jsx` - Reusable button with variants
  - `variant`: primary, secondary, danger, ghost
  - `size`: sm, md, lg
  - `loading`: shows spinner
  
- `Input.jsx` - Text input with error handling
  - `error` prop for validation messages
  - Support for all HTML input types
  
- `Alert.jsx` - Status message component
  - `type`: info, success, warning, error
  - `onClose` callback
  
- `Spinner.jsx` - Loading indicator
  - `size`: sm, md, lg

**Chat Components** (`components/Chat/`)
- `ChatMessage.jsx` - Individual message display
  - Shows sources and confidence score
  - Response timing
  - User/bot/error message styling
  
- `ChatInput.jsx` - Input form with send button
  - Enter to send (Shift+Enter for newline)
  - Integrates voice input
  - Loading states
  
- `VoiceInput.jsx` - Web Speech API integration
  - Start/stop listening
  - Real-time transcript display
  - Error handling

#### `pages/`
- `LoginPage.jsx` - Login form and flow
- `RegisterPage.jsx` - User registration
- `ChatPage.jsx` - Main chat interface

#### Root Files
- `App.jsx` - Router and layout
  - ProtectedRoute component
  - Routes configuration
  
- `main.jsx` - React entry point
- `index.css` - Global styles + Tailwind

## Key Features

### Authentication Flow
1. User enters credentials on LoginPage
2. `useAuth()` hook calls `login()` 
3. API returns JWT tokens
4. `tokenManager` stores tokens in localStorage
5. `AuthContext` updates user state
6. Routes redirect to ChatPage

### JWT Token Handling
- Token automatically added to all requests via Axios interceptor
- If 401 response: tokens cleared, user redirected to login
- Tokens decoded to check expiry (client-side)
- Refresh token stored for future refresh operations

### Chat Flow
1. User types/speaks query
2. ChatInput calls `sendMessage()` from `useChat()`
3. Message added to `messages` array immediately
4. API request sent to backend
5. Response parsed and added to messages
6. Shows answer, sources, confidence, and timing

### Voice Input
- Clicking "Voice Input" button starts speech recognition
- Browser listens using Web Speech API
- Transcript appears in input field
- User can send or edit before sending

### Error Handling
- Form validation errors shown in alerts
- API errors logged and displayed
- Network errors handled gracefully
- 401 auto-logout with redirect to login

## Development Workflow

### Adding a New Component

1. Create file in `components/` folder
2. Use hooks: `useAuth()`, `useChat()`
3. Import from `services/apiService.js` if needed
4. Export as default

Example:
```jsx
import { useChat } from '../context/ChatContext'

export const MyComponent = () => {
  const { messages } = useChat()
  
  return <div>{messages.length} messages</div>
}

export default MyComponent
```

### Adding a New API Endpoint

1. Add method to `apiClient` in `src/services/apiService.js`
2. Use Axios:
```javascript
myEndpoint: (param) => apiClient.get('/api/v1/my-endpoint', {
  params: { param }
})
```

3. Call from component:
```javascript
const response = await apiService.myEndpoint(value)
```

### Styling with Tailwind

Use Tailwind classes directly in JSX:
```jsx
<div className="bg-secondary text-white p-4 rounded">
  Content
</div>
```

Customize in `tailwind.config.js`:
```javascript
theme: {
  extend: {
    colors: {
      primary: '#0f172a',
      accent: '#06b6d4',
    }
  }
}
```

## Environment Variables

Create `.env.local`:
```
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
VITE_LOG_LEVEL=info
```

Access in code:
```javascript
const url = import.meta.env.VITE_API_URL
```

## Testing Components Locally

Use browser DevTools:
1. Open http://localhost:3000
2. Open DevTools (F12)
3. Console shows all logs with [ComponentName] prefix
4. Network tab shows all API requests

## Common Issues

### API Connection Failed
- Check backend is running: `http://localhost:8000/health`
- Verify `VITE_API_URL` in `.env.local`
- Check CORS settings in backend

### Voice Input Not Working
- Only works in HTTPS or localhost
- Check browser permissions (microphone)
- Some browsers don't support Web Speech API

### 401 Unauthorized Errors
- JWT token expired (refresh token can auto-refresh)
- Clear localStorage: `localStorage.clear()`
- Re-login in browser

### State Not Updating
- Ensure using hooks inside Provider
- Check Context import path
- Verify component is descendant of Provider

## Performance Tips

1. **Lazy load pages** - Already configured in App.jsx
2. **Memoize components** - Use `React.memo()` for list items
3. **Batch API calls** - Combine requests where possible
4. **Cache responses** - Backend handles via Redis
5. **Optimize bundle** - `npm run build` with source maps off

## Debugging

Enable debug logging:
```javascript
// .env.local
VITE_LOG_LEVEL=debug
```

All logs show with timestamps and context.

## Deployment

### Build
```bash
npm run build
# Creates optimized dist/ folder
```

### Deploy to Production
Option 1: Static hosting (Vercel, Netlify, S3)
```bash
npm run build
# Upload dist/ folder
```

Option 2: Docker
```dockerfile
FROM node:18 AS build
WORKDIR /app
COPY . .
RUN npm install && npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

Option 3: Behind reverse proxy
```bash
npm run build
# Server dist/ folder via nginx/Apache
```

### Environment in Production
Update `.env.local` or set variables:
```bash
VITE_API_URL=https://api.yourdomain.com
VITE_LOG_LEVEL=warn
```

## Resources

- **React**: https://react.dev
- **React Router**: https://reactrouter.com
- **Axios**: https://axios-http.com
- **Tailwind CSS**: https://tailwindcss.com
- **Vite**: https://vitejs.dev
- **Web Speech API**: https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API
