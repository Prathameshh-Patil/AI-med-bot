/**
 * Register page
 */
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import Alert from '../components/ui/Alert'

export const RegisterPage = () => {
  const navigate = useNavigate()
  const { register, isLoading, error } = useAuth()
  const [formError, setFormError] = useState('')
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    fullName: '',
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

    // Validation
    if (
      !formData.username ||
      !formData.email ||
      !formData.password ||
      !formData.fullName
    ) {
      setFormError('Please fill in all fields')
      return
    }

    if (formData.password !== formData.confirmPassword) {
      setFormError('Passwords do not match')
      return
    }

    if (formData.password.length < 8) {
      setFormError('Password must be at least 8 characters')
      return
    }

    // Enforce bcrypt/Passlib safe maximum: 72 bytes when encoded as UTF-8
    try {
      const pwByteLen = new TextEncoder().encode(formData.password).length
      if (pwByteLen > 72) {
        setFormError('Password is too long — must be at most 72 bytes. Please shorten or truncate your password.')
        return
      }
    } catch (e) {
      // TextEncoder should be available in modern browsers; fall back to conservative check
      if (formData.password.length > 72) {
        setFormError('Password is too long — must be at most 72 characters.')
        return
      }
    }

    const success = await register(
      formData.username,
      formData.email,
      formData.password,
      formData.fullName
    )

    if (success) {
      navigate('/login')
    } else {
      setFormError(error || 'Registration failed')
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
            Create an Account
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
              name="fullName"
              placeholder="Full Name"
              value={formData.fullName}
              onChange={handleChange}
              disabled={isLoading}
            />

            <Input
              name="username"
              placeholder="Username"
              value={formData.username}
              onChange={handleChange}
              disabled={isLoading}
            />

            <Input
              name="email"
              type="email"
              placeholder="Email"
              value={formData.email}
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

            <Input
              name="confirmPassword"
              type="password"
              placeholder="Confirm Password"
              value={formData.confirmPassword}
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
              Register
            </Button>
          </form>

          <p className="text-center text-slate-400 mt-6">
            Already have an account?{' '}
            <button
              onClick={() => navigate('/login')}
              className="text-accent hover:underline"
            >
              Login
            </button>
          </p>
        </div>
      </div>
    </div>
  )
}

export default RegisterPage
