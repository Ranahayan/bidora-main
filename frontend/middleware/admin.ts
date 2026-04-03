export default defineNuxtRouteMiddleware(async (to) => {
  const authStore = useAuthStore()

  // On client, wait for auth initialization
  if (import.meta.client && !authStore.isInitialized) {
    await authStore.initializeAuth()
  }

  // On server, skip auth check (cookies not accessible in middleware)
  if (import.meta.server) {
    return
  }

  // Check if user is authenticated
  if (!authStore.isAuthenticated) {
    return navigateTo({
      path: '/auth/login',
      query: { redirect: to.fullPath },
    }, { external: true })
  }

  // Check if user is admin
  if (!authStore.isAdmin) {
    return navigateTo('/', { external: true })
  }
})
