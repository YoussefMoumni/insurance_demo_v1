import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Layout } from '../components/Layout'
import { startIngestion, IngestionCreate } from '../services/api'

export const Ingestion: React.FC = () => {
  const [contextId, setContextId] = useState('ctx_85fb074acc1c')
  const [sourceLocator, setSourceLocator] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setResult(null)

    try {
      const data: IngestionCreate = {
        contextId,
        sourceLocator: sourceLocator || undefined,
      }
      const response = await startIngestion(data)
      setResult(response)
      
      // Auto-navigate to products after 2 seconds
      setTimeout(() => {
        navigate('/products')
      }, 2000)
    } catch (error) {
      alert('Failed to start ingestion: ' + (error instanceof Error ? error.message : 'Unknown error'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="max-w-3xl animate-fade-in">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-ink mb-2">Source Ingestion</h1>
          <p className="text-muted">Retrieve authoritative context and extract insurance products</p>
        </div>

        <div className="bg-surface rounded-lg border border-line p-8 shadow-panel">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="contextId" className="block text-sm font-semibold text-ink mb-2">
                Context ID *
              </label>
              <input
                id="contextId"
                type="text"
                value={contextId}
                onChange={(e) => setContextId(e.target.value)}
                className="w-full px-4 py-3 border border-line rounded-md focus:outline-none focus:ring-2 focus:ring-accent"
                placeholder="ctx_85fb074acc1c"
                required
              />
              <p className="mt-2 text-sm text-muted">
                The authoritative source context identifier for Socle PRN Assurance
              </p>
            </div>

            <div>
              <label htmlFor="sourceLocator" className="block text-sm font-semibold text-ink mb-2">
                Source Locator (optional)
              </label>
              <input
                id="sourceLocator"
                type="text"
                value={sourceLocator}
                onChange={(e) => setSourceLocator(e.target.value)}
                className="w-full px-4 py-3 border border-line rounded-md focus:outline-none focus:ring-2 focus:ring-accent"
                placeholder="Optional URL or path to source"
              />
              <p className="mt-2 text-sm text-muted">
                Additional locator information if needed for retrieval
              </p>
            </div>

            <div className="bg-surface-alt rounded-md p-4 border border-line">
              <h3 className="text-sm font-semibold text-ink mb-2">What happens during ingestion:</h3>
              <ul className="text-sm text-muted space-y-1">
                <li>• Retrieve authoritative source context</li>
                <li>• Parse and normalize source content</li>
                <li>• Extract insurance product names</li>
                <li>• Capture evidence spans from source</li>
                <li>• Create product records with traceability</li>
              </ul>
            </div>

            <button
              type="submit"
              disabled={loading || !contextId}
              className="w-full bg-primary text-white font-semibold py-3 rounded-md hover:bg-opacity-90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Starting Ingestion...' : 'Start Ingestion'}
            </button>
          </form>

          {result && (
            <div className="mt-6 p-4 bg-success/10 border border-success/20 rounded-md animate-fade-in">
              <h3 className="text-success font-semibold mb-2">✓ Ingestion Started</h3>
              <div className="text-sm space-y-1">
                <p className="text-muted">Run ID: <span className="font-mono text-ink">{result.runId}</span></p>
                <p className="text-muted">Status: <span className="font-semibold text-success">{result.status}</span></p>
                {result.sourceVersion && (
                  <p className="text-muted">Source Version: <span className="font-mono text-ink">{result.sourceVersion}</span></p>
                )}
              </div>
              <p className="mt-3 text-sm text-muted">Redirecting to products page...</p>
            </div>
          )}
        </div>

        {/* Info Panel */}
        <div className="mt-8 bg-surface rounded-lg border border-line p-6 shadow-panel">
          <h2 className="text-lg font-bold text-ink mb-4">Ingestion Workflow</h2>
          <div className="space-y-4">
            <div className="flex items-start gap-4">
              <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-primary font-bold">1</span>
              </div>
              <div>
                <h3 className="font-semibold text-ink">Source Retrieval</h3>
                <p className="text-sm text-muted">Securely access the authoritative Socle PRN Assurance context</p>
              </div>
            </div>

            <div className="flex items-start gap-4">
              <div className="w-10 h-10 bg-accent/10 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-accent font-bold">2</span>
              </div>
              <div>
                <h3 className="font-semibold text-ink">Product Extraction</h3>
                <p className="text-sm text-muted">Identify all explicitly available insurance products with evidence</p>
              </div>
            </div>

            <div className="flex items-start gap-4">
              <div className="w-10 h-10 bg-warm/10 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-warm font-bold">3</span>
              </div>
              <div>
                <h3 className="font-semibold text-ink">Ready for Composition</h3>
                <p className="text-sm text-muted">Products are now ready for bilingual content composition</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}
