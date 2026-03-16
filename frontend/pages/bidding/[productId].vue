<script setup lang="ts">
const route = useRoute()
const authStore = useAuthStore()
const biddingStore = useBiddingStore()
const uiStore = useUiStore()

const productId = computed(() => route.params.productId as string)
const bidAmount = ref('')

useHead({
  title: computed(() => biddingStore.currentBidding?.product?.name ? `Bid on ${biddingStore.currentBidding.product.name} - Bidora` : 'Bidding - Bidora'),
})

onMounted(() => {
  biddingStore.fetchBiddingDetail(productId.value)
  biddingStore.fetchBidHistory(productId.value)
  biddingStore.connectWebSocket(productId.value)
})

onUnmounted(() => {
  biddingStore.disconnectWebSocket()
})

watch(productId, (newId) => {
  biddingStore.disconnectWebSocket()
  biddingStore.fetchBiddingDetail(newId)
  biddingStore.fetchBidHistory(newId)
  biddingStore.connectWebSocket(newId)
})

async function handlePlaceBid() {
  if (!authStore.isAuthenticated) {
    navigateTo(`/auth/login?redirect=/bidding/${productId.value}`)
    return
  }

  const amount = parseFloat(bidAmount.value)
  if (isNaN(amount) || amount <= 0) {
    uiStore.showError('Please enter a valid bid amount')
    return
  }

  try {
    await biddingStore.placeBid(productId.value, amount)
    uiStore.showSuccess('Bid placed successfully!')
    bidAmount.value = ''
    biddingStore.fetchBidHistory(productId.value)
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to place bid')
  }
}

async function handleInstantBuy() {
  if (!authStore.isAuthenticated) {
    navigateTo(`/auth/login?redirect=/bidding/${productId.value}`)
    return
  }

  try {
    await biddingStore.instantBuy(productId.value)
    uiStore.showSuccess('Purchase successful!')
    navigateTo('/account/orders')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to complete purchase')
  }
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <div v-if="biddingStore.isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="!biddingStore.currentBidding" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500">Bidding not found</p>
      <NuxtLink to="/bidding" class="btn-primary mt-4 inline-block">
        Back to Bidding
      </NuxtLink>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Product Info -->
      <div class="lg:col-span-2">
        <div class="bg-white rounded-lg shadow overflow-hidden">
          <img
            :src="biddingStore.currentBidding.product.primary_image?.image_url || '/placeholder.jpg'"
            :alt="biddingStore.currentBidding.product.name"
            class="w-full h-96 object-cover"
          >
          <div class="p-6">
            <h1 class="text-2xl font-bold text-gray-900 mb-4">
              {{ biddingStore.currentBidding.product.name }}
            </h1>
            <p class="text-gray-600">
              {{ biddingStore.currentBidding.product.description }}
            </p>
          </div>
        </div>

        <!-- Bid History -->
        <div class="bg-white rounded-lg shadow mt-6 p-6">
          <h2 class="text-xl font-bold mb-4">Bid History</h2>
          <div v-if="biddingStore.bidHistory.length === 0" class="text-gray-500 text-center py-4">
            No bids yet. Be the first!
          </div>
          <div v-else class="space-y-3 max-h-64 overflow-y-auto">
            <div
              v-for="bid in biddingStore.bidHistory"
              :key="bid.id"
              class="flex justify-between items-center py-2 border-b"
            >
              <span class="text-gray-600">Anonymous Bidder</span>
              <span class="font-semibold text-primary-600">${{ bid.amount }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Bidding Panel -->
      <div class="lg:col-span-1">
        <div class="bg-white rounded-lg shadow p-6 sticky top-24">
          <div v-if="biddingStore.currentBidding.has_ended" class="text-center py-4">
            <span class="text-xl font-bold text-red-600">Auction Ended</span>
          </div>

          <template v-else>
            <!-- Time Remaining -->
            <div class="text-center py-4 bg-red-50 rounded-lg mb-6">
              <p class="text-sm text-gray-600">Time Remaining</p>
              <p class="text-2xl font-bold text-red-600">
                {{ Math.floor(biddingStore.currentBidding.time_remaining / 3600) }}h
                {{ Math.floor((biddingStore.currentBidding.time_remaining % 3600) / 60) }}m
              </p>
            </div>

            <!-- Current Price -->
            <div class="text-center mb-6">
              <p class="text-sm text-gray-600">Current Bid</p>
              <p class="text-3xl font-bold text-primary-600">
                ${{ biddingStore.currentBidding.current_price }}
              </p>
              <p class="text-sm text-gray-500 mt-1">
                {{ biddingStore.currentBidding.bid_count }} bids
              </p>
            </div>

            <!-- Place Bid -->
            <div class="mb-4">
              <label class="label">Your Bid (min ${{ biddingStore.currentBidding.minimum_next_bid }})</label>
              <input
                v-model="bidAmount"
                type="number"
                :min="biddingStore.currentBidding.minimum_next_bid"
                step="0.01"
                class="input"
                :placeholder="`Enter $${biddingStore.currentBidding.minimum_next_bid} or more`"
              >
            </div>

            <button
              @click="handlePlaceBid"
              :disabled="biddingStore.isLoading"
              class="btn-primary w-full mb-4"
            >
              Place Bid
            </button>

            <!-- Instant Buy -->
            <div v-if="biddingStore.currentBidding.instant_buy_price" class="border-t pt-4">
              <p class="text-center text-sm text-gray-600 mb-2">Or buy it now</p>
              <button
                @click="handleInstantBuy"
                :disabled="biddingStore.isLoading"
                class="btn-success w-full"
              >
                Buy Now - ${{ biddingStore.currentBidding.instant_buy_price }}
              </button>
            </div>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>
