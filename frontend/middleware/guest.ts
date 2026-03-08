export default defineNuxtRouteMiddleware(async () => {
  const authStore = useAuthStore()

  // On client, wait for auth initialization
  if (import.meta.client && !authStore.isInitialized) {
    await authStore.initializeAuth()
  }

  // On server, skip auth check (cookies not accessible in middleware)
  if (import.meta.server) {
    return
  }

  // Redirect authenticated users away from guest pages (login, register)
  if (authStore.isAuthenticated) {
    // Redirect admins to admin dashboard, others to home
    if (authStore.isAdmin) {
      return navigateTo('/admin', { replace: true })
    }
    return navigateTo('/', { replace: true })
  }
})
