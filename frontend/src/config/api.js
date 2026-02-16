/**
 * API configuration based on environment variables
 */
export const API_CONFIG = {
  // Use explicit IPv4 loopback to avoid IPv6/localhost resolution issues in some browsers
  // Default to port 8001 because port 8000 is currently used by Docker on this machine
  BASE_URL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001',
  TIMEOUT: parseInt(import.meta.env.VITE_API_TIMEOUT || '30000'),
  LOG_LEVEL: import.meta.env.VITE_LOG_LEVEL || 'info',
}

export default API_CONFIG
