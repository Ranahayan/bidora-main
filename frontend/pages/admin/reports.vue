<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()

const report = ref<any>(null)
const isLoading = ref(true)
const dateRange = ref({ start: '', end: '' })

useHead({ title: 'Reports - Admin - Bidora' })

onMounted(fetchReport)

async function fetchReport() {
  isLoading.value = true
  try {
    const query: any = {}
    if (dateRange.value.start) query.start_date = dateRange.value.start
    if (dateRange.value.end) query.end_date = dateRange.value.end
    report.value = await $api('/admin/reports/', { query })
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold mb-6">Reports</h1>

    <!-- Date Filter -->
    <div class="bg-white rounded-lg shadow p-4 mb-6">
      <div class="flex items-end gap-4">
        <div>
          <label class="label">Start Date</label>
          <input v-model="dateRange.start" type="date" class="input">
        </div>
        <div>
          <label class="label">End Date</label>
          <input v-model="dateRange.end" type="date" class="input">
        </div>
        <button @click="fetchReport" class="btn-primary">Apply</button>
      </div>
    </div>

    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>

    <div v-else-if="report" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div class="bg-white rounded-lg shadow p-6">
        <p class="text-sm text-gray-500">Total Revenue</p>
        <p class="text-3xl font-bold text-primary-600">${{ report.total_revenue?.toLocaleString() || 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <p class="text-sm text-gray-500">Total Orders</p>
        <p class="text-3xl font-bold">{{ report.total_orders || 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <p class="text-sm text-gray-500">New Users</p>
        <p class="text-3xl font-bold">{{ report.new_users || 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <p class="text-sm text-gray-500">Successful Bids</p>
        <p class="text-3xl font-bold">{{ report.successful_bids || 0 }}</p>
      </div>
    </div>

    <!-- Top Products -->
    <div v-if="report?.top_products?.length" class="bg-white rounded-lg shadow p-6">
      <h2 class="text-xl font-bold mb-4">Top Selling Products</h2>
      <table class="min-w-full">
        <thead>
          <tr>
            <th class="text-left py-2">Product</th>
            <th class="text-left py-2">Units Sold</th>
            <th class="text-left py-2">Revenue</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="product in report.top_products" :key="product.id" class="border-t">
            <td class="py-2">{{ product.name }}</td>
            <td class="py-2">{{ product.units_sold }}</td>
            <td class="py-2">${{ product.revenue?.toLocaleString() }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
