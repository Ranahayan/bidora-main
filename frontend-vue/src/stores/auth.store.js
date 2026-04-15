import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authService } from '@/services/auth.service'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  const isAuthenticated = computed(() => !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isCustomer = computed(() => user.value?.role === 'customer')

  async function initializeAuth() {
    const token = localStorage.getItem('access_token')
    if (token) {
      try {
        await fetchUser()
      } catch (e) {
        logout()
      }
    }
  }

  async function login(email, password) {
    isLoading.value = true
    error.value = null
    try {
      const data = await authService.login(email, password)
      localStorage.setItem('access_token', data.access)
      localStorage.setItem('refresh_token', data.refresh)
      user.value = data.user
      return data
    } catch (e) {
      error.value = e.response?.data?.detail || 'Login failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function register(data) {
    isLoading.value = true
    error.value = null
    try {
      const response = await authService.register(data)
      localStorage.setItem('access_token', response.access)
      localStorage.setItem('refresh_token', response.refresh)
      user.value = response.user
      return response
    } catch (e) {
      error.value = e.response?.data || 'Registration failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    const refreshToken = localStorage.getItem('refresh_token')
    try {
      if (refreshToken) {
        await authService.logout(refreshToken)
      }
    } catch (e) {
      // Ignore logout errors
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      user.value = null
    }
  }

  async function fetchUser() {
    isLoading.value = true
    try {
      user.value = await authService.getMe()
    } catch (e) {
      user.value = null
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function updateProfile(data) {
    isLoading.value = true
    error.value = null
    try {
      user.value = await authService.updateProfile(data)
    } catch (e) {
      error.value = e.response?.data || 'Update failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  return {
    user,
    isLoading,
    error,
    isAuthenticated,
    isAdmin,
    isCustomer,
    initializeAuth,
    login,
    register,
    logout,
    fetchUser,
    updateProfile,
  }
})
