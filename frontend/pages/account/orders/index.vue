<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const { $api } = useNuxtApp()

const orders = ref<any[]>([])
const isLoading = ref(true)

useHead({
  title: 'My Orders - Bidora',
})

onMounted(async () => {
  try {
    const data = await $api('/orders/')
    orders.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch orders:', error)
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
    <h1 class="text-3xl font-bold mb-8">My Orders</h1>

    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="orders.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500 mb-4">You haven't placed any orders yet</p>
      <NuxtLink to="/products" class="btn-primary">
        Start Shopping
      </NuxtLink>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="order in orders"
        :key="order.id"
        class="bg-white rounded-lg shadow p-6"
      >
        <div class="flex justify-between items-start mb-4">
          <div>
            <p class="text-sm text-gray-500">Order #{{ order.order_number }}</p>
            <p class="text-sm text-gray-500">{{ new Date(order.created_at).toLocaleDateString() }}</p>
          </div>
          <span :class="getStatusClass(order.delivery_status)">
            {{ order.delivery_status_display || order.delivery_status }}
          </span>
          
        </div>

        <div class="border-t pt-4">
          <div class="flex justify-between items-center">
            <span class="text-gray-600">{{ order.item_count || 0 }} items</span>
            <span class="font-bold text-lg">${{ order.total }}</span>
          </div>
        </div>

        <NuxtLink
          :to="`/account/orders/${order.id}`"
          class="mt-4 text-primary-600 hover:text-primary-700 text-sm font-medium inline-block"
        >
          View Details &rarr;
        </NuxtLink>
      </div>
    </div>
  </div>
</template>
