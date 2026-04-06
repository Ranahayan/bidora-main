<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()

const biddingId = computed(() => route.params.id as string)
const bidding = ref<any>(null)
const bids = ref<any[]>([])
const isLoading = ref(true)

useHead({ title: 'Manage Auction - Admin - Bidora' })

onMounted(async () => {
  const [b, h] = await Promise.all([
    $api(`/bidding/${biddingId.value}/`),
    $api(`/bidding/${biddingId.value}/history/`),
  ])
  bidding.value = b
  bids.value = h.results || h
  isLoading.value = false
})
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/bidding" class="text-primary-600">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">Manage Auction</h1>
    </div>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div class="lg:col-span-2 bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-bold mb-4">Bid History</h2>
        <div v-if="bids.length === 0" class="text-gray-500 text-center py-6">No bids yet</div>
        <table v-else class="min-w-full">
          <thead><tr><th class="text-left py-2">User</th><th class="text-left py-2">Amount</th><th class="text-left py-2">Time</th></tr></thead>
          <tbody>
            <tr v-for="bid in bids" :key="bid.id" class="border-t">
              <td class="py-2">{{ bid.user?.email }}</td>
              <td class="py-2">${{ bid.amount }}</td>
              <td class="py-2 text-gray-500">{{ new Date(bid.created_at).toLocaleString() }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-bold mb-4">Auction Info</h2>
        <p class="font-medium">{{ bidding.product?.name }}</p>
        <div class="mt-4 space-y-2 text-sm">
          <div class="flex justify-between"><span class="text-gray-500">Status</span><span :class="bidding.status === 'active' ? 'text-green-600' : 'text-red-600'">{{ bidding.status }}</span></div>
          <div class="flex justify-between"><span class="text-gray-500">Current Price</span><span class="font-bold">${{ bidding.current_price }}</span></div>
          <div class="flex justify-between"><span class="text-gray-500">Total Bids</span><span>{{ bidding.bid_count }}</span></div>
          <div class="flex justify-between"><span class="text-gray-500">Ends</span><span>{{ new Date(bidding.end_time).toLocaleString() }}</span></div>
        </div>
      </div>
    </div>
  </div>
</template>
