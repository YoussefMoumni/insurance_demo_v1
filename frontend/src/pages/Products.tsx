import React, { useEffect, useState } from 'react'
import { Layout } from '../components/Layout'
import { 
  getProducts, 
  Product, 
  composeContent, 
  renderPage, 
  validateProduct,
  submitReview,
  exportProducts 
} from '../services/api'

export const Products: React.FC = () => {
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [processing, setProcessing] = useState<string | null>(null)
  const [selectedProducts, setSelectedProducts] = useState<string[]>([])
  const [statusFilter, setStatusFilter] = useState<string>('')

  useEffect(() => {
    loadProducts()
  }, [statusFilter])

  const loadProducts = async () => {
    try {
      const data = await getProducts(statusFilter || undefined)
      setProducts(data.items)
    } catch (error) {
      console.error('Failed to load products:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleCompose = async (productId: string) => {
    setProcessing(productId)
    try {
      await composeContent(productId)
      await loadProducts()
      alert('Content composed successfully')
    } catch (error) {
      alert('Failed to compose content: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setProcessing(null)
    }
  }

  const handleRender = async (productId: string) => {
    setProcessing(productId)
    try {
      await renderPage(productId)
      await loadProducts()
      alert('Page rendered successfully')
    } catch (error) {
      alert('Failed to render page: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setProcessing(null)
    }
  }

  const handleValidate = async (productId: string) => {
    setProcessing(productId)
    try {
      await validateProduct(productId)
      await loadProducts()
      alert('Validation completed')
    } catch (error) {
      alert('Failed to validate: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setProcessing(null)
    }
  }

  const handleApprove = async (productId: string) => {
    setProcessing(productId)
    try {
      await submitReview(productId, { decision: 'approve', reviewerId: 1 })
      await loadProducts()
      alert('Product approved')
    } catch (error) {
      alert('Failed to approve: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setProcessing(null)
    }
  }

  const handleExport = async () => {
    if (selectedProducts.length === 0) {
      alert('Please select products to export')
      return
    }
    
    setProcessing('export')
    try {
      await exportProducts({ productIds: selectedProducts })
      alert(`Exported ${selectedProducts.length} product(s)`)
      setSelectedProducts([])
      await loadProducts()
    } catch (error) {
      alert('Failed to export: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setProcessing(null)
    }
  }

  const toggleSelection = (productId: string) => {
    setSelectedProducts(prev =>
      prev.includes(productId)
        ? prev.filter(id => id !== productId)
        : [...prev, productId]
    )
  }

  const getNextAction = (product: Product) => {
    switch (product.status) {
      case 'extracted':
        return { label: 'Compose Content', handler: handleCompose, color: 'bg-accent' }
      case 'composed':
        return { label: 'Render Page', handler: handleRender, color: 'bg-primary' }
      case 'rendered':
        return { label: 'Validate', handler: handleValidate, color: 'bg-warm' }
      case 'validated':
        return { label: 'Approve', handler: handleApprove, color: 'bg-success' }
      case 'approved':
        return null
      default:
        return null
    }
  }

  return (
    <Layout>
      <div className="space-y-6 animate-fade-in">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-ink mb-2">Products</h1>
            <p className="text-muted">Manage insurance product pages</p>
          </div>
          <button
            onClick={handleExport}
            disabled={selectedProducts.length === 0 || processing === 'export'}
            className="px-6 py-3 bg-primary text-white font-semibold rounded-md hover:bg-opacity-90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {processing === 'export' ? 'Exporting...' : `Export (${selectedProducts.length})`}
          </button>
        </div>

        {/* Filters */}
        <div className="bg-surface rounded-lg border border-line p-4 shadow-panel">
          <label className="block text-sm font-semibold text-ink mb-2">Filter by Status</label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-4 py-2 border border-line rounded-md focus:outline-none focus:ring-2 focus:ring-accent"
          >
            <option value="">All Statuses</option>
            <option value="extracted">Extracted</option>
            <option value="composed">Composed</option>
            <option value="rendered">Rendered</option>
            <option value="validated">Validated</option>
            <option value="approved">Approved</option>
            <option value="exported">Exported</option>
          </select>
        </div>

        {/* Products Table */}
        <div className="bg-surface rounded-lg border border-line shadow-panel overflow-hidden">
          {loading ? (
            <div className="text-center py-12">
              <div className="inline-block w-8 h-8 border-4 border-accent border-t-transparent rounded-full animate-spin"></div>
              <p className="mt-4 text-muted">Loading products...</p>
            </div>
          ) : products.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-muted">No products found. Start an ingestion to extract products.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-surface-alt border-b border-line">
                  <tr>
                    <th className="px-6 py-4 text-left text-xs font-semibold text-muted uppercase tracking-wider">
                      <input
                        type="checkbox"
                        checked={selectedProducts.length === products.filter(p => p.status === 'approved').length}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedProducts(products.filter(p => p.status === 'approved').map(p => p.productId))
                          } else {
                            setSelectedProducts([])
                          }
                        }}
                        className="rounded"
                      />
                    </th>
                    <th className="px-6 py-4 text-left text-xs font-semibold text-muted uppercase tracking-wider">Product Name</th>
                    <th className="px-6 py-4 text-left text-xs font-semibold text-muted uppercase tracking-wider">Status</th>
                    <th className="px-6 py-4 text-left text-xs font-semibold text-muted uppercase tracking-wider">Evidence</th>
                    <th className="px-6 py-4 text-left text-xs font-semibold text-muted uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {products.map((product) => {
                    const nextAction = getNextAction(product)
                    return (
                      <tr key={product.productId} className="hover:bg-surface-alt transition-colors">
                        <td className="px-6 py-4">
                          <input
                            type="checkbox"
                            checked={selectedProducts.includes(product.productId)}
                            onChange={() => toggleSelection(product.productId)}
                            disabled={product.status !== 'approved'}
                            className="rounded"
                          />
                        </td>
                        <td className="px-6 py-4">
                          <div className="font-semibold text-ink">{product.productName}</div>
                          <div className="text-sm text-muted">{product.productId}</div>
                        </td>
                        <td className="px-6 py-4">
                          <span className={`inline-block px-3 py-1 text-xs font-semibold rounded-full ${
                            product.status === 'approved' ? 'bg-success/10 text-success' :
                            product.status === 'validated' ? 'bg-accent/10 text-accent' :
                            product.status === 'rendered' ? 'bg-primary/10 text-primary' :
                            product.status === 'composed' ? 'bg-warm/10 text-warm' :
                            'bg-muted/10 text-muted'
                          }`}>
                            {product.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-muted">{product.evidenceCount} spans</td>
                        <td className="px-6 py-4">
                          {nextAction && (
                            <button
                              onClick={() => nextAction.handler(product.productId)}
                              disabled={processing === product.productId}
                              className={`px-4 py-2 ${nextAction.color} text-white text-sm font-semibold rounded-md hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed`}
                            >
                              {processing === product.productId ? 'Processing...' : nextAction.label}
                            </button>
                          )}
                          {product.status === 'approved' && (
                            <span className="text-sm text-success font-semibold">Ready to Export</span>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}
