<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const orderId = computed(() => route.params.id as string)
const order = ref<any>(null)
const isLoading = ref(true)
const newDeliveryStatus = ref('pending')
const newPaymentStatus = ref('pending_payment')

useHead({ title: 'Order Details - Admin - Bidora' })

onMounted(async () => {
  order.value = await $api(`/admin/orders/${orderId.value}/`)
  newDeliveryStatus.value = order.value.delivery_status || 'pending'
  newPaymentStatus.value = order.value.payment_status || 'pending_payment'
  isLoading.value = false
})

async function updateDeliveryStatus() {
  try {
    await $api(`/admin/orders/${orderId.value}/status/`, {
      method: 'PATCH',
      body: { delivery_status: newDeliveryStatus.value }
    })
    order.value.delivery_status = newDeliveryStatus.value
    uiStore.showSuccess('Delivery status updated!')
  } catch (error) {
    uiStore.showError('Failed to update delivery status')
  }
}

async function updatePaymentStatus() {
  try {
    await $api(`/admin/orders/${orderId.value}/status/`, {
      method: 'PATCH',
      body: { payment_status: newPaymentStatus.value }
    })
    order.value.payment_status = newPaymentStatus.value
    uiStore.showSuccess('Payment status updated!')
  } catch (error) {
    uiStore.showError('Failed to update payment status')
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/orders" class="text-primary-600">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">Order #{{ order?.order_number }}</h1>
    </div>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div class="lg:col-span-2 bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-bold mb-4">Order Items</h2>
        <div v-for="item in order.items" :key="item.id" class="flex items-center gap-4 py-3 border-b">
          <img :src="item.product_image || '/placeholder.jpg'" class="w-16 h-16 rounded object-cover">
          <div class="flex-1"><p class="font-medium">{{ item.product_name }}</p><p class="text-sm text-gray-500">Qty: {{ item.quantity }}</p></div>
          <span class="font-medium">${{ item.line_total }}</span>
        </div>
        <div class="mt-4 text-right text-xl font-bold">Total: ${{ order.total }}</div>
      </div>
      <div class="space-y-6">
        <!-- Delivery Status -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">Delivery Status</h2>
          <select v-model="newDeliveryStatus" class="input mb-4">
            <option value="pending">Pending</option>
            <option value="processing">Processing</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>
          <button @click="updateDeliveryStatus" class="btn-primary w-full">Update Delivery Status</button>
        </div>

        <!-- Payment Status -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">Payment Status</h2>
          <select v-model="newPaymentStatus" class="input mb-4">
            <option value="pending_payment">Pending Payment</option>
            <option value="paid">Paid</option>
            <option value="refunded">Refunded</option>
          </select>
          <button @click="updatePaymentStatus" class="btn-primary w-full">Update Payment Status</button>
        </div>

        <!-- Customer Info -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-xl font-bold mb-4">Customer</h2>
          <p>{{ order.user_email }}</p>
          <p class="text-gray-500 mt-2 whitespace-pre-line">{{ order.shipping_address }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
