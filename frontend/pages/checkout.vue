<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const { $api } = useNuxtApp()
const cartStore = useCartStore()
const uiStore = useUiStore()
const {
  fetchGateways,
  initiatePayment,
  confirmPayment,
  availableGateways,
  selectedGateway,
  selectedGatewayType,
  isLoadingGateways,
  setSelectedGateway
} = usePayments()

// Checkout steps: 1 = shipping, 2 = payment
const currentStep = ref(1)
const isLoading = ref(false)
const orderId = ref<string | null>(null)
const paymentIntent = ref<{
  payment_id: string
  client_secret: string
  amount: string
  currency: string
} | null>(null)

const form = ref({
  shipping_address: '',
  city: '',
  state: '',
  postal_code: '',
  country: '',
  phone: '',
})

useHead({
  title: 'Checkout - Bidora',
})

// Fetch available payment gateways on mount
onMounted(async () => {
  await fetchGateways()
})

async function handleShippingSubmit() {
  if (cartStore.items.length === 0) {
    uiStore.showError('Your cart is empty')
    return
  }

  isLoading.value = true
  try {
    const orderData: Record<string, any> = {
      items: cartStore.items.map(item => ({
        product_id: item.id,
        quantity: item.quantity,
      })),
      ...form.value,
    }

    // Only include referral_code if it has a value
    if (cartStore.referralCode) {
      orderData.referral_code = cartStore.referralCode
    }

    // Create order (will be in pending_payment status)
    const order = await $api<{ id: string }>('/orders/', {
      method: 'POST',
      body: orderData,
    })

    orderId.value = order.id

    // If payment gateways are available, go to payment step
    if (availableGateways.value.length > 0) {
      // Initiate payment
      const intent = await initiatePayment(order.id, selectedGateway.value)
      if (intent) {
        paymentIntent.value = {
          payment_id: intent.payment_id,
          client_secret: intent.client_secret,
          amount: intent.amount,
          currency: intent.currency,
        }
        currentStep.value = 2
      } else {
        throw new Error('Failed to initialize payment')
      }
    } else {
      // No payment gateway configured - complete order directly
      cartStore.clearCart()
      uiStore.showSuccess('Order placed successfully!')
      navigateTo('/account/orders')
    }
  } catch (error: any) {
    console.error('Order error:', error.data || error)
    const message = error.data?.detail
      || error.data?.items?.[0]
      || error.data?.shipping_address?.[0]
      || (typeof error.data === 'object' ? JSON.stringify(error.data) : null)
      || error.message
      || 'Failed to place order'
    uiStore.showError(message)
  } finally {
    isLoading.value = false
  }
}

async function handlePaymentSuccess() {
  if (!paymentIntent.value) return

  try {
    // Confirm payment with backend
    const result = await confirmPayment(paymentIntent.value.payment_id)

    if (result.success) {
      cartStore.clearCart()
      uiStore.showSuccess('Payment successful! Your order is confirmed.')
      navigateTo('/account/orders')
    } else {
      uiStore.showError(result.error_message || 'Payment confirmation failed')
    }
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to confirm payment')
  }
}

function handlePaymentError(message: string) {
  uiStore.showError(message)
}

function goBackToShipping() {
  currentStep.value = 1
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">Checkout</h1>

    <!-- Progress Steps -->
    <div class="flex items-center justify-center mb-8">
      <div class="flex items-center">
        <div
          class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
          :class="currentStep >= 1 ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-600'"
        >
          1
        </div>
        <span class="ml-2 text-sm font-medium" :class="currentStep >= 1 ? 'text-primary-600' : 'text-gray-500'">
          Shipping
        </span>
      </div>
      <div class="w-12 h-0.5 mx-4" :class="currentStep >= 2 ? 'bg-primary-600' : 'bg-gray-200'" />
      <div class="flex items-center">
        <div
          class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
          :class="currentStep >= 2 ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-600'"
        >
          2
        </div>
        <span class="ml-2 text-sm font-medium" :class="currentStep >= 2 ? 'text-primary-600' : 'text-gray-500'">
          Payment
        </span>
      </div>
    </div>

    <div v-if="cartStore.items.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500 mb-4">Your cart is empty</p>
      <NuxtLink to="/products" class="btn-primary">
        Continue Shopping
      </NuxtLink>
    </div>

    <!-- Step 1: Shipping -->
    <form v-else-if="currentStep === 1" @submit.prevent="handleShippingSubmit" class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <!-- Shipping Info -->
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-bold mb-4">Shipping Information</h2>

        <div class="space-y-4">
          <div>
            <label class="label">Address</label>
            <input v-model="form.shipping_address" type="text" required class="input" placeholder="123 Main St">
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">City</label>
              <input v-model="form.city" type="text" required class="input" placeholder="City">
            </div>
            <div>
              <label class="label">State</label>
              <input v-model="form.state" type="text" required class="input" placeholder="State">
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">Postal Code</label>
              <input v-model="form.postal_code" type="text" required class="input" placeholder="12345">
            </div>
            <div>
              <label class="label">Country</label>
              <input v-model="form.country" type="text" required class="input" placeholder="Country">
            </div>
          </div>

          <div>
            <label class="label">Phone</label>
            <input v-model="form.phone" type="tel" required class="input" placeholder="+1 234 567 8900">
          </div>
        </div>
      </div>

      <!-- Order Summary -->
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-bold mb-4">Order Summary</h2>

        <div class="space-y-3 mb-4">
          <div v-for="item in cartStore.items" :key="item.id" class="flex justify-between">
            <span class="text-gray-600">{{ item.name }} x {{ item.quantity }}</span>
            <span>${{ (parseFloat(item.price) * item.quantity).toFixed(2) }}</span>
          </div>
        </div>

        <div class="border-t pt-4 space-y-2">
          <div class="flex justify-between">
            <span class="text-gray-600">Subtotal</span>
            <span>${{ cartStore.subtotal.toFixed(2) }}</span>
          </div>
          <div v-if="cartStore.discountAmount > 0" class="flex justify-between text-green-600">
            <span>Discount</span>
            <span>-${{ cartStore.discountAmount.toFixed(2) }}</span>
          </div>
          <div class="flex justify-between font-bold text-lg border-t pt-2">
            <span>Total</span>
            <span class="text-primary-600">${{ cartStore.total.toFixed(2) }}</span>
          </div>
        </div>

        <!-- Payment Gateway Selection (if multiple) -->
        <div v-if="availableGateways.length > 1" class="mt-6 pt-4 border-t">
          <PaymentsPaymentSelector
            :model-value="selectedGateway"
            :gateways="availableGateways"
            @update:model-value="setSelectedGateway"
          />
        </div>

        <button
          type="submit"
          :disabled="isLoading || isLoadingGateways"
          class="btn-primary w-full mt-6"
        >
          <span v-if="isLoading" class="flex items-center justify-center gap-2">
            <svg class="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Processing...
          </span>
          <span v-else-if="availableGateways.length > 0">Continue to Payment</span>
          <span v-else>Place Order</span>
        </button>
      </div>
    </form>

    <!-- Step 2: Payment -->
    <div v-else-if="currentStep === 2 && paymentIntent" class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <!-- Payment Form -->
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-bold">Payment</h2>
          <button
            type="button"
            @click="goBackToShipping"
            class="text-sm text-primary-600 hover:text-primary-700"
          >
            &larr; Back to Shipping
          </button>
        </div>

        <!-- Stripe Payment -->
        <PaymentsStripePayment
          v-if="selectedGatewayType === 'stripe'"
          :client-secret="paymentIntent.client_secret"
          :amount="paymentIntent.amount"
          :currency="paymentIntent.currency"
          @success="handlePaymentSuccess"
          @error="handlePaymentError"
        />

        <!-- Mock Payment (Testing) -->
        <PaymentsMockPayment
          v-else-if="selectedGatewayType === 'mock'"
          :client-secret="paymentIntent.client_secret"
          :amount="paymentIntent.amount"
          :currency="paymentIntent.currency"
          @success="handlePaymentSuccess"
          @error="handlePaymentError"
        />

        <!-- Fallback for unknown gateway types -->
        <div v-else class="bg-yellow-50 border border-yellow-200 text-yellow-800 px-4 py-3 rounded-lg">
          <p>Payment gateway "{{ selectedGatewayType }}" is not yet supported in the frontend.</p>
        </div>
      </div>

      <!-- Order Summary (compact) -->
      <div class="bg-white rounded-lg shadow p-6 h-fit">
        <h2 class="text-xl font-bold mb-4">Order Summary</h2>

        <div class="space-y-3 mb-4">
          <div v-for="item in cartStore.items" :key="item.id" class="flex justify-between text-sm">
            <span class="text-gray-600">{{ item.name }} x {{ item.quantity }}</span>
            <span>${{ (parseFloat(item.price) * item.quantity).toFixed(2) }}</span>
          </div>
        </div>

        <div class="border-t pt-4">
          <div class="flex justify-between font-bold text-lg">
            <span>Total</span>
            <span class="text-primary-600">${{ cartStore.total.toFixed(2) }}</span>
          </div>
        </div>

        <!-- Shipping Address Summary -->
        <div class="mt-4 pt-4 border-t">
          <h3 class="font-medium text-gray-700 mb-2">Shipping to:</h3>
          <p class="text-sm text-gray-600">
            {{ form.shipping_address }}<br>
            {{ form.city }}, {{ form.state }} {{ form.postal_code }}<br>
            {{ form.country }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
