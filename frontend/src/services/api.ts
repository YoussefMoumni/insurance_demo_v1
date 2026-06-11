import sharedConfig from '../../shared_config.json'

const baseUrl = import.meta.env.VITE_API_URL ?? `http://localhost:${sharedConfig.ports.backend}`

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem(sharedConfig.auth.storage_key)
  const headers = new Headers(options.headers)
  
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  
  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  
  const response = await fetch(`${baseUrl}${sharedConfig.api_base_path}${path}`, {
    ...options,
    headers,
  })
  
  if (response.status === 401) {
    localStorage.removeItem(sharedConfig.auth.storage_key)
    window.location.href = '/login'
    throw new Error('Unauthorized')
  }
  
  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || 'Request failed')
  }
  
  if (response.status === 204) {
    return null as T
  }
  
  return response.json() as Promise<T>
}

// Auth
export interface LoginRequest {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
}

export const login = (credentials: LoginRequest) =>
  request<LoginResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(credentials),
  })

// Ingestion
export interface IngestionCreate {
  contextId: string
  sourceLocator?: string
}

export interface IngestionRun {
  runId: string
  contextId: string
  status: string
  sourceVersion?: string
  startedAt: string
  completedAt?: string
}

export const startIngestion = (data: IngestionCreate) =>
  request<IngestionRun>('/ingestions', {
    method: 'POST',
    body: JSON.stringify(data),
  })

export const getIngestion = (runId: string) =>
  request<IngestionRun>(`/ingestions/${runId}`)

// Products
export interface Product {
  productId: string
  productName: string
  status: string
  evidenceCount: number
  sourceVersion?: string
}

export interface ProductList {
  items: Product[]
}

export const getProducts = (status?: string) => {
  const query = status ? `?status=${status}` : ''
  return request<ProductList>(`/products${query}`)
}

export const composeContent = (productId: string) =>
  request(`/products/${productId}/compose`, { method: 'POST' })

export const renderPage = (productId: string) =>
  request(`/products/${productId}/render`, { method: 'POST' })

export const validateProduct = (productId: string) =>
  request(`/products/${productId}/validate`, { method: 'POST' })

export interface ReviewSubmit {
  decision: 'approve' | 'reject'
  reviewerId: number
  comments?: string
}

export const submitReview = (productId: string, data: ReviewSubmit) =>
  request(`/products/${productId}/review`, {
    method: 'POST',
    body: JSON.stringify(data),
  })

// Export
export interface ExportRequest {
  productIds: string[]
}

export const exportProducts = (data: ExportRequest) =>
  request('/exports', {
    method: 'POST',
    body: JSON.stringify(data),
  })
