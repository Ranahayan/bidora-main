<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const lotteries = ref<any[]>([])
const stats = ref<any>(null)
const isLoading = ref(true)
const statusFilter = ref('')

useHead({ title: 'Lottery Management - Admin - Bidora' })

onMounted(async () => {
  await Promise.all([fetchLotteries(), fetchStats()])
})

async function fetchLotteries() {
  isLoading.value = true
  try {
    const params = statusFilter.value ? `?status=${statusFilter.value}` : ''
    const data = await $api(`/admin/lottery/${params}`)
    lotteries.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch lotteries:', error)
  } finally {
    isLoading.value = false
  }
}

async function fetchStats() {
  try {
    stats.value = await $api('/admin/lottery/stats/')
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

async function activateLottery(id: string) {
  try {
    await $api(`/admin/lottery/${id}/activate/`, { method: 'POST' })
    uiStore.showSuccess('Lottery activated!')
    await fetchLotteries()
    await fetchStats()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to activate')
  }
}

async function conductDraw(id: string) {
  if (!confirm('Are you sure you want to conduct the draw now?')) return

  try {
    const result = await $api(`/admin/lottery/${id}/draw/`, { method: 'POST' })
    uiStore.showSuccess(`Draw completed! Winner: ${result.winner.email}`)
    await fetchLotteries()
    await fetchStats()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to conduct draw')
  }
}

async function cancelLottery(id: string) {
  const reason = prompt('Enter cancellation reason (optional):')
  if (reason === null) return

  try {
    await $api(`/admin/lottery/${id}/cancel/`, {
      method: 'POST',
      body: { reason }
    })
    uiStore.showSuccess('Lottery cancelled!')
    await fetchLotteries()
    await fetchStats()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to cancel')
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

watch(statusFilter, () => fetchLotteries())
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Lottery Management</h1>
      <NuxtLink to="/admin/lottery/new" class="btn-primary">
        Create Lottery
      </NuxtLink>
    </div>

    <!-- Stats Cards -->
    <div v-if="stats" class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-gray-800">{{ stats.total_lotteries || 0 }}</div>
        <div class="text-sm text-gray-500">Total Lotteries</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-green-600">{{ stats.active_lotteries || 0 }}</div>
        <div class="text-sm text-gray-500">Active</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-blue-600">{{ stats.total_tickets_sold || 0 }}</div>
        <div class="text-sm text-gray-500">Tickets Sold</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-primary-600">Rs. {{ stats.total_revenue || 0 }}</div>
        <div class="text-sm text-gray-500">Total Revenue</div>
      </div>
    </div>

    <!-- Filters -->
    <div class="bg-white rounded-lg shadow p-4 mb-6">
      <div class="flex gap-4">
        <select v-model="statusFilter" class="input max-w-xs">
          <option value="">All Status</option>
          <option value="draft">Draft</option>
          <option value="active">Active</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <!-- Lottery Table -->
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Lottery</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Ticket Price</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tickets</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Revenue</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">End Time</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="lottery in lotteries" :key="lottery.id">
            <td class="px-6 py-4">
              <div class="font-medium text-gray-900">{{ lottery.title }}</div>
              <div class="text-sm text-gray-500">{{ lottery.product_name }}</div>
            </td>
            <td class="px-6 py-4 font-medium">Rs. {{ lottery.ticket_price }}</td>
            <td class="px-6 py-4">
              <div>{{ lottery.total_tickets_sold }} sold</div>
              <div class="text-sm text-gray-500">{{ lottery.total_participants }} participants</div>
            </td>
            <td class="px-6 py-4 font-medium text-green-600">Rs. {{ lottery.total_revenue }}</td>
            <td class="px-6 py-4 text-sm">
              {{ new Date(lottery.end_time).toLocaleString() }}
            </td>
            <td class="px-6 py-4">
              <span :class="[getStatusClass(lottery.status), 'px-2 py-1 rounded-full text-xs font-medium']">
                {{ lottery.status_display }}
              </span>
            </td>
            <td class="px-6 py-4 text-right space-x-2">
              <NuxtLink
                :to="`/admin/lottery/${lottery.id}`"
                class="text-primary-600 hover:text-primary-700 text-sm"
              >
                View
              </NuxtLink>
              <button
                v-if="lottery.status === 'draft'"
                @click="activateLottery(lottery.id)"
                class="text-green-600 hover:text-green-700 text-sm"
              >
                Activate
              </button>
              <button
                v-if="lottery.status === 'active'"
                @click="conductDraw(lottery.id)"
                class="text-blue-600 hover:text-blue-700 text-sm"
              >
                Draw
              </button>
              <button
                v-if="lottery.status === 'draft' || lottery.status === 'active'"
                @click="cancelLottery(lottery.id)"
                class="text-red-600 hover:text-red-700 text-sm"
              >
                Cancel
              </button>
            </td>
          </tr>
          <tr v-if="lotteries.length === 0">
            <td colspan="7" class="px-6 py-10 text-center text-gray-500">
              No lotteries found
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
