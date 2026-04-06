<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()

const orders = ref<any[]>([])
const isLoading = ref(true)

useHead({ title: 'Orders - Admin - Bidora' })

onMounted(async () => {
  try {
    const data = await $api('/admin/orders/')
    orders.value = data.results || data
  } finally {
    isLoading.value = false
  }
})

function getStatusClass(status: string) {
  return {
    pending: 'badge-warning',
    pending_payment: 'badge-warning',
    paid: 'badge-success',
    processing: 'badge-primary',
    shipped: 'badge-primary',
    delivered: 'badge-success',
    cancelled: 'badge-danger',
    refunded: 'badge-warning'
  }[status] || 'badge-primary'
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold mb-6">Orders</h1>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Order</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Payment</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Delivery</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="order in orders" :key="order.id">
            <td class="px-6 py-4 font-medium">#{{ order.order_number }}</td>
            <td class="px-6 py-4 text-gray-500">{{ order.user_email }}</td>
            <td class="px-6 py-4">${{ order.total }}</td>
            <td class="px-6 py-4"><span :class="getStatusClass(order.payment_status)">{{ order.payment_status_display || order.payment_status }}</span></td>
            <td class="px-6 py-4"><span :class="getStatusClass(order.delivery_status)">{{ order.delivery_status_display || order.delivery_status }}</span></td>
            <td class="px-6 py-4 text-gray-500">{{ new Date(order.created_at).toLocaleDateString() }}</td>
            <td class="px-6 py-4 text-right">
              <NuxtLink :to="`/admin/orders/${order.id}`" class="text-primary-600 hover:text-primary-700">Manage</NuxtLink>
            </td>
          </tr>
          <tr v-if="orders.length === 0"><td colspan="7" class="px-6 py-10 text-center text-gray-500">No orders found</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
