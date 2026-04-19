<script setup>
import { ref, onMounted } from 'vue'

const stats = ref([
  { name: 'Total Products', value: '150', change: '+12%', changeType: 'increase' },
  { name: 'Active Biddings', value: '24', change: '+4', changeType: 'increase' },
  { name: 'Total Orders', value: '1,234', change: '+18%', changeType: 'increase' },
  { name: 'Revenue', value: '$45,678', change: '+23%', changeType: 'increase' },
])

const recentOrders = ref([])
const isLoading = ref(true)

onMounted(async () => {
  // TODO: Fetch actual dashboard data
  isLoading.value = false
})
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div
        v-for="stat in stats"
        :key="stat.name"
        class="bg-white rounded-lg shadow p-6"
      >
        <p class="text-sm font-medium text-gray-500">{{ stat.name }}</p>
        <div class="mt-2 flex items-baseline">
          <p class="text-2xl font-semibold text-gray-900">{{ stat.value }}</p>
          <span
            :class="[
              'ml-2 text-sm font-medium',
              stat.changeType === 'increase' ? 'text-green-600' : 'text-red-600'
            ]"
          >
            {{ stat.change }}
          </span>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div class="grid grid-cols-2 gap-4">
          <RouterLink
            to="/admin/products/new"
            class="flex items-center p-4 bg-gray-50 rounded-lg hover:bg-gray-100"
          >
            <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
            </svg>
            <span class="ml-3 font-medium text-gray-900">Add Product</span>
          </RouterLink>
          <RouterLink
            to="/admin/bidding/new"
            class="flex items-center p-4 bg-gray-50 rounded-lg hover:bg-gray-100"
          >
            <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            <span class="ml-3 font-medium text-gray-900">Create Bidding</span>
          </RouterLink>
          <RouterLink
            to="/admin/referrals/codes"
            class="flex items-center p-4 bg-gray-50 rounded-lg hover:bg-gray-100"
          >
            <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
            </svg>
            <span class="ml-3 font-medium text-gray-900">Referral Codes</span>
          </RouterLink>
          <RouterLink
            to="/admin/orders"
            class="flex items-center p-4 bg-gray-50 rounded-lg hover:bg-gray-100"
          >
            <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
            <span class="ml-3 font-medium text-gray-900">View Orders</span>
          </RouterLink>
        </div>
      </div>

      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h2>
        <div class="space-y-4">
          <p class="text-gray-500 text-sm">Recent activity will be displayed here.</p>
        </div>
      </div>
    </div>
  </div>
</template>
