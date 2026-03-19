<script setup lang="ts">
import { storeToRefs } from 'pinia'

const lotteryStore = useLotteryStore()
const { lotteries, isLoading } = storeToRefs(lotteryStore)

const statusFilter = ref('active')

useHead({
  title: 'Lottery - Bidora',
})

onMounted(() => {
  lotteryStore.fetchLotteries()
})

watch(statusFilter, (newStatus) => {
  lotteryStore.fetchLotteries(newStatus === 'active' ? '' : newStatus)
})
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Hero Section -->
    <div class="bg-gradient-to-r from-purple-600 to-indigo-700 text-white py-12">
      <div class="max-w-6xl mx-auto px-4 text-center">
        <h1 class="text-4xl md:text-5xl font-bold mb-4">Win Big with Lottery!</h1>
        <p class="text-xl text-purple-100 mb-6">
          Buy tickets for a chance to win amazing products at a fraction of their price
        </p>
        <div class="flex justify-center gap-6 text-center">
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">Low Price</div>
            <div class="text-sm text-purple-200">Per Ticket</div>
          </div>
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">Fair Draw</div>
            <div class="text-sm text-purple-200">Random Winner</div>
          </div>
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">More Tickets</div>
            <div class="text-sm text-purple-200">Better Odds</div>
          </div>
        </div>
      </div>
    </div>

    <div class="max-w-6xl mx-auto px-4 py-8">
      <!-- Filter Tabs -->
      <div class="flex justify-center mb-8">
        <div class="bg-white rounded-lg shadow p-1 inline-flex">
          <button
            @click="statusFilter = 'active'"
            :class="[
              'px-6 py-2 rounded-md font-medium transition-colors',
              statusFilter === 'active' ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            ]"
          >
            Active
          </button>
          <button
            @click="statusFilter = 'completed'"
            :class="[
              'px-6 py-2 rounded-md font-medium transition-colors',
              statusFilter === 'completed' ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            ]"
          >
            Completed
          </button>
          <button
            @click="statusFilter = 'all'"
            :class="[
              'px-6 py-2 rounded-md font-medium transition-colors',
              statusFilter === 'all' ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            ]"
          >
            All
          </button>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="isLoading" class="py-20">
        <LoadingSpinner size="lg" />
      </div>

      <!-- Lottery Grid -->
      <div v-else-if="lotteries.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <LotteryCard
          v-for="lottery in lotteries"
          :key="lottery.id"
          :lottery="lottery"
        />
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-20">
        <svg class="w-20 h-20 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
        </svg>
        <h3 class="text-xl font-semibold text-gray-600 mb-2">No Lotteries Available</h3>
        <p class="text-gray-500">Check back later for exciting lottery opportunities!</p>
      </div>
    </div>
  </div>
</template>
