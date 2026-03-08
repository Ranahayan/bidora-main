<script setup lang="ts">
definePageMeta({
  layout: 'auth',
  middleware: 'guest',
})

const route = useRoute()
const authStore = useAuthStore()
const uiStore = useUiStore()

const form = ref({
  email: '',
  password: '',
})
const isLoading = ref(false)
const error = ref('')

useHead({
  title: 'Sign In - Bidora',
})

async function handleSubmit() {
  error.value = ''
  isLoading.value = true

  try {
    await authStore.login(form.value.email, form.value.password)
    uiStore.showSuccess('Login successful!')

    // Redirect to specified path, or admin dashboard for admins, or home for customers
    const redirect = route.query.redirect as string
    if (redirect) {
      navigateTo(redirect)
    } else if (authStore.isAdmin) {
      navigateTo('/admin')
    } else {
      navigateTo('/')
    }
  } catch (e: any) {
    error.value = e.data?.detail || 'Login failed. Please check your credentials.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 text-center mb-6">Sign in to your account</h2>

    <form @submit.prevent="handleSubmit" class="space-y-6">
      <div v-if="error" class="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-md text-sm">
        {{ error }}
      </div>

      <div>
        <label for="email" class="label">Email address</label>
        <input
          id="email"
          v-model="form.email"
          type="email"
          required
          class="input"
          placeholder="you@example.com"
        >
      </div>

      <div>
        <label for="password" class="label">Password</label>
        <input
          id="password"
          v-model="form.password"
          type="password"
          required
          class="input"
          placeholder="Enter your password"
        >
      </div>

      <div class="flex items-center justify-between">
        <div class="flex items-center">
          <input
            id="remember"
            type="checkbox"
            class="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          >
          <label for="remember" class="ml-2 block text-sm text-gray-700">
            Remember me
          </label>
        </div>
        <NuxtLink to="/auth/forgot-password" class="text-sm text-primary-600 hover:text-primary-500">
          Forgot password?
        </NuxtLink>
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full btn-primary"
      >
        <span v-if="isLoading">Signing in...</span>
        <span v-else>Sign in</span>
      </button>
    </form>

    <p class="mt-6 text-center text-sm text-gray-600">
      Don't have an account?
      <NuxtLink :to="{ path: '/auth/register', query: route.query }" class="text-primary-600 hover:text-primary-500 font-medium">
        Sign up
      </NuxtLink>
    </p>
  </div>
</template>
