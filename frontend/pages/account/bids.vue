<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const biddingStore = useBiddingStore()

useHead({
  title: 'My Bids - Bidora',
})

onMounted(() => {
  biddingStore.fetchMyBids()
})
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">My Bids</h1>

    <div v-if="biddingStore.isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="biddingStore.myBids.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500 mb-4">You haven't placed any bids yet</p>
      <NuxtLink to="/bidding" class="btn-primary">
        Browse Auctions
      </NuxtLink>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="bid in biddingStore.myBids"
        :key="bid.id"
        class="bg-white rounded-lg shadow p-6"
      >
        <div class="flex items-center gap-4">
          <img
            :src="(bid as any).bidding?.product?.primary_image?.image_url || '/placeholder.jpg'"
            :alt="(bid as any).bidding?.product?.name"
            class="w-20 h-20 object-cover rounded"
          >
          <div class="flex-1">
            <h3 class="font-semibold">{{ (bid as any).bidding?.product?.name }}</h3>
            <p class="text-sm text-gray-500">
              Bid placed on {{ new Date(bid.created_at).toLocaleDateString() }}
            </p>
            <div class="flex items-center gap-2 mt-2">
              <span class="text-lg font-bold text-primary-600">${{ bid.amount }}</span>
              <span
                v-if="bid.is_winning"
                class="badge-success"
              >
                Winning
              </span>
              <span
                v-else
                class="badge-warning"
              >
                Outbid
              </span>
            </div>
          </div>
          <NuxtLink
            :to="`/bidding/${(bid as any).bidding?.product?.id}`"
            class="btn-secondary"
          >
            View Auction
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>
