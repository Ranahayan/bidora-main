<script setup lang="ts">
definePageMeta({ middleware: 'auth' })

const { $api } = useNuxtApp()

const tickets = ref<any[]>([])
const isLoading = ref(true)

useHead({
  title: 'My Lottery Tickets - Bidora',
})

onMounted(async () => {
  try {
    const data = await $api('/lottery/my-tickets/')
    tickets.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch tickets:', error)
  } finally {
    isLoading.value = false
  }
})

const groupedTickets = computed(() => {
  const groups: Record<string, any[]> = {}
  tickets.value.forEach(ticket => {
    const lotteryId = ticket.lottery
    if (!groups[lotteryId]) {
      groups[lotteryId] = []
    }
    groups[lotteryId].push(ticket)
  })
  return groups
})

const winningTickets = computed(() => {
  return tickets.value.filter(t => t.is_winner)
})
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">My Lottery Tickets</h1>

    <!-- Loading -->
    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else>
      <!-- Winning Tickets -->
      <div v-if="winningTickets.length > 0" class="mb-8">
        <div class="bg-gradient-to-r from-yellow-400 to-orange-500 rounded-xl p-6 text-white">
          <div class="flex items-center gap-3 mb-4">
            <span class="text-3xl">🏆</span>
            <h2 class="text-xl font-bold">Winning Tickets!</h2>
          </div>
          <div class="grid grid-cols-2 md:grid-cols-3 gap-3">
            <div
              v-for="ticket in winningTickets"
              :key="ticket.id"
              class="bg-white/20 backdrop-blur rounded-lg p-3 text-center"
            >
              <div class="font-mono font-bold">{{ ticket.ticket_number }}</div>
              <div class="text-sm opacity-90">{{ ticket.lottery_title }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- All Tickets -->
      <div v-if="tickets.length > 0" class="space-y-6">
        <div
          v-for="(lotteryTickets, lotteryId) in groupedTickets"
          :key="lotteryId"
          class="bg-white rounded-xl shadow p-6"
        >
          <div class="flex justify-between items-center mb-4">
            <div>
              <h3 class="font-bold text-lg">{{ lotteryTickets[0].lottery_title }}</h3>
              <p class="text-sm text-gray-500">{{ lotteryTickets.length }} ticket(s)</p>
            </div>
            <NuxtLink
              :to="`/lottery/${lotteryId}`"
              class="text-primary-600 hover:text-primary-700 text-sm"
            >
              View Lottery →
            </NuxtLink>
          </div>

          <div class="grid grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
            <div
              v-for="ticket in lotteryTickets"
              :key="ticket.id"
              :class="[
                'p-2 rounded text-center font-mono text-xs',
                ticket.is_winner ? 'bg-yellow-100 border-2 border-yellow-400' : 'bg-gray-100'
              ]"
            >
              {{ ticket.ticket_number.replace('TKT-', '') }}
              <span v-if="ticket.is_winner" class="block text-yellow-600 text-xs">🏆</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="text-center py-20">
        <svg class="w-20 h-20 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
        </svg>
        <h3 class="text-xl font-semibold text-gray-600 mb-2">No Lottery Tickets Yet</h3>
        <p class="text-gray-500 mb-4">Try your luck and buy some lottery tickets!</p>
        <NuxtLink to="/lottery" class="btn-primary">
          Browse Lotteries
        </NuxtLink>
      </div>
    </div>
  </div>
</template>
