/**
 * Chat message component
 */
export const ChatMessage = ({ message }) => {
  const isUser = message.type === 'user'
  const isError = message.type === 'error'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div
        className={`
          max-w-xs lg:max-w-md xl:max-w-lg px-4 py-3 rounded-lg
          ${
            isError
              ? 'bg-red-900 text-red-100'
              : isUser
                ? 'bg-accent text-primary font-semibold'
                : 'bg-secondary text-white'
          }
        `}
      >
        <p className="whitespace-pre-wrap break-words">{message.content}</p>

        {message.sources && message.sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-opacity-30 border-white">
            <p className="text-xs font-semibold mb-2 opacity-80">Sources:</p>
            <ul className="text-xs space-y-1">
              {message.sources.map((source, idx) => (
                <li key={idx} className="opacity-80">
                  • {source.substring(0, 100)}
                  {source.length > 100 ? '...' : ''}
                </li>
              ))}
            </ul>
          </div>
        )}

        {message.confidence !== undefined && (
          <div className="mt-2 text-xs opacity-75">
            Confidence: {(message.confidence * 100).toFixed(1)}%
          </div>
        )}

        {message.executionTime && (
          <div className="mt-1 text-xs opacity-75">
            Response time: {message.executionTime}ms
          </div>
        )}

        <span className="text-xs opacity-75 mt-2 block">
          {message.timestamp.toLocaleTimeString()}
        </span>
      </div>
    </div>
  )
}

export default ChatMessage
