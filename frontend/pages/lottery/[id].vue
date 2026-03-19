<script setup lang="ts">
import { storeToRefs } from 'pinia'

const route = useRoute()
const lotteryStore = useLotteryStore()
const authStore = useAuthStore()
const uiStore = useUiStore()

const { currentLottery, isLoading } = storeToRefs(lotteryStore)
const lotteryId = computed(() => route.params.id as string)

const quantity = ref(1)
const isBuying = ref(false)
const showBuyModal = ref(false)

useHead({
  title: computed(() => currentLottery.value?.title ? `${currentLottery.value.title} - Lottery - Bidora` : 'Lottery - Bidora')
})

onMounted(async () => {
  await lotteryStore.fetchLotteryDetail(lotteryId.value)
})

const totalCost = computed(() => {
  if (!currentLottery.value) return 0
  return parseFloat(currentLottery.value.ticket_price) * quantity.value
})

const myWinChance = computed(() => {
  if (!currentLottery.value) return 0
  const totalTickets = currentLottery.value.total_tickets_sold + quantity.value
  const myTickets = (currentLottery.value.my_ticket_count || 0) + quantity.value
  return ((myTickets / totalTickets) * 100).toFixed(2)
})

function openBuyModal() {
  if (!authStore.isAuthenticated) {
    uiStore.showError('Please login to buy tickets')
    navigateTo(`/auth/login?redirect=/lottery/${lotteryId.value}`)
    return
  }
  showBuyModal.value = true
}

async function handleBuyTickets() {
  isBuying.value = true
  const result = await lotteryStore.buyTickets(lotteryId.value, quantity.value)

  if (result.success) {
    uiStore.showSuccess(`Successfully purchased ${quantity.value} ticket(s)!`)
    showBuyModal.value = false
    quantity.value = 1
    // Refresh user data to update wallet balance
    await authStore.fetchUser()
  } else {
    uiStore.showError(result.error)
  }
  isBuying.value = false
}

function increaseQuantity() {
  if (!currentLottery.value) return
  const max = currentLottery.value.max_tickets_per_user - (currentLottery.value.my_ticket_count || 0)
  if (quantity.value < max) {
    quantity.value++
  }
}

function decreaseQuantity() {
  if (quantity.value > 1) {
    quantity.value--
  }
}
</script>

<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="max-w-6xl mx-auto px-4">
      <!-- Back Link -->
      <NuxtLink to="/lottery" class="inline-flex items-center text-primary-600 hover:text-primary-700 mb-6">
        <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
        </svg>
        Back to Lotteries
      </NuxtLink>

      <!-- Loading -->
      <div v-if="isLoading" class="py-20">
        <LoadingSpinner size="lg" />
      </div>

      <div v-else-if="currentLottery" class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <!-- Product Info -->
        <div class="lg:col-span-2 space-y-6">
          <!-- Product Image & Title -->
          <div class="bg-white rounded-xl shadow-lg overflow-hidden">
            <div class="h-64 md:h-96 bg-gray-100">
              <img
                v-if="currentLottery.product?.primary_image?.image_url"
                :src="currentLottery.product.primary_image.image_url"
                :alt="currentLottery.product.name"
                class="w-full h-full object-contain"
              >
            </div>
            <div class="p-6">
              <div class="flex items-start justify-between mb-2">
                <h1 class="text-2xl font-bold text-gray-900">{{ currentLottery.title }}</h1>
                <span
                  :class="[
                    'px-3 py-1 rounded-full text-sm font-medium',
                    currentLottery.is_active ? 'bg-green-100 text-green-800' :
                    currentLottery.status === 'completed' ? 'bg-gray-100 text-gray-800' :
                    'bg-yellow-100 text-yellow-800'
                  ]"
                >
                  {{ currentLottery.status_display }}
                </span>
              </div>
              <p class="text-gray-500">{{ currentLottery.product?.name }}</p>
              <p v-if="currentLottery.description" class="mt-4 text-gray-600">
                {{ currentLottery.description }}
              </p>

              <!-- Product Original Price -->
              <div class="mt-4 p-4 bg-gray-50 rounded-lg">
                <span class="text-sm text-gray-500">Product Value:</span>
                <span class="ml-2 text-2xl font-bold text-primary-600">
                  Rs. {{ currentLottery.product?.price }}
                </span>
              </div>
            </div>
          </div>

          <!-- Winner Announcement (if completed) -->
          <div v-if="currentLottery.status === 'completed' && currentLottery.winner_info" class="bg-gradient-to-r from-yellow-400 to-orange-500 rounded-xl shadow-lg p-6 text-white">
            <div class="text-center">
              <div class="text-4xl mb-2">🎉</div>
              <h2 class="text-2xl font-bold mb-2">Winner Announced!</h2>
              <p class="text-lg">
                Congratulations to <span class="font-bold">{{ currentLottery.winner_info.email }}</span>
              </p>
              <p class="text-sm opacity-90 mt-1">
                Winning Ticket: {{ currentLottery.winner_info.ticket_number }}
              </p>
            </div>
          </div>

          <!-- My Tickets -->
          <div v-if="currentLottery.my_tickets && currentLottery.my_tickets.length > 0" class="bg-white rounded-xl shadow-lg p-6">
            <h2 class="text-xl font-bold mb-4">My Tickets ({{ currentLottery.my_ticket_count }})</h2>
            <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
              <div
                v-for="ticket in currentLottery.my_tickets"
                :key="ticket.id"
                :class="[
                  'p-3 rounded-lg text-center font-mono text-sm',
                  ticket.is_winner ? 'bg-yellow-100 border-2 border-yellow-400' : 'bg-gray-100'
                ]"
              >
                {{ ticket.ticket_number }}
                <span v-if="ticket.is_winner" class="block text-yellow-600 text-xs mt-1">WINNER!</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Sidebar - Buy Tickets -->
        <div class="space-y-6">
          <!-- Countdown -->
          <div v-if="currentLottery.is_active" class="bg-white rounded-xl shadow-lg p-6">
            <h2 class="text-lg font-bold text-center mb-4">Draw Ends In</h2>
            <LotteryTimer :end-time="currentLottery.end_time" />
          </div>

          <!-- Stats -->
          <div class="bg-white rounded-xl shadow-lg p-6">
            <h2 class="text-lg font-bold mb-4">Lottery Stats</h2>
            <div class="space-y-3">
              <div class="flex justify-between">
                <span class="text-gray-500">Ticket Price</span>
                <span class="font-bold text-primary-600">Rs. {{ currentLottery.ticket_price }}</span>
              </div>
              <template v-if="currentLottery.show_stats">
                <div class="flex justify-between">
                  <span class="text-gray-500">Tickets Sold</span>
                  <span class="font-bold">{{ currentLottery.total_tickets_sold }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-gray-500">Participants</span>
                  <span class="font-bold">{{ currentLottery.total_participants }}</span>
                </div>
                <div v-if="currentLottery.max_tickets" class="flex justify-between">
                  <span class="text-gray-500">Available</span>
                  <span class="font-bold">{{ currentLottery.tickets_available }} / {{ currentLottery.max_tickets }}</span>
                </div>
              </template>
              <div v-if="currentLottery.my_ticket_count" class="flex justify-between border-t pt-3">
                <span class="text-gray-500">My Tickets</span>
                <span class="font-bold text-green-600">{{ currentLottery.my_ticket_count }}</span>
              </div>
            </div>
          </div>

          <!-- Buy Tickets Button -->
          <div v-if="currentLottery.is_active" class="bg-white rounded-xl shadow-lg p-6">
            <button
              @click="openBuyModal"
              class="w-full bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white py-4 rounded-xl font-bold text-lg transition-all transform hover:scale-105"
            >
              Buy Tickets
            </button>
            <p class="text-center text-sm text-gray-500 mt-3">
              More tickets = Higher chances of winning!
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Buy Tickets Modal -->
    <div v-if="showBuyModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl w-full max-w-md">
        <div class="p-6">
          <div class="flex justify-between items-center mb-6">
            <h2 class="text-xl font-bold">Buy Tickets</h2>
            <button @click="showBuyModal = false" class="text-gray-400 hover:text-gray-600">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Quantity Selector -->
          <div class="mb-6">
            <label class="block text-sm font-medium text-gray-700 mb-2">Number of Tickets</label>
            <div class="flex items-center justify-center gap-4">
              <button
                @click="decreaseQuantity"
                :disabled="quantity <= 1"
                class="w-12 h-12 rounded-full bg-gray-100 hover:bg-gray-200 disabled:opacity-50 flex items-center justify-center text-2xl font-bold"
              >
                -
              </button>
              <span class="text-4xl font-bold w-20 text-center">{{ quantity }}</span>
              <button
                @click="increaseQuantity"
                class="w-12 h-12 rounded-full bg-gray-100 hover:bg-gray-200 flex items-center justify-center text-2xl font-bold"
              >
                +
              </button>
            </div>
          </div>

          <!-- Wallet Balance -->
          <div class="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg">
            <div class="flex justify-between items-center">
              <span class="text-sm text-green-700">Wallet Balance</span>
              <span class="font-bold text-green-700">Rs. {{ authStore.walletBalance.toFixed(2) }}</span>
            </div>
          </div>

          <!-- Cost Summary -->
          <div class="bg-gray-50 rounded-lg p-4 mb-6 space-y-2">
            <div class="flex justify-between">
              <span class="text-gray-500">Price per ticket</span>
              <span>Rs. {{ currentLottery?.ticket_price }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500">Quantity</span>
              <span>× {{ quantity }}</span>
            </div>
            <div class="flex justify-between border-t pt-2 font-bold text-lg">
              <span>Total</span>
              <span class="text-primary-600">Rs. {{ totalCost.toFixed(2) }}</span>
            </div>
          </div>

          <!-- Insufficient Balance Warning -->
          <div v-if="totalCost > authStore.walletBalance" class="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
            <p class="text-sm text-red-700">
              Insufficient wallet balance. You need Rs. {{ (totalCost - authStore.walletBalance).toFixed(2) }} more.
            </p>
            <p class="text-xs text-red-600 mt-1">Please contact admin to top up your wallet.</p>
          </div>

          <!-- Win Chance -->
          <div class="text-center mb-6 p-3 bg-purple-50 rounded-lg">
            <span class="text-sm text-purple-600">Your winning chance after purchase:</span>
            <span class="block text-2xl font-bold text-purple-700">{{ myWinChance }}%</span>
          </div>

          <!-- Confirm Button -->
          <button
            @click="handleBuyTickets"
            :disabled="isBuying || totalCost > authStore.walletBalance"
            class="w-full bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white py-4 rounded-xl font-bold text-lg disabled:opacity-50"
          >
            <span v-if="isBuying">Processing...</span>
            <span v-else-if="totalCost > authStore.walletBalance">Insufficient Balance</span>
            <span v-else>Confirm Purchase</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
