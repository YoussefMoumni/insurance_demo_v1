import React, { createContext, useContext, useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { login as apiLogin, LoginRequest } from '../services/api'
import sharedConfig from '../../shared_config.json'

interface AuthContextType {
  isAuthenticated: boolean
  login: (credentials: LoginRequest) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const token = localStorage.getItem(sharedConfig.auth.storage_key)
    setIsAuthenticated(!!token)
  }, [])

  const login = async (credentials: LoginRequest) => {
    const response = await apiLogin(credentials)
    localStorage.setItem(sharedConfig.auth.storage_key, response[sharedConfig.auth.login_response.token_field as keyof typeof response] as string)
    setIsAuthenticated(true)
    navigate('/')
  }

  const logout = () => {
    localStorage.removeItem(sharedConfig.auth.storage_key)
    setIsAuthenticated(false)
    navigate('/login')
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
