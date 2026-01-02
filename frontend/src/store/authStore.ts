import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { User, AuthTokens } from '@/types'

interface AuthState {
  user: User | null
  tokens: AuthTokens | null
  isAuthenticated: boolean
  isLoading: boolean
  
  // Actions
  setAuth: (user: User, tokens: AuthTokens) => void
  logout: () => void
  updateUser: (user: Partial<User>) => void
  setLoading: (loading: boolean) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,
      isLoading: false,
      
      setAuth: (user, tokens) => set({
        user,
        tokens,
        isAuthenticated: true,
      }),
      
      logout: () => set({
        user: null,
        tokens: null,
        isAuthenticated: false,
      }),
      
      updateUser: (userData) => set((state) => ({
        user: state.user ? { ...state.user, ...userData } : null,
      })),
      
      setLoading: (loading) => set({ isLoading: loading }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        tokens: state.tokens,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)

// Selector para obtener el token
export const useAuthToken = () => {
  const tokens = useAuthStore((state) => state.tokens)
  return tokens?.access_token
}

// Selector para verificar si está autenticado
export const useIsAuthenticated = () => {
  return useAuthStore((state) => state.isAuthenticated)
}

// Selector para obtener el usuario
export const useCurrentUser = () => {
  return useAuthStore((state) => state.user)
}
