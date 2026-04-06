<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const biddings = ref<any[]>([])
const isLoading = ref(true)

useHead({ title: 'Bidding - Admin - Bidora' })

onMounted(async () => {
  const data = await $api('/bidding/')
  biddings.value = data.results || data
  isLoading.value = false
})

async function endBidding(id: string) {
  if (!confirm('End this bidding session?')) return
  try {
    await $api(`/bidding/${id}/end/`, { method: 'POST' })
    uiStore.showSuccess('Bidding ended!')
    const data = await $api('/bidding/')
    biddings.value = data.results || data
  } catch (error) {
    uiStore.showError('Failed to end bidding')
  }
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Bidding Sessions</h1>
      <NuxtLink to="/admin/bidding/new" class="btn-primary">Create Auction</NuxtLink>
    </div>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Product</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Current Price</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Bids</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="b in biddings" :key="b.id">
            <td class="px-6 py-4 font-medium">{{ b.product?.name }}</td>
            <td class="px-6 py-4">${{ b.current_price }}</td>
            <td class="px-6 py-4">{{ b.bid_count }}</td>
            <td class="px-6 py-4">
              <span :class="b.status === 'active' ? 'badge-success' : b.status === 'ended' ? 'badge-danger' : 'badge-warning'">{{ b.status }}</span>
            </td>
            <td class="px-6 py-4 text-right">
              <NuxtLink :to="`/admin/bidding/${b.id}`" class="text-primary-600 mr-4">Manage</NuxtLink>
              <button v-if="b.status === 'active'" @click="endBidding(b.id)" class="text-red-600">End</button>
            </td>
          </tr>
          <tr v-if="biddings.length === 0"><td colspan="5" class="px-6 py-10 text-center text-gray-500">No bidding sessions</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
