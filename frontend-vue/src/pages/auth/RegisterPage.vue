<script setup>
import { ref } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth.store'
import { useUiStore } from '@/stores/ui.store'

const router = useRouter()
const authStore = useAuthStore()
const uiStore = useUiStore()

const form = ref({
  email: '',
  password: '',
  password_confirm: '',
  first_name: '',
  last_name: '',
})
const isLoading = ref(false)
const errors = ref({})

async function handleSubmit() {
  errors.value = {}
  isLoading.value = true

  try {
    await authStore.register(form.value)
    uiStore.showSuccess('Registration successful!')
    router.push('/')
  } catch (e) {
    if (e.response?.data) {
      errors.value = e.response.data
    } else {
      errors.value = { general: 'Registration failed. Please try again.' }
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 text-center mb-6">Create your account</h2>

    <form @submit.prevent="handleSubmit" class="space-y-6">
      <div v-if="errors.general" class="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-md text-sm">
        {{ errors.general }}
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label for="first_name" class="label">First Name</label>
          <input
            id="first_name"
            v-model="form.first_name"
            type="text"
            class="input"
            placeholder="John"
          >
        </div>
        <div>
          <label for="last_name" class="label">Last Name</label>
          <input
            id="last_name"
            v-model="form.last_name"
            type="text"
            class="input"
            placeholder="Doe"
          >
        </div>
      </div>

      <div>
        <label for="email" class="label">Email address</label>
        <input
          id="email"
          v-model="form.email"
          type="email"
          required
          class="input"
          :class="{ 'border-red-500': errors.email }"
          placeholder="you@example.com"
        >
        <p v-if="errors.email" class="mt-1 text-sm text-red-600">{{ errors.email[0] }}</p>
      </div>

      <div>
        <label for="password" class="label">Password</label>
        <input
          id="password"
          v-model="form.password"
          type="password"
          required
          class="input"
          :class="{ 'border-red-500': errors.password }"
          placeholder="Create a password"
        >
        <p v-if="errors.password" class="mt-1 text-sm text-red-600">{{ errors.password[0] }}</p>
      </div>

      <div>
        <label for="password_confirm" class="label">Confirm Password</label>
        <input
          id="password_confirm"
          v-model="form.password_confirm"
          type="password"
          required
          class="input"
          :class="{ 'border-red-500': errors.password_confirm }"
          placeholder="Confirm your password"
        >
        <p v-if="errors.password_confirm" class="mt-1 text-sm text-red-600">{{ errors.password_confirm[0] }}</p>
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full btn-primary"
      >
        <span v-if="isLoading">Creating account...</span>
        <span v-else>Create account</span>
      </button>
    </form>

    <p class="mt-6 text-center text-sm text-gray-600">
      Already have an account?
      <RouterLink to="/auth/login" class="text-primary-600 hover:text-primary-500 font-medium">
        Sign in
      </RouterLink>
    </p>
  </div>
</template>
