<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const applications = ref<any[]>([])
const stats = ref<any>(null)
const isLoading = ref(true)
const statusFilter = ref('')
const tierFilter = ref('')
const searchQuery = ref('')

useHead({ title: 'Affiliates - Admin - Bidora' })

onMounted(async () => {
  await Promise.all([fetchApplications(), fetchStats()])
})

async function fetchApplications() {
  isLoading.value = true
  try {
    const params = new URLSearchParams()
    if (statusFilter.value) params.append('status', statusFilter.value)
    if (tierFilter.value) params.append('tier', tierFilter.value)
    if (searchQuery.value) params.append('search', searchQuery.value)

    const data = await $api(`/affiliates/admin/?${params}`)
    applications.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch applications:', error)
  } finally {
    isLoading.value = false
  }
}

async function fetchStats() {
  try {
    stats.value = await $api('/affiliates/admin/stats/')
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

async function quickAction(id: string, action: 'approve' | 'reject') {
  try {
    await $api(`/affiliates/admin/${id}/review/`, {
      method: 'PATCH',
      body: { action }
    })
    uiStore.showSuccess(`Application ${action}d successfully!`)
    await Promise.all([fetchApplications(), fetchStats()])
  } catch (error: any) {
    uiStore.showError(error.data?.detail || `Failed to ${action} application`)
  }
}

function getStatusClass(status: string) {
  return {
    pending: 'bg-yellow-100 text-yellow-800',
    approved: 'bg-green-100 text-green-800',
    rejected: 'bg-red-100 text-red-800',
  }[status] || 'bg-gray-100 text-gray-800'
}

function getTierClass(tier: string) {
  return {
    micro: 'bg-blue-100 text-blue-800',
    mid: 'bg-green-100 text-green-800',
    macro: 'bg-purple-100 text-purple-800',
    mega: 'bg-yellow-100 text-yellow-800',
  }[tier] || 'bg-gray-100 text-gray-800'
}

function formatFollowers(count: number): string {
  if (count >= 1000000) return `${(count / 1000000).toFixed(1)}M`
  if (count >= 1000) return `${(count / 1000).toFixed(1)}K`
  return count.toString()
}

watch([statusFilter, tierFilter, searchQuery], () => {
  fetchApplications()
})
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Affiliate Applications</h1>
    </div>

    <!-- Stats Cards -->
    <div v-if="stats" class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-gray-800">{{ stats.total }}</div>
        <div class="text-sm text-gray-500">Total Applications</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-yellow-600">{{ stats.pending }}</div>
        <div class="text-sm text-gray-500">Pending Review</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-green-600">{{ stats.approved }}</div>
        <div class="text-sm text-gray-500">Approved</div>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <div class="text-3xl font-bold text-red-600">{{ stats.rejected }}</div>
        <div class="text-sm text-gray-500">Rejected</div>
      </div>
    </div>

    <!-- Filters -->
    <div class="bg-white rounded-lg shadow p-4 mb-6">
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search by name, email..."
            class="input"
          >
        </div>
        <div>
          <select v-model="statusFilter" class="input">
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
        <div>
          <select v-model="tierFilter" class="input">
            <option value="">All Tiers</option>
            <option value="micro">Micro (1K-10K)</option>
            <option value="mid">Mid-Tier (10K-100K)</option>
            <option value="macro">Macro (100K-500K)</option>
            <option value="mega">Mega (500K+)</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <!-- Applications Table -->
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Applicant</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Niche</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Followers</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tier</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Applied</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="app in applications" :key="app.id">
            <td class="px-6 py-4">
              <div class="font-medium text-gray-900">{{ app.full_name }}</div>
              <div class="text-sm text-gray-500">{{ app.email }}</div>
            </td>
            <td class="px-6 py-4 text-sm text-gray-500">{{ app.niche_display }}</td>
            <td class="px-6 py-4">
              <div class="font-medium">{{ formatFollowers(app.total_followers) }}</div>
              <div class="text-xs text-gray-500">{{ app.primary_platform }}</div>
            </td>
            <td class="px-6 py-4">
              <span v-if="app.follower_tier" :class="[getTierClass(app.follower_tier), 'px-2 py-1 rounded-full text-xs font-medium']">
                {{ app.tier_display }}
              </span>
              <span v-else class="text-gray-400">-</span>
            </td>
            <td class="px-6 py-4">
              <span :class="[getStatusClass(app.status), 'px-2 py-1 rounded-full text-xs font-medium']">
                {{ app.status_display }}
              </span>
            </td>
            <td class="px-6 py-4 text-sm text-gray-500">
              {{ new Date(app.created_at).toLocaleDateString() }}
            </td>
            <td class="px-6 py-4 text-right space-x-2">
              <NuxtLink
                :to="`/admin/affiliates/${app.id}`"
                class="text-primary-600 hover:text-primary-700 text-sm"
              >
                View
              </NuxtLink>
              <template v-if="app.status === 'pending'">
                <button
                  @click="quickAction(app.id, 'approve')"
                  class="text-green-600 hover:text-green-700 text-sm"
                >
                  Approve
                </button>
                <button
                  @click="quickAction(app.id, 'reject')"
                  class="text-red-600 hover:text-red-700 text-sm"
                >
                  Reject
                </button>
              </template>
            </td>
          </tr>
          <tr v-if="applications.length === 0">
            <td colspan="7" class="px-6 py-10 text-center text-gray-500">
              No applications found
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
