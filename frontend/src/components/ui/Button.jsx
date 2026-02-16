/**
 * Button component
 */
export const Button = ({
  children,
  onClick,
  disabled = false,
  loading = false,
  variant = 'primary',
  size = 'md',
  className = '',
}) => {
  const baseStyles = 'font-semibold rounded transition-all duration-200'

  const variants = {
    primary: 'bg-accent text-primary hover:bg-cyan-400 disabled:bg-gray-600',
    secondary: 'bg-secondary text-white hover:bg-slate-700 disabled:bg-gray-600',
    danger: 'bg-red-600 text-white hover:bg-red-700 disabled:bg-gray-600',
    ghost: 'text-accent hover:bg-secondary disabled:text-gray-600',
  }

  const sizes = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  }

  return (
    <button
      onClick={onClick}
      disabled={disabled || loading}
      className={`${baseStyles} ${variants[variant]} ${sizes[size]} ${className}`}
    >
      {loading ? (
        <span className="flex items-center gap-2">
          <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
          Loading...
        </span>
      ) : (
        children
      )}
    </button>
  )
}

export default Button
