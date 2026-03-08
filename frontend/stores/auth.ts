import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface User {
  id: number
  email: string
  first_name?: string
  last_name?: string
  role: 'admin' | 'customer'
  wallet_balance?: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const isLoading = ref(false)
  const isInitialized = ref(false)
  const error = ref<string | null>(null)

  const isAuthenticated = computed(() => !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isCustomer = computed(() => user.value?.role === 'customer')
  const walletBalance = computed(() => parseFloat(user.value?.wallet_balance || '0'))

  async function initializeAuth() {
    // Skip on server - auth is handled by cookies which the server can't read directly
    if (import.meta.server) return
    if (isInitialized.value) return

    isLoading.value = true
    try {
      // Try to fetch user with existing cookie
      await fetchUser()
    } catch (e) {
      // Not authenticated or token expired
      user.value = null
    } finally {
      isLoading.value = false
      isInitialized.value = true
    }
  }

  async function login(email: string, password: string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const data = await $api('/auth/login/', {
        method: 'POST',
        body: { email, password },
      })
      // Server sets HTTP-Only cookies, we just get user data back
      user.value = data.user
      return data
    } catch (e: any) {
      error.value = e.data?.detail || 'Login failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function register(data: Record<string, any>) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const response = await $api('/auth/register/', {
        method: 'POST',
        body: data,
      })
      // Server sets HTTP-Only cookies, we just get user data back
      user.value = response.user
      return response
    } catch (e: any) {
      error.value = e.data || 'Registration failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    const { $api } = useNuxtApp()
    if (import.meta.server) return

    try {
      await $api('/auth/logout/', {
        method: 'POST',
      })
    } catch (e) {
      // Ignore logout errors
    } finally {
      user.value = null
    }
  }

  async function fetchUser() {
    const { $api } = useNuxtApp()
    isLoading.value = true
    try {
      user.value = await $api('/auth/me/')
    } catch (e) {
      user.value = null
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function updateProfile(data: Record<string, any>) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      user.value = await $api('/auth/me/', {
        method: 'PATCH',
        body: data,
      })
    } catch (e: any) {
      error.value = e.data || 'Update failed'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  function clearUser() {
    user.value = null
  }

  return {
    user,
    isLoading,
    isInitialized,
    error,
    isAuthenticated,
    isAdmin,
    isCustomer,
    walletBalance,
    initializeAuth,
    login,
    register,
    logout,
    fetchUser,
    updateProfile,
    clearUser,
  }
})
