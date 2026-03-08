<script setup lang="ts">
definePageMeta({
  layout: 'auth',
  middleware: 'guest',
})

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const email = ref('')
const isLoading = ref(false)
const isSubmitted = ref(false)

useHead({
  title: 'Forgot Password - Bidora',
})

async function handleSubmit() {
  isLoading.value = true

  try {
    await $api('/auth/password/reset/', {
      method: 'POST',
      body: { email: email.value },
    })
    isSubmitted.value = true
  } catch (error) {
    // Still show success to prevent email enumeration
    isSubmitted.value = true
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 text-center mb-6">Reset your password</h2>

    <div v-if="isSubmitted" class="text-center">
      <div class="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-md mb-6">
        If an account exists with that email, we've sent password reset instructions.
      </div>
      <NuxtLink to="/auth/login" class="text-primary-600 hover:text-primary-500 font-medium">
        Back to Sign In
      </NuxtLink>
    </div>

    <form v-else @submit.prevent="handleSubmit" class="space-y-6">
      <p class="text-sm text-gray-600 text-center">
        Enter your email address and we'll send you instructions to reset your password.
      </p>

      <div>
        <label for="email" class="label">Email address</label>
        <input
          id="email"
          v-model="email"
          type="email"
          required
          class="input"
          placeholder="you@example.com"
        >
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full btn-primary"
      >
        <span v-if="isLoading">Sending...</span>
        <span v-else>Send Reset Instructions</span>
      </button>

      <p class="text-center">
        <NuxtLink to="/auth/login" class="text-sm text-primary-600 hover:text-primary-500">
          Back to Sign In
        </NuxtLink>
      </p>
    </form>
  </div>
</template>
