<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()
const router = useRouter()

const lottery = ref<any>(null)
const participants = ref<any[]>([])
const isLoading = ref(true)
const isUpdating = ref(false)

const lotteryId = computed(() => route.params.id as string)

useHead({
  title: computed(() => lottery.value?.title ? `${lottery.value.title} - Admin - Bidora` : 'Lottery Details - Admin - Bidora')
})

onMounted(async () => {
  await fetchLotteryDetails()
})

async function fetchLotteryDetails() {
  isLoading.value = true
  try {
    const [lotteryData, participantsData] = await Promise.all([
      $api(`/admin/lottery/${lotteryId.value}/`),
      $api(`/admin/lottery/${lotteryId.value}/participants/`).catch(() => ({ results: [] }))
    ])
    lottery.value = lotteryData
    participants.value = participantsData.results || participantsData || []
  } catch (error) {
    console.error('Failed to fetch lottery:', error)
    uiStore.showError('Failed to load lottery details')
  } finally {
    isLoading.value = false
  }
}

async function activateLottery() {
  isUpdating.value = true
  try {
    await $api(`/admin/lottery/${lotteryId.value}/activate/`, { method: 'POST' })
    uiStore.showSuccess('Lottery activated!')
    await fetchLotteryDetails()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to activate lottery')
  } finally {
    isUpdating.value = false
  }
}

async function conductDraw() {
  if (!confirm('Are you sure you want to conduct the draw now? This action cannot be undone.')) return

  isUpdating.value = true
  try {
    const result = await $api(`/admin/lottery/${lotteryId.value}/draw/`, { method: 'POST' })
    uiStore.showSuccess(`Draw completed! Winner: ${result.winner?.email || 'Selected'}`)
    await fetchLotteryDetails()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to conduct draw')
  } finally {
    isUpdating.value = false
  }
}

async function cancelLottery() {
  const reason = prompt('Enter cancellation reason (optional):')
  if (reason === null) return

  isUpdating.value = true
  try {
    await $api(`/admin/lottery/${lotteryId.value}/cancel/`, {
      method: 'POST',
      body: { reason }
    })
    uiStore.showSuccess('Lottery cancelled!')
    await fetchLotteryDetails()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to cancel lottery')
  } finally {
    isUpdating.value = false
  }
}

async function toggleShowStats() {
  isUpdating.value = true
  try {
    await $api(`/admin/lottery/${lotteryId.value}/`, {
      method: 'PATCH',
      body: { show_stats: !lottery.value.show_stats }
    })
    lottery.value.show_stats = !lottery.value.show_stats
    uiStore.showSuccess('Stats visibility updated!')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to update lottery')
  } finally {
    isUpdating.value = false
  }
}

function getStatusClass(status: string) {
  return {
    draft: 'bg-gray-100 text-gray-800',
    active: 'bg-green-100 text-green-800',
    completed: 'bg-blue-100 text-blue-800',
    cancelled: 'bg-red-100 text-red-800',
  }[status] || 'bg-gray-100 text-gray-800'
}

function formatDateTime(dateStr: string) {
  return new Date(dateStr).toLocaleString()
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/lottery" class="text-primary-600 hover:text-primary-700">
        ← Back to Lotteries
      </NuxtLink>
    </div>

    <!-- Loading -->
    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="lottery" class="space-y-6">
      <!-- Header Card -->
      <div class="bg-white rounded-lg shadow p-6">
        <div class="flex justify-between items-start mb-4">
          <div>
            <h1 class="text-2xl font-bold text-gray-900">{{ lottery.title }}</h1>
            <p class="text-gray-500">{{ lottery.product_name }}</p>
          </div>
          <span :class="[getStatusClass(lottery.status), 'px-3 py-1 rounded-full text-sm font-medium']">
            {{ lottery.status_display }}
          </span>
        </div>

        <p v-if="lottery.description" class="text-gray-600 mb-4">{{ lottery.description }}</p>

        <!-- Action Buttons -->
        <div class="flex gap-3">
          <button
            v-if="lottery.status === 'draft'"
            @click="activateLottery"
            :disabled="isUpdating"
            class="btn-primary"
          >
            {{ isUpdating ? 'Activating...' : 'Activate Lottery' }}
          </button>
          <button
            v-if="lottery.status === 'active'"
            @click="conductDraw"
            :disabled="isUpdating"
            class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium"
          >
            {{ isUpdating ? 'Drawing...' : 'Conduct Draw Now' }}
          </button>
          <button
            v-if="lottery.status === 'draft' || lottery.status === 'active'"
            @click="cancelLottery"
            :disabled="isUpdating"
            class="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg font-medium"
          >
            {{ isUpdating ? 'Cancelling...' : 'Cancel Lottery' }}
          </button>
        </div>
      </div>

      <!-- Winner Announcement -->
      <div v-if="lottery.status === 'completed' && lottery.winner_info" class="bg-gradient-to-r from-yellow-400 to-orange-500 rounded-lg shadow p-6 text-white">
        <div class="flex items-center gap-3 mb-2">
          <span class="text-3xl">🏆</span>
          <h2 class="text-xl font-bold">Winner</h2>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <span class="text-sm opacity-90">Email</span>
            <p class="font-bold">{{ lottery.winner_info.email }}</p>
          </div>
          <div>
            <span class="text-sm opacity-90">Winning Ticket</span>
            <p class="font-bold font-mono">{{ lottery.winner_info.ticket_number }}</p>
          </div>
        </div>
      </div>

      <!-- Cancellation Info -->
      <div v-if="lottery.status === 'cancelled' && lottery.cancellation_reason" class="bg-red-50 border border-red-200 rounded-lg p-4">
        <h3 class="font-medium text-red-800 mb-1">Cancellation Reason</h3>
        <p class="text-red-600">{{ lottery.cancellation_reason }}</p>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div class="bg-white rounded-lg shadow p-4">
          <div class="text-3xl font-bold text-primary-600">Rs. {{ lottery.ticket_price }}</div>
          <div class="text-sm text-gray-500">Ticket Price</div>
        </div>
        <div class="bg-white rounded-lg shadow p-4">
          <div class="text-3xl font-bold text-gray-800">{{ lottery.total_tickets_sold }}</div>
          <div class="text-sm text-gray-500">Tickets Sold</div>
        </div>
        <div class="bg-white rounded-lg shadow p-4">
          <div class="text-3xl font-bold text-blue-600">{{ lottery.total_participants }}</div>
          <div class="text-sm text-gray-500">Participants</div>
        </div>
        <div class="bg-white rounded-lg shadow p-4">
          <div class="text-3xl font-bold text-green-600">Rs. {{ lottery.total_revenue }}</div>
          <div class="text-sm text-gray-500">Total Revenue</div>
        </div>
      </div>

      <!-- Lottery Details -->
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-lg font-bold mb-4">Lottery Details</h2>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <span class="text-sm text-gray-500">Max Tickets</span>
            <p class="font-medium">{{ lottery.max_tickets || 'Unlimited' }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">Max Per User</span>
            <p class="font-medium">{{ lottery.max_tickets_per_user }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">Min Tickets to Draw</span>
            <p class="font-medium">{{ lottery.min_tickets_to_draw }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">Tickets Available</span>
            <p class="font-medium">{{ lottery.tickets_available ?? 'Unlimited' }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">Show Stats to Users</span>
            <div class="flex items-center gap-2 mt-1">
              <button
                @click="toggleShowStats"
                :disabled="isUpdating"
                :class="[
                  lottery.show_stats ? 'bg-green-600' : 'bg-gray-300',
                  'relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none'
                ]"
              >
                <span
                  :class="[
                    lottery.show_stats ? 'translate-x-5' : 'translate-x-0',
                    'pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out'
                  ]"
                />
              </button>
              <span class="text-sm text-gray-600">{{ lottery.show_stats ? 'Visible' : 'Hidden' }}</span>
            </div>
          </div>
          <div>
            <span class="text-sm text-gray-500">Start Time</span>
            <p class="font-medium">{{ formatDateTime(lottery.start_time) }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">End Time</span>
            <p class="font-medium">{{ formatDateTime(lottery.end_time) }}</p>
          </div>
          <div>
            <span class="text-sm text-gray-500">Created At</span>
            <p class="font-medium">{{ formatDateTime(lottery.created_at) }}</p>
          </div>
          <div v-if="lottery.draw_conducted_at">
            <span class="text-sm text-gray-500">Draw Conducted At</span>
            <p class="font-medium">{{ formatDateTime(lottery.draw_conducted_at) }}</p>
          </div>
        </div>
      </div>

      <!-- Product Info -->
      <div v-if="lottery.product" class="bg-white rounded-lg shadow p-6">
        <h2 class="text-lg font-bold mb-4">Product</h2>
        <div class="flex gap-4">
          <div v-if="lottery.product.primary_image?.image_url" class="w-24 h-24 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
            <img :src="lottery.product.primary_image.image_url" :alt="lottery.product.name" class="w-full h-full object-cover">
          </div>
          <div>
            <h3 class="font-bold text-gray-900">{{ lottery.product.name }}</h3>
            <p class="text-2xl font-bold text-primary-600">Rs. {{ lottery.product.price }}</p>
            <NuxtLink :to="`/admin/products/${lottery.product.id}`" class="text-sm text-primary-600 hover:text-primary-700">
              View Product →
            </NuxtLink>
          </div>
        </div>
      </div>

      <!-- Participants Table -->
      <div class="bg-white rounded-lg shadow overflow-hidden">
        <div class="p-6 border-b">
          <h2 class="text-lg font-bold">Participants ({{ participants.length }})</h2>
        </div>
        <table v-if="participants.length > 0" class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tickets</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Amount Spent</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Win Probability</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="participant in participants" :key="participant.user_id" :class="participant.is_winner ? 'bg-yellow-50' : ''">
              <td class="px-6 py-4">
                <div class="font-medium text-gray-900">{{ participant.user_email }}</div>
                <div class="text-sm text-gray-500">{{ participant.user_name }}</div>
              </td>
              <td class="px-6 py-4 font-medium">{{ participant.ticket_count }}</td>
              <td class="px-6 py-4">Rs. {{ participant.total_spent }}</td>
              <td class="px-6 py-4">
                <span class="text-primary-600 font-medium">
                  {{ ((participant.ticket_count / lottery.total_tickets_sold) * 100).toFixed(2) }}%
                </span>
              </td>
              <td class="px-6 py-4">
                <span v-if="participant.is_winner" class="px-2 py-1 bg-yellow-100 text-yellow-800 rounded-full text-xs font-medium">
                  Winner
                </span>
                <span v-else class="text-gray-500 text-sm">-</span>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-else class="p-10 text-center text-gray-500">
          No participants yet
        </div>
      </div>
    </div>

    <!-- Not Found -->
    <div v-else class="text-center py-20">
      <h2 class="text-2xl font-bold text-gray-600 mb-2">Lottery Not Found</h2>
      <NuxtLink to="/admin/lottery" class="text-primary-600 hover:text-primary-700">
        Back to Lotteries
      </NuxtLink>
    </div>
  </div>
</template>
