import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

interface LayoutProps {
  children: React.ReactNode
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const { logout } = useAuth()
  const location = useLocation()

  const navItems = [
    { path: '/', label: 'Dashboard' },
    { path: '/products', label: 'Products' },
    { path: '/ingestion', label: 'Ingestion' },
  ]

  return (
    <div className="app-layout min-h-screen bg-gradient-to-b from-[#f8fbff] to-bg">
      <aside className="app-sidebar w-60 bg-surface border-r border-line shadow-panel">
        <div className="p-6">
          <h2 className="text-xl font-bold text-primary mb-2">Socle PRN</h2>
          <p className="text-sm text-muted">Product Page Generation</p>
        </div>
        
        <nav className="px-3 space-y-1">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`block px-4 py-3 rounded-md text-sm font-semibold transition-colors ${
                location.pathname === item.path
                  ? 'bg-accent text-white'
                  : 'text-ink hover:bg-surface-alt'
              }`}
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="absolute bottom-6 left-3 right-3">
          <button
            onClick={logout}
            className="w-full px-4 py-3 text-sm font-semibold text-danger hover:bg-red-50 rounded-md transition-colors"
          >
            Logout
          </button>
        </div>
      </aside>

      <main className="app-main flex-1 overflow-auto">
        <div className="max-w-7xl mx-auto p-8">
          {children}
        </div>
      </main>
    </div>
  )
}
