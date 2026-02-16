/**
 * Token management utilities for JWT authentication
 */

const TOKEN_KEY = 'access_token'
const REFRESH_TOKEN_KEY = 'refresh_token'

export const tokenManager = {
  /**
   * Get access token from localStorage
   */
  getAccessToken() {
    return localStorage.getItem(TOKEN_KEY)
  },

  /**
   * Get refresh token from localStorage
   */
  getRefreshToken() {
    return localStorage.getItem(REFRESH_TOKEN_KEY)
  },

  /**
   * Store tokens in localStorage
   */
  setTokens(accessToken, refreshToken = null) {
    localStorage.setItem(TOKEN_KEY, accessToken)
    if (refreshToken) {
      localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken)
    }
  },

  /**
   * Clear tokens from localStorage
   */
  clearTokens() {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  },

  /**
   * Check if token exists
   */
  hasToken() {
    return !!this.getAccessToken()
  },

  /**
   * Decode JWT token (client-side only, for expiry checking)
   */
  decodeToken(token) {
    try {
      const base64Url = token.split('.')[1]
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
      const jsonPayload = decodeURIComponent(
        atob(base64)
          .split('')
          .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      )
      return JSON.parse(jsonPayload)
    } catch (error) {
      console.error('Failed to decode token:', error)
      return null
    }
  },

  /**
   * Check if token is expired
   */
  isTokenExpired(token) {
    const payload = this.decodeToken(token)
    if (!payload || !payload.exp) return true

    const expiryTime = payload.exp * 1000
    return Date.now() >= expiryTime
  },
}

export default tokenManager
