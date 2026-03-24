<script setup lang="ts">
import { ref } from 'vue';

const props = defineProps<{
  clientSecret: string
  amount: string
  currency: string
}>()

const emit = defineEmits<{
  success: []
  error: [message: string]
}>()

const isLoading = ref(false)
const cardNumber = ref('4242 4242 4242 4242')
const expiry = ref('12/28')
const cvc = ref('123')

async function handleSubmit() {
  isLoading.value = true

  // Simulate payment processing delay
  await new Promise(resolve => setTimeout(resolve, 1500))

  // Mock always succeeds with test card
  if (cardNumber.value.replace(/\s/g, '') === '4242424242424242') {
    emit('success')
  } else if (cardNumber.value.replace(/\s/g, '') === '4000000000000002') {
    emit('error', 'Card declined')
  } else {
    emit('success')
  }

  isLoading.value = false
}
</script>

<template>
  <div class="mock-payment">
    <div class="bg-yellow-50 border border-yellow-200 text-yellow-800 px-4 py-3 rounded-lg mb-4">
      <p class="text-sm font-medium">Test Mode</p>
      <p class="text-xs">Use card 4242 4242 4242 4242 to simulate a successful payment.</p>
    </div>

    <form @submit.prevent="handleSubmit" class="space-y-4">
      <!-- Card Number -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">Card Number</label>
        <input
          v-model="cardNumber"
          type="text"
          placeholder="4242 4242 4242 4242"
          class="input"
          maxlength="19"
        />
      </div>

      <!-- Expiry and CVC -->
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Expiry</label>
          <input
            v-model="expiry"
            type="text"
            placeholder="MM/YY"
            class="input"
            maxlength="5"
          />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">CVC</label>
          <input
            v-model="cvc"
            type="text"
            placeholder="123"
            class="input"
            maxlength="4"
          />
        </div>
      </div>

      <!-- Payment Summary -->
      <div class="bg-gray-50 rounded-lg p-4">
        <div class="flex justify-between items-center">
          <span class="text-gray-600">Amount to pay:</span>
          <span class="text-xl font-bold text-primary-600">
            {{ currency }} {{ parseFloat(amount).toFixed(2) }}
          </span>
        </div>
      </div>

      <!-- Submit Button -->
      <button
        type="submit"
        :disabled="isLoading"
        class="btn-primary w-full"
      >
        <span v-if="isLoading" class="flex items-center justify-center gap-2">
          <svg class="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          Processing...
        </span>
        <span v-else>Pay Now (Test)</span>
      </button>

      <p class="text-xs text-gray-500 text-center">
        This is a test payment. No real charges will be made.
      </p>
    </form>
  </div>
</template>
