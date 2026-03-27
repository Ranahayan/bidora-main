<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const route = useRoute()
const { $api } = useNuxtApp()

const order = ref<any>(null)
const isLoading = ref(true)

const orderId = computed(() => route.params.id as string)

useHead({
  title: computed(() => order.value ? `Order #${order.value.order_number} - Bidora` : 'Order Details - Bidora'),
})

onMounted(async () => {
  try {
    order.value = await $api(`/orders/${orderId.value}/`)
  } catch (error) {
    console.error('Failed to fetch order:', error)
  } finally {
    isLoading.value = false
  }
})

function getStatusClass(status: string) {
  const classes: Record<string, string> = {
    pending_payment: 'bg-yellow-100 text-yellow-800 px-3 py-1 rounded-full text-sm',
    paid: 'bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm',
    processing: 'bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm',
    shipped: 'bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm',
    delivered: 'bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm',
    cancelled: 'bg-red-100 text-red-800 px-3 py-1 rounded-full text-sm',
    refunded: 'bg-gray-100 text-gray-800 px-3 py-1 rounded-full text-sm',
  }
  return classes[status] || 'bg-gray-100 text-gray-800 px-3 py-1 rounded-full text-sm'
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <NuxtLink to="/account/orders" class="text-primary-600 hover:text-primary-700 mb-4 inline-block">
      &larr; Back to Orders
    </NuxtLink>

    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="!order" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500">Order not found</p>
    </div>

    <div v-else>
      <div class="flex justify-between items-start mb-6">
        <div>
          <h1 class="text-3xl font-bold">Order #{{ order.order_number }}</h1>
          <p class="text-gray-500">Placed on {{ new Date(order.created_at).toLocaleDateString() }}</p>
        </div>
        <span :class="getStatusClass(order.delivery_status)">
          {{ order.delivery_status_display || order.delivery_status }}
        </span>
        
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Order Items -->
        <div class="lg:col-span-2 bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">Order Items</h2>
          <div class="space-y-4">
            <div
              v-for="item in order.items"
              :key="item.id"
              class="flex items-center gap-4 py-4 border-b last:border-b-0"
            >
              <img
                v-if="item.product_image"
                :src="item.product_image"
                :alt="item.product_name"
                class="w-16 h-16 object-cover rounded"
              >
              <div v-else class="w-16 h-16 bg-gray-200 rounded flex items-center justify-center">
                <svg class="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
              <div class="flex-1">
                <h3 class="font-medium">{{ item.product_name }}</h3>
                <p class="text-sm text-gray-500">Qty: {{ item.quantity }}</p>
              </div>
              <span class="font-medium">${{ item.unit_price }}</span>
            </div>
          </div>
        </div>

        <!-- Order Summary -->
        <div class="space-y-6">
          <!-- Delivery Status -->
          <div class="bg-white rounded-lg shadow p-6">
            <h2 class="text-xl font-bold mb-4">Delivery Status</h2>
            <div class="space-y-3">
              <div class="flex items-center gap-3">
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center"
                  :class="['pending', 'processing', 'shipped', 'delivered'].includes(order.delivery_status) ? 'bg-green-500 text-white' : 'bg-gray-200 text-gray-400'"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <span :class="['pending', 'processing', 'shipped', 'delivered'].includes(order.delivery_status) ? 'text-gray-900' : 'text-gray-400'">Order Placed</span>
              </div>
              <div class="flex items-center gap-3">
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center"
                  :class="['processing', 'shipped', 'delivered'].includes(order.delivery_status) ? 'bg-green-500 text-white' : 'bg-gray-200 text-gray-400'"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <span :class="['processing', 'shipped', 'delivered'].includes(order.delivery_status) ? 'text-gray-900' : 'text-gray-400'">Processing</span>
              </div>
              <div class="flex items-center gap-3">
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center"
                  :class="['shipped', 'delivered'].includes(order.delivery_status) ? 'bg-green-500 text-white' : 'bg-gray-200 text-gray-400'"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <span :class="['shipped', 'delivered'].includes(order.delivery_status) ? 'text-gray-900' : 'text-gray-400'">Shipped</span>
              </div>
              <div class="flex items-center gap-3">
                <div
                  class="w-8 h-8 rounded-full flex items-center justify-center"
                  :class="order.delivery_status === 'delivered' ? 'bg-green-500 text-white' : 'bg-gray-200 text-gray-400'"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <span :class="order.delivery_status === 'delivered' ? 'text-gray-900' : 'text-gray-400'">Delivered</span>
              </div>
              <div v-if="order.delivery_status === 'cancelled'" class="flex items-center gap-3 mt-2 pt-2 border-t">
                <div class="w-8 h-8 rounded-full flex items-center justify-center bg-red-500 text-white">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </div>
                <span class="text-red-600 font-medium">Order Cancelled</span>
              </div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow p-6">
            <h2 class="text-xl font-bold mb-4">Order Summary</h2>
            <div class="space-y-2">
              <div class="flex justify-between">
                <span class="text-gray-600">Subtotal</span>
                <span>${{ order.subtotal }}</span>
              </div>
              <div v-if="order.discount_amount > 0" class="flex justify-between text-green-600">
                <span>Discount</span>
                <span>-${{ order.discount_amount }}</span>
              </div>
              <div class="flex justify-between font-bold text-lg border-t pt-2">
                <span>Total</span>
                <span class="text-primary-600">${{ order.total }}</span>
              </div>
            </div>
          </div>

          <div class="bg-white rounded-lg shadow p-6">
            <h2 class="text-xl font-bold mb-4">Shipping Address</h2>
            <p class="text-gray-600">
              {{ order.shipping_address_snapshot?.address_line_1 }}<br>
              {{ order.shipping_address_snapshot?.city }}, {{ order.shipping_address_snapshot?.state }} {{ order.shipping_address_snapshot?.postal_code }}<br>
              {{ order.shipping_address_snapshot?.country }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
