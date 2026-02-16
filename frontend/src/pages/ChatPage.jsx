/**
 * Chat page
 */
import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useChat } from '../context/ChatContext'
import ChatMessage from '../components/Chat/ChatMessage'
import ChatInput from '../components/Chat/ChatInput'
import Button from '../components/ui/Button'
import Alert from '../components/ui/Alert'
import Spinner from '../components/ui/Spinner'

export const ChatPage = () => {
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const { messages, isLoading, error, sendMessage, clearChat } = useChat()

  useEffect(() => {
    if (!user) {
      navigate('/login')
    }
  }, [user, navigate])

  const handleSendMessage = async (query) => {
    await sendMessage(query)
  }

  if (!user) {
    return <Spinner />
  }

  return (
    <div className="min-h-screen bg-primary flex flex-col">
      {/* Header */}
      <header className="bg-secondary border-b border-slate-700 p-4">
        <div className="max-w-4xl mx-auto flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-accent">
              Healthcare ChatBot
            </h1>
            <p className="text-slate-400 text-sm">
              Welcome, {user.username}
            </p>
          </div>
          <div className="flex gap-2">
            <Button
              onClick={clearChat}
              variant="secondary"
              size="sm"
            >
              Clear Chat
            </Button>
            <Button
              onClick={logout}
              variant="danger"
              size="sm"
            >
              Logout
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-hidden">
        <div className="max-w-4xl mx-auto h-full flex flex-col p-4">
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto mb-4 space-y-2 pr-2">
            {messages.length === 0 ? (
              <div className="h-full flex items-center justify-center text-center">
                <div>
                  <p className="text-2xl mb-2">👋</p>
                  <p className="text-slate-400">
                    Start a conversation by asking a health question
                  </p>
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <ChatMessage key={message.id} message={message} />
              ))
            )}
            {isLoading && (
              <div className="flex justify-center py-4">
                <Spinner size="md" />
              </div>
            )}
          </div>

          {/* Error Alert */}
          {error && (
            <Alert
              type="error"
              message={error}
              onClose={() => {}}
              className="mb-4"
            />
          )}

          {/* Input Area */}
          <ChatInput
            onSend={handleSendMessage}
            disabled={!user}
            isLoading={isLoading}
          />
        </div>
      </main>
    </div>
  )
}

export default ChatPage
