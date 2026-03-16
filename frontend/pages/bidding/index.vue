<script setup lang="ts">
const biddingStore = useBiddingStore()

useHead({
  title: 'Live Bidding - Bidora',
})

onMounted(() => {
  biddingStore.fetchActiveBiddings()
})
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">Live Bidding</h1>

    <div v-if="biddingStore.isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="biddingStore.activeBiddings.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500 mb-4">No active auctions at the moment</p>
      <NuxtLink to="/products" class="btn-primary">
        Browse Products
      </NuxtLink>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div
        v-for="bidding in biddingStore.activeBiddings"
        :key="bidding.id"
        class="card hover:shadow-lg transition-shadow"
      >
        <NuxtLink :to="`/bidding/${bidding.product.id}`">
          <img
            :src="bidding.product.primary_image?.image_url || '/placeholder.jpg'"
            :alt="bidding.product.name"
            class="w-full h-48 object-cover"
          >
          <div class="p-4">
            <h3 class="font-semibold text-gray-900 truncate mb-2">
              {{ bidding.product.name }}
            </h3>

            <div class="flex justify-between items-center mb-2">
              <span class="text-sm text-gray-500">Current Bid</span>
              <span class="text-lg font-bold text-primary-600">${{ bidding.current_price }}</span>
            </div>

            <div class="flex justify-between items-center mb-3">
              <span class="text-sm text-gray-500">{{ bidding.bid_count }} bids</span>
              <span v-if="bidding.instant_buy_price" class="text-sm text-gray-500">
                Buy Now: ${{ bidding.instant_buy_price }}
              </span>
            </div>

            <div class="text-center py-2 bg-red-50 rounded text-red-600 text-sm font-medium">
              Ends in {{ Math.floor(bidding.time_remaining / 3600) }}h {{ Math.floor((bidding.time_remaining % 3600) / 60) }}m
            </div>
          </div>
        </NuxtLink>
      </div>
    </div>
  </div>
</template>
