import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getProducts, Product } from '../services/api'
import { Layout } from '../components/Layout'

export const Dashboard: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProducts()
  }, [])

  const loadProducts = async () => {
    try {
      const data = await getProducts()
      setProducts(data.items)
    } catch (error) {
      console.error('Failed to load products:', error)
    } finally {
      setLoading(false)
    }
  }

  const statusCounts = {
    total: products.length,
    extracted: products.filter(p => p.status === 'extracted').length,
    composed: products.filter(p => p.status === 'composed').length,
    rendered: products.filter(p => p.status === 'rendered').length,
    validated: products.filter(p => p.status === 'validated').length,
    approved: products.filter(p => p.status === 'approved').length,
  }

  return (
    <Layout>
      <div className="space-y-8 animate-fade-in">
        <div>
          <h1 className="text-4xl font-bold text-ink mb-2">Dashboard</h1>
          <p className="text-muted">Socle PRN Assurance Product Page Generation Platform</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-surface rounded-lg border border-line p-6 shadow-panel">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-muted uppercase tracking-wider">Total Products</h3>
              <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                <span className="text-primary font-bold">📦</span>
              </div>
            </div>
            <p className="text-3xl font-bold text-ink">{statusCounts.total}</p>
          </div>

          <div className="bg-surface rounded-lg border border-line p-6 shadow-panel">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-muted uppercase tracking-wider">Approved</h3>
              <div className="w-10 h-10 bg-success/10 rounded-full flex items-center justify-center">
                <span className="text-success font-bold">✓</span>
              </div>
            </div>
            <p className="text-3xl font-bold text-success">{statusCounts.approved}</p>
          </div>

          <div className="bg-surface rounded-lg border border-line p-6 shadow-panel">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-muted uppercase tracking-wider">In Progress</h3>
              <div className="w-10 h-10 bg-accent/10 rounded-full flex items-center justify-center">
                <span className="text-accent font-bold">⟳</span>
              </div>
            </div>
            <p className="text-3xl font-bold text-accent">
              {statusCounts.extracted + statusCounts.composed + statusCounts.rendered + statusCounts.validated}
            </p>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-surface rounded-lg border border-line p-6 shadow-panel">
          <h2 className="text-xl font-bold text-ink mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Link
              to="/ingestion"
              className="flex items-center gap-4 p-4 border border-line rounded-md hover:border-accent hover:bg-surface-alt transition-colors"
            >
              <div className="w-12 h-12 bg-primary/10 rounded-md flex items-center justify-center flex-shrink-0">
                <span className="text-2xl">📥</span>
              </div>
              <div>
                <h3 className="font-semibold text-ink">Start Ingestion</h3>
                <p className="text-sm text-muted">Retrieve source context and extract products</p>
              </div>
            </Link>

            <Link
              to="/products"
              className="flex items-center gap-4 p-4 border border-line rounded-md hover:border-accent hover:bg-surface-alt transition-colors"
            >
              <div className="w-12 h-12 bg-accent/10 rounded-md flex items-center justify-center flex-shrink-0">
                <span className="text-2xl">📄</span>
              </div>
              <div>
                <h3 className="font-semibold text-ink">View Products</h3>
                <p className="text-sm text-muted">Browse and manage product pages</p>
              </div>
            </Link>
          </div>
        </div>

        {/* Recent Products */}
        {!loading && products.length > 0 && (
          <div className="bg-surface rounded-lg border border-line p-6 shadow-panel">
            <h2 className="text-xl font-bold text-ink mb-4">Recent Products</h2>
            <div className="space-y-3">
              {products.slice(0, 5).map((product) => (
                <div
                  key={product.productId}
                  className="flex items-center justify-between p-4 border border-line rounded-md hover:border-accent transition-colors"
                >
                  <div>
                    <h3 className="font-semibold text-ink">{product.productName}</h3>
                    <p className="text-sm text-muted">Evidence: {product.evidenceCount} spans</p>
                  </div>
                  <div className="text-right">
                    <span className={`inline-block px-3 py-1 text-xs font-semibold rounded-full ${
                      product.status === 'approved' ? 'bg-success/10 text-success' :
                      product.status === 'validated' ? 'bg-accent/10 text-accent' :
                      'bg-muted/10 text-muted'
                    }`}>
                      {product.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
            <Link
              to="/products"
              className="block mt-4 text-center text-accent font-semibold hover:underline"
            >
              View All Products →
            </Link>
          </div>
        )}

        {loading && (
          <div className="text-center py-12">
            <div className="inline-block w-8 h-8 border-4 border-accent border-t-transparent rounded-full animate-spin"></div>
            <p className="mt-4 text-muted">Loading...</p>
          </div>
        )}
      </div>
    </Layout>
  )
}
