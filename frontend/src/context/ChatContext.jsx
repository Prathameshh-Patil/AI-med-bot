/**
 * Chat context for managing chat state
 */
import React, { createContext, useState } from 'react'
import apiService from '../services/apiService'
import { createLogger } from '../utils/logger'

const logger = createLogger('ChatContext')

export const ChatContext = createContext()

export const ChatProvider = ({ children }) => {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [indexStats, setIndexStats] = useState(null)

  const sendMessage = async (query) => {
    if (!query.trim()) return false

    setIsLoading(true)
    setError(null)

    // Add user message immediately
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: query,
      timestamp: new Date(),
    }
    setMessages((prev) => [...prev, userMessage])

    try {
      const response = await apiService.sendQuery(query)
      const { answer, sources, confidence, execution_time_ms } = response.data

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: answer,
        sources,
        confidence,
        executionTime: execution_time_ms,
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, botMessage])
      logger.info('Message sent successfully', {
        executionTime: execution_time_ms,
      })
      return true
    } catch (err) {
      const errorMsg = err.message || 'Failed to send message'
      setError(errorMsg)
      logger.error('Failed to send message:', err)

      // Add error message
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: errorMsg,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMessage])
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const fetchIndexStats = async () => {
    try {
      const response = await apiService.getIndexStats()
      setIndexStats(response.data)
      logger.debug('Index stats fetched')
    } catch (err) {
      logger.warn('Failed to fetch index stats:', err)
    }
  }

  const clearChat = () => {
    setMessages([])
    setError(null)
    logger.info('Chat cleared')
  }

  const clearIndex = async () => {
    try {
      await apiService.clearIndex()
      setMessages([])
      setIndexStats(null)
      logger.info('Index cleared')
      return true
    } catch (err) {
      setError(err.message || 'Failed to clear index')
      logger.error('Failed to clear index:', err)
      return false
    }
  }

  const value = {
    messages,
    isLoading,
    error,
    indexStats,
    sendMessage,
    fetchIndexStats,
    clearChat,
    clearIndex,
  }

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export const useChat = () => {
  const context = React.useContext(ChatContext)
  if (!context) {
    throw new Error('useChat must be used within ChatProvider')
  }
  return context
}
