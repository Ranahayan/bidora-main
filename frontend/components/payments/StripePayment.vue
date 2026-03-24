<script setup lang="ts">
import { ref } from 'vue';

declare global {
  interface Window {
    Stripe?: any
  }
}

const props = defineProps<{
  clientSecret: string
  amount: string
  currency: string
}>()

const emit = defineEmits<{
  success: []
  error: [message: string]
}>()

const config = useRuntimeConfig()
const uiStore = useUiStore()

const stripe = ref<any>(null)
const elements = ref<any>(null)
const isLoading = ref(false)
const errorMessage = ref('')
const paymentElementContainer = ref<HTMLElement | null>(null)
const isStripeLoaded = ref(false)

// Load Stripe.js from CDN
async function loadStripeScript(): Promise<any> {
  if (window.Stripe) {
    return window.Stripe
  }

  return new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = 'https://js.stripe.com/v3/'
    script.async = true
    script.onload = () => {
      if (window.Stripe) {
        resolve(window.Stripe)
      } else {
        reject(new Error('Stripe failed to load'))
      }
    }
    script.onerror = () => reject(new Error('Failed to load Stripe script'))
    document.head.appendChild(script)
  })
}

onMounted(async () => {
  if (!config.public.stripePublicKey) {
    errorMessage.value = 'Stripe is not configured. Please contact support.'
    return
  }

  try {
    // Load Stripe from CDN
    const Stripe = await loadStripeScript()
    stripe.value = Stripe(config.public.stripePublicKey)
    isStripeLoaded.value = true

    if (!stripe.value) {
      errorMessage.value = 'Failed to initialize Stripe'
      return
    }

    // Create Stripe Elements
    elements.value = stripe.value.elements({
      clientSecret: props.clientSecret,
      appearance: {
        theme: 'stripe',
        variables: {
          colorPrimary: '#4f46e5',
          colorBackground: '#ffffff',
          colorText: '#1f2937',
          colorDanger: '#ef4444',
          fontFamily: 'system-ui, sans-serif',
          spacingUnit: '4px',
          borderRadius: '8px',
        },
      },
    })

    // Create and mount payment element
    const paymentElement = elements.value.create('payment', {
      layout: 'tabs',
    })

    if (paymentElementContainer.value) {
      paymentElement.mount(paymentElementContainer.value)
    }
  } catch (error) {
    console.error('Error initializing Stripe:', error)
    errorMessage.value = 'Failed to initialize payment form'
  }
})

async function handleSubmit() {
  if (!stripe.value || !elements.value) {
    errorMessage.value = 'Payment system not ready'
    return
  }

  isLoading.value = true
  errorMessage.value = ''

  try {
    const { error, paymentIntent } = await stripe.value.confirmPayment({
      elements: elements.value,
      confirmParams: {
        return_url: `${window.location.origin}/checkout/payment-complete`,
      },
      redirect: 'if_required',
    })

    if (error) {
      errorMessage.value = error.message || 'Payment failed'
      emit('error', errorMessage.value)
    } else if (paymentIntent && paymentIntent.status === 'succeeded') {
      emit('success')
    } else if (paymentIntent && paymentIntent.status === 'requires_action') {
      // 3D Secure authentication needed - Stripe handles this automatically
      errorMessage.value = 'Additional authentication required'
    }
  } catch (error: any) {
    errorMessage.value = error.message || 'Payment processing failed'
    emit('error', errorMessage.value)
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="stripe-payment">
    <div v-if="errorMessage && !config.public.stripePublicKey" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4">
      {{ errorMessage }}
    </div>

    <form v-else @submit.prevent="handleSubmit">
      <!-- Payment Element Container -->
      <div ref="paymentElementContainer" class="mb-4 min-h-[150px]" />

      <!-- Error Message -->
      <div v-if="errorMessage" class="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4">
        {{ errorMessage }}
      </div>

      <!-- Payment Summary -->
      <div class="bg-gray-50 rounded-lg p-4 mb-4">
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
        :disabled="isLoading || !stripe"
        class="btn-primary w-full"
      >
        <span v-if="isLoading" class="flex items-center justify-center gap-2">
          <svg class="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          Processing...
        </span>
        <span v-else>Pay Now</span>
      </button>

      <!-- Security Notice -->
      <p class="text-xs text-gray-500 text-center mt-4">
        Secured by Stripe. Your payment information is encrypted.
      </p>
    </form>
  </div>
</template>
