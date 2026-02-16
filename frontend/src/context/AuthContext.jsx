/**
 * Auth context for managing authentication state
 */
import React, { createContext, useState, useEffect } from 'react'
import apiService from '../services/apiService'
import { tokenManager } from '../utils/tokenManager'
import { createLogger } from '../utils/logger'

const logger = createLogger('AuthContext')

export const AuthContext = createContext()

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState(null)

  // Check if user is logged in on mount
  useEffect(() => {
    const checkAuth = async () => {
      try {
        if (tokenManager.hasToken()) {
          const response = await apiService.getCurrentUser()
          setUser(response.data)
          setIsAuthenticated(true)
          logger.info('User authenticated')
        }
      } catch (err) {
        logger.warn('Auth check failed:', err.message)
        tokenManager.clearTokens()
        setIsAuthenticated(false)
      } finally {
        setIsLoading(false)
      }
    }

    checkAuth()

    // Listen for unauthorized events
    window.addEventListener('unauthorized', () => {
      setUser(null)
      setIsAuthenticated(false)
    })

    return () => {
      window.removeEventListener('unauthorized', () => {})
    }
  }, [])

  const login = async (username, password) => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await apiService.login(username, password)
      const { access_token, refresh_token } = response.data

      tokenManager.setTokens(access_token, refresh_token)

      const userResponse = await apiService.getCurrentUser()
      setUser(userResponse.data)
      setIsAuthenticated(true)
      logger.info('Login successful')
      return true
    } catch (err) {
      setError(err.message || 'Login failed')
      logger.error('Login failed:', err)
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const register = async (username, email, password, fullName) => {
    setIsLoading(true)
    setError(null)
    try {
      await apiService.register(username, email, password, fullName)
      logger.info('Registration successful')
      return true
    } catch (err) {
      setError(err.message || 'Registration failed')
      logger.error('Registration failed:', err)
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const logout = () => {
    tokenManager.clearTokens()
    setUser(null)
    setIsAuthenticated(false)
    setError(null)
    logger.info('Logged out')
  }

  const value = {
    user,
    isAuthenticated,
    isLoading,
    error,
    login,
    register,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => {
  const context = React.useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
