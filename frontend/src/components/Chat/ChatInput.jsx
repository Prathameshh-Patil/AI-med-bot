/**
 * Chat input component with voice support
 */
import { useState } from 'react'
import Input from '../ui/Input'
import Button from '../ui/Button'
import VoiceInput from './VoiceInput'

export const ChatInput = ({ onSend, disabled = false, isLoading = false }) => {
  const [input, setInput] = useState('')

  const handleSend = () => {
    if (input.trim()) {
      onSend(input)
      setInput('')
    }
  }

  const handleVoiceTranscript = (transcript) => {
    setInput(transcript)
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="space-y-3">
      <div className="flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a health question..."
          disabled={disabled || isLoading}
          className={`
            flex-1 px-4 py-3 bg-secondary text-white rounded border-2
            border-slate-600 focus:border-accent focus:outline-none
            transition-colors duration-200 disabled:opacity-50
          `}
        />
        <Button
          onClick={handleSend}
          disabled={disabled || isLoading || !input.trim()}
          loading={isLoading}
          variant="primary"
          className="px-6"
        >
          Send
        </Button>
      </div>
      <VoiceInput
        onTranscript={handleVoiceTranscript}
        disabled={disabled || isLoading}
      />
    </div>
  )
}

export default ChatInput
