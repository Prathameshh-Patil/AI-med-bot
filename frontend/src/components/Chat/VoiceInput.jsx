/**
 * Voice input component using Web Speech API
 */
import { useState, useRef } from 'react'
import { createLogger } from '../../utils/logger'

const logger = createLogger('VoiceInput')

export const VoiceInput = ({ onTranscript, disabled = false }) => {
  const [isListening, setIsListening] = useState(false)
  const [transcript, setTranscript] = useState('')
  const recognitionRef = useRef(null)

  // Initialize Web Speech API
  const initializeSpeechRecognition = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition

    if (!SpeechRecognition) {
      logger.error('Speech Recognition API not supported')
      return null
    }

    const recognition = new SpeechRecognition()
    recognition.continuous = false
    recognition.interimResults = true
    recognition.lang = 'en-US'

    recognition.onstart = () => {
      setIsListening(true)
      setTranscript('')
      logger.info('Listening started')
    }

    recognition.onresult = (event) => {
      let interim = ''

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript

        if (event.results[i].isFinal) {
          setTranscript(transcript)
          onTranscript(transcript)
        } else {
          interim += transcript
        }
      }

      if (interim) {
        setTranscript(interim)
      }
    }

    recognition.onerror = (event) => {
      logger.error('Speech recognition error:', event.error)
      setIsListening(false)
    }

    recognition.onend = () => {
      setIsListening(false)
      logger.info('Listening ended')
    }

    return recognition
  }

  const toggleListening = () => {
    if (!recognitionRef.current) {
      recognitionRef.current = initializeSpeechRecognition()
    }

    if (!recognitionRef.current) return

    if (isListening) {
      recognitionRef.current.stop()
    } else {
      recognitionRef.current.start()
    }
  }

  return (
    <div className="flex flex-col gap-2">
      <button
        onClick={toggleListening}
        disabled={disabled}
        className={`
          px-4 py-2 rounded font-semibold transition-all duration-200
          flex items-center justify-center gap-2
          ${
            isListening
              ? 'bg-red-600 hover:bg-red-700 animate-pulse'
              : 'bg-secondary hover:bg-slate-700 disabled:opacity-50'
          }
        `}
      >
        <span className="text-lg">{isListening ? '🎤' : '🎤'}</span>
        {isListening ? 'Listening...' : 'Voice Input'}
      </button>
      {transcript && (
        <p className="text-sm text-slate-400">
          Heard: <span className="text-accent">{transcript}</span>
        </p>
      )}
    </div>
  )
}

export default VoiceInput
