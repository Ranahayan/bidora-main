<script setup lang="ts">
definePageMeta({
  layout: 'auth',
  middleware: 'guest',
})

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const password = ref('')
const passwordConfirm = ref('')
const isLoading = ref(false)
const isSuccess = ref(false)
const error = ref('')

// Get token and uid from URL query params
const uid = computed(() => route.query.uid as string || '')
const token = computed(() => route.query.token as string || '')

useHead({
  title: 'Reset Password - Bidora',
})

// Check if we have required params
const hasValidParams = computed(() => uid.value && token.value)

async function handleSubmit() {
  error.value = ''

  if (password.value !== passwordConfirm.value) {
    error.value = 'Passwords do not match'
    return
  }

  if (password.value.length < 8) {
    error.value = 'Password must be at least 8 characters'
    return
  }

  isLoading.value = true

  try {
    await $api('/auth/password/reset/confirm/', {
      method: 'POST',
      body: {
        uid: uid.value,
        token: token.value,
        new_password: password.value,
        new_password_confirm: passwordConfirm.value,
      },
    })
    isSuccess.value = true
  } catch (e: any) {
    error.value = e.data?.detail || 'Failed to reset password. The link may have expired.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 text-center mb-6">Reset your password</h2>

    <!-- Success State -->
    <div v-if="isSuccess" class="text-center">
      <div class="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-md mb-6">
        Your password has been reset successfully!
      </div>
      <NuxtLink to="/auth/login" class="btn-primary inline-block">
        Sign In
      </NuxtLink>
    </div>

    <!-- Invalid Link -->
    <div v-else-if="!hasValidParams" class="text-center">
      <div class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
        Invalid password reset link. Please request a new one.
      </div>
      <NuxtLink to="/auth/forgot-password" class="text-primary-600 hover:text-primary-500 font-medium">
        Request New Reset Link
      </NuxtLink>
    </div>

    <!-- Reset Form -->
    <form v-else @submit.prevent="handleSubmit" class="space-y-6">
      <p class="text-sm text-gray-600 text-center">
        Enter your new password below.
      </p>

      <div v-if="error" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
        {{ error }}
      </div>

      <div>
        <label for="password" class="label">New Password</label>
        <input
          id="password"
          v-model="password"
          type="password"
          required
          minlength="8"
          class="input"
          placeholder="Enter new password"
        >
      </div>

      <div>
        <label for="passwordConfirm" class="label">Confirm New Password</label>
        <input
          id="passwordConfirm"
          v-model="passwordConfirm"
          type="password"
          required
          minlength="8"
          class="input"
          placeholder="Confirm new password"
        >
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full btn-primary"
      >
        <span v-if="isLoading">Resetting...</span>
        <span v-else>Reset Password</span>
      </button>

      <p class="text-center">
        <NuxtLink to="/auth/login" class="text-sm text-primary-600 hover:text-primary-500">
          Back to Sign In
        </NuxtLink>
      </p>
    </form>
  </div>
</template>
