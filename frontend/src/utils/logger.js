/**
 * Logger utility for structured logging
 */
export class Logger {
  constructor(name) {
    this.name = name
    this.logLevel = import.meta.env.VITE_LOG_LEVEL || 'info'
  }

  _shouldLog(level) {
    const levels = { debug: 0, info: 1, warn: 2, error: 3 }
    return levels[level] >= levels[this.logLevel]
  }

  debug(message, data = {}) {
    if (this._shouldLog('debug')) {
      console.log(`[${this.name}] DEBUG:`, message, data)
    }
  }

  info(message, data = {}) {
    if (this._shouldLog('info')) {
      console.log(`[${this.name}] INFO:`, message, data)
    }
  }

  warn(message, data = {}) {
    if (this._shouldLog('warn')) {
      console.warn(`[${this.name}] WARN:`, message, data)
    }
  }

  error(message, error = {}) {
    if (this._shouldLog('error')) {
      console.error(`[${this.name}] ERROR:`, message, error)
    }
  }
}

export const createLogger = (name) => new Logger(name)
