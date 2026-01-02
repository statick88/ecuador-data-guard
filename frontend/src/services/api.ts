import axios, { AxiosInstance, AxiosError } from 'axios'
import type { ApiResponse } from '@/types'

// Crear instancia de axios
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Interceptor para agregar token
api.interceptors.request.use(
  (config) => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Interceptor para manejar errores
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Token expirado, intentar refresh
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const response = await axios.post(
            `${process.env.NEXT_PUBLIC_API_URL}/auth/refresh`,
            { refresh_token: refreshToken }
          )
          
          const { access_token, refresh_token } = response.data
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('refresh_token', refresh_token)
          
          // Reintentar request original
          if (error.config) {
            error.config.headers.Authorization = `Bearer ${access_token}`
            return axios(error.config)
          }
        } catch {
          // Refresh falló, logout
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          if (typeof window !== 'undefined') {
            window.location.href = '/login'
          }
        }
      }
    }
    return Promise.reject(error)
  }
)

// Funciones helper para API
export const apiClient = {
  // Auth
  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password })
    return response.data
  },
  
  register: async (data: Record<string, unknown>) => {
    const response = await api.post('/auth/register', data)
    return response.data
  },
  
  refreshToken: async (refresh_token: string) => {
    const response = await api.post('/auth/refresh', { refresh_token })
    return response.data
  },
  
  logout: async () => {
    const response = await api.post('/auth/logout')
    return response.data
  },
  
  getProfile: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },
  
  // Gap Analysis
  createGapAnalysis: async (data: Record<string, unknown>) => {
    const response = await api.post('/gap-analyses', data)
    return response.data
  },
  
  listGapAnalyses: async (params?: { page?: number; per_page?: number }) => {
    const response = await api.get('/gap-analyses', { params })
    return response.data
  },
  
  getGapAnalysis: async (analysisId: string) => {
    const response = await api.get(`/gap-analyses/${analysisId}`)
    return response.data
  },
  
  getRiskMatrix: async (analysisId: string) => {
    const response = await api.get(`/gap-analyses/${analysisId}/risk-matrix`)
    return response.data
  },
  
  calculatePenalties: async (data: Record<string, unknown>) => {
    const response = await api.post('/gap-analyses/penalties/calculate', data)
    return response.data
  },
  
  // ARCO
  createARCORequest: async (data: Record<string, unknown>) => {
    const response = await api.post('/arco/requests', data)
    return response.data
  },
  
  listARCORequests: async (params?: { page?: number; per_page?: number; status?: string }) => {
    const response = await api.get('/arco/requests', { params })
    return response.data
  },
  
  getARCORequest: async (requestId: string) => {
    const response = await api.get(`/arco/requests/${requestId}`)
    return response.data
  },
  
  respondARCORequest: async (requestId: string, data: Record<string, unknown>) => {
    const response = await api.post(`/arco/requests/${requestId}/respond`, data)
    return response.data
  },
  
  // RAT
  createRAT: async (data: Record<string, unknown>) => {
    const response = await api.post('/rat', data)
    return response.data
  },
  
  listRATRegistries: async (params?: { page?: number; per_page?: number }) => {
    const response = await api.get('/rat', { params })
    return response.data
  },
  
  getRATRegistry: async (registryId: string) => {
    const response = await api.get(`/rat/${registryId}`)
    return response.data
  },
  
  validateRAT: async (registryId: string) => {
    const response = await api.get(`/rat/${registryId}/validate`)
    return response.data
  },
  
  // Notifications
  listNotifications: async (params?: { page?: number; per_page?: number; unread_only?: boolean }) => {
    const response = await api.get('/notifications', { params })
    return response.data
  },
  
  markNotificationRead: async (notificationId: string) => {
    const response = await api.put(`/notifications/${notificationId}/read`)
    return response.data
  },
  
  markAllNotificationsRead: async () => {
    const response = await api.put('/notifications/read-all')
    return response.data
  },
  
  getNotificationPreferences: async () => {
    const response = await api.get('/notifications/preferences')
    return response.data
  },
  
  updateNotificationPreferences: async (preferences: Record<string, unknown>) => {
    const response = await api.put('/notifications/preferences', { preferences })
    return response.data
  },
  
  // Admin
  listCompanies: async (params?: { page?: number; per_page?: number; is_active?: boolean }) => {
    const response = await api.get('/admin/companies', { params })
    return response.data
  },
  
  getCompanyDetails: async (companyId: string) => {
    const response = await api.get(`/admin/companies/${companyId}`)
    return response.data
  },
  
  listUsers: async (params?: { page?: number; per_page?: number; company_id?: string; role?: string }) => {
    const response = await api.get('/admin/users', { params })
    return response.data
  },
  
  getSystemStatistics: async () => {
    const response = await api.get('/admin/statistics')
    return response.data
  },
  
  // Health check
  healthCheck: async () => {
    const response = await api.get('/health')
    return response.data
  },
}

export default apiClient
