export default defineNuxtPlugin(() => {
  const config = useRuntimeConfig()

  const api = $fetch.create({
    baseURL: config.public.apiUrl as string,
    credentials: 'include', // Send cookies with requests
    onRequest({ options }) {
      // Get CSRF token from cookie for mutation requests
      if (!import.meta.server) {
        const method = (options.method || 'GET').toUpperCase()
        if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
          const csrfToken = getCookie('csrftoken')
          if (csrfToken) {
            options.headers = {
              ...options.headers,
              'X-CSRFToken': csrfToken,
            }
          }
        }
      }
    },
    async onResponseError({ response }) {
      // Handle 401 errors - try to refresh token
      if (response.status === 401 && !import.meta.server) {
        try {
          // Try to refresh the token (cookie-based)
          await $fetch(`${config.public.apiUrl}/auth/token/refresh/`, {
            method: 'POST',
            credentials: 'include',
          })
          // Token refreshed successfully - caller should retry
          // Note: Automatic retry would need to be handled in the calling code
        } catch (e) {
          // Refresh failed, redirect to login
          const authStore = useAuthStore()
          authStore.clearUser()
          navigateTo('/auth/login')
        }
      }
    },
  })

  return {
    provide: {
      api,
    },
  }
})

// Helper function to get cookie value
function getCookie(name: string): string | null {
  if (import.meta.server) return null
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) {
    return parts.pop()?.split(';').shift() || null
  }
  return null
}
