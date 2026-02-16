/**
 * Alert component for error/success messages
 */
export const Alert = ({ type = 'info', message, onClose, className = '' }) => {
  const colors = {
    info: 'bg-blue-900 text-blue-100 border-blue-600',
    success: 'bg-green-900 text-green-100 border-green-600',
    warning: 'bg-yellow-900 text-yellow-100 border-yellow-600',
    error: 'bg-red-900 text-red-100 border-red-600',
  }

  return (
    <div className={`border-l-4 p-4 rounded ${colors[type]} ${className}`}>
      <div className="flex justify-between items-start">
        <p>{message}</p>
        {onClose && (
          <button
            onClick={onClose}
            className="text-lg font-bold hover:opacity-70 transition"
          >
            ×
          </button>
        )}
      </div>
    </div>
  )
}

export default Alert
