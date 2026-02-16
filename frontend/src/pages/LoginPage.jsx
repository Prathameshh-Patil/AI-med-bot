/**
 * Login page
 */
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import Alert from '../components/ui/Alert'

export const LoginPage = () => {
  const navigate = useNavigate()
  const { login, isLoading, error } = useAuth()
  const [formError, setFormError] = useState('')
  const [formData, setFormData] = useState({
    username: '',
    password: '',
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setFormError('')

    if (!formData.username || !formData.password) {
      setFormError('Please fill in all fields')
      return
    }

    const success = await login(formData.username, formData.password)
    if (success) {
      navigate('/chat')
    } else {
      setFormError(error || 'Login failed')
    }
  }

  return (
    <div className="min-h-screen bg-primary flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="bg-secondary rounded-lg shadow-lg p-8">
          <h1 className="text-3xl font-bold text-accent mb-2 text-center">
            Healthcare ChatBot
          </h1>
          <p className="text-slate-400 text-center mb-6">
            AI Medical Assistant
          </p>

          {formError && (
            <Alert
              type="error"
              message={formError}
              onClose={() => setFormError('')}
              className="mb-4"
            />
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              name="username"
              placeholder="Username"
              value={formData.username}
              onChange={handleChange}
              disabled={isLoading}
            />

            <Input
              name="password"
              type="password"
              placeholder="Password"
              value={formData.password}
              onChange={handleChange}
              disabled={isLoading}
            />

            <Button
              type="submit"
              variant="primary"
              size="lg"
              className="w-full"
              loading={isLoading}
              disabled={isLoading}
            >
              Login
            </Button>
          </form>

          <p className="text-center text-slate-400 mt-6">
            Don't have an account?{' '}
            <button
              onClick={() => navigate('/register')}
              className="text-accent hover:underline"
            >
              Register
            </button>
          </p>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
