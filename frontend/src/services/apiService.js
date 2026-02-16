/**
 * Axios service layer with request/response interceptors
 */
import axios from 'axios'
import { createLogger } from '../utils/logger'
import { tokenManager } from '../utils/tokenManager'
import API_CONFIG from '../config/api'

const logger = createLogger('ApiService')

// Log the base URL being used so we can diagnose connection issues
logger.info(`Using API base URL: ${API_CONFIG.BASE_URL}`)
console.log('[ApiService] BASE_URL =', API_CONFIG.BASE_URL)

// Create Axios instance
const apiClient = axios.create({
  baseURL: API_CONFIG.BASE_URL,
  timeout: API_CONFIG.TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor - add JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = tokenManager.getAccessToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    logger.debug('Request:', {
      method: config.method,
      url: config.url,
    })
    return config
  },
  (error) => {
    logger.error('Request error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor - handle errors
apiClient.interceptors.response.use(
  (response) => {
    logger.debug('Response:', {
      status: response.status,
      url: response.config.url,
    })
    return response
  },
  (error) => {
    const status = error.response?.status
    const message = error.response?.data?.detail || error.message

    if (status === 401) {
      // Unauthorized - clear tokens and redirect to login
      logger.warn('Unauthorized - clearing tokens')
      tokenManager.clearTokens()
      // Emit event for app to handle (navigate to login)
      window.dispatchEvent(new Event('unauthorized'))
    } else if (status === 403) {
      logger.warn('Forbidden:', message)
    } else if (status >= 500) {
      logger.error('Server error:', {
        status,
        message,
      })
    }

    return Promise.reject({
      status,
      message,
      originalError: error,
    })
  }
)

/**
 * API Service with typed methods
 */
export const apiService = {
  // Auth endpoints
  register: (username, email, password, fullName) =>
    apiClient.post('/api/v1/auth/register', {
      username,
      email,
      password,
      full_name: fullName,
    }),

  login: (username, password) =>
    apiClient.post('/api/v1/auth/login', {
      username,
      password,
    }),

  refresh: () =>
    apiClient.post('/api/v1/auth/refresh', {
      refresh_token: tokenManager.getRefreshToken(),
    }),

  getCurrentUser: () => apiClient.get('/api/v1/auth/me'),

  // Chat endpoints
  sendQuery: (query) =>
    apiClient.post('/api/v1/chat/query', {
      query,
    }),

  addDocuments: (documents) =>
    apiClient.post('/api/v1/chat/documents/add', {
      documents,
    }),

  getIndexStats: () => apiClient.get('/api/v1/chat/index/stats'),

  clearCache: () => apiClient.post('/api/v1/chat/cache/clear'),

  clearIndex: () => apiClient.post('/api/v1/chat/index/clear'),

  // Health checks
  healthCheck: () => apiClient.get('/health'),

  healthLive: () => apiClient.get('/health/live'),

  healthReady: () => apiClient.get('/health/ready'),
}

export default apiService
