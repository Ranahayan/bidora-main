<script setup lang="ts">
const cartStore = useCartStore()
const uiStore = useUiStore()

const referralCodeInput = ref('')

useHead({
  title: 'Shopping Cart - Bidora',
})

async function applyReferralCode() {
  if (!referralCodeInput.value.trim()) {
    uiStore.showError('Please enter a referral code')
    return
  }

  const result = await cartStore.applyReferralCode(referralCodeInput.value.trim())
  if (result.success) {
    uiStore.showSuccess(result.message)
    referralCodeInput.value = ''
  } else {
    uiStore.showError(result.message)
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">Shopping Cart</h1>

    <div v-if="cartStore.items.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <svg class="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
      </svg>
      <p class="text-gray-500 mb-4">Your cart is empty</p>
      <NuxtLink to="/products" class="btn-primary">
        Continue Shopping
      </NuxtLink>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Cart Items -->
      <div class="lg:col-span-2">
        <div class="bg-white rounded-lg shadow">
          <div
            v-for="item in cartStore.items"
            :key="item.id"
            class="flex items-center gap-4 p-4 border-b last:border-b-0"
          >
            <img
              :src="item.image || '/placeholder.jpg'"
              :alt="item.name"
              class="w-20 h-20 object-cover rounded"
            >
            <div class="flex-1">
              <h3 class="font-semibold text-gray-900">{{ item.name }}</h3>
              <p class="text-primary-600 font-medium">${{ item.price }}</p>
            </div>
            <div class="flex items-center gap-2">
              <button
                @click="cartStore.updateQuantity(item.id, item.quantity - 1)"
                class="w-8 h-8 border rounded hover:bg-gray-100"
              >
                -
              </button>
              <span class="w-8 text-center">{{ item.quantity }}</span>
              <button
                @click="cartStore.updateQuantity(item.id, item.quantity + 1)"
                class="w-8 h-8 border rounded hover:bg-gray-100"
              >
                +
              </button>
            </div>
            <button
              @click="cartStore.removeItem(item.id)"
              class="text-red-500 hover:text-red-700"
            >
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            </button>
          </div>
        </div>
      </div>

      <!-- Order Summary -->
      <div class="lg:col-span-1">
        <div class="bg-white rounded-lg shadow p-6 sticky top-24">
          <h2 class="text-xl font-bold mb-4">Order Summary</h2>

          <!-- Referral Code -->
          <div class="mb-4">
            <label class="label">Referral Code</label>
            <div v-if="cartStore.referralCode" class="flex items-center justify-between bg-green-50 p-3 rounded">
              <span class="text-green-700">{{ cartStore.referralCode }}</span>
              <button
                @click="cartStore.removeReferralCode()"
                class="text-red-500 text-sm"
              >
                Remove
              </button>
            </div>
            <div v-else class="flex gap-2">
              <input
                v-model="referralCodeInput"
                type="text"
                class="input flex-1"
                placeholder="Enter code"
              >
              <button @click="applyReferralCode" class="btn-secondary">
                Apply
              </button>
            </div>
          </div>

          <div class="space-y-2 border-t pt-4">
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

          <NuxtLink to="/checkout" class="btn-primary w-full mt-6 text-center block">
            Proceed to Checkout
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>
