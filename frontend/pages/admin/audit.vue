<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()

const logs = ref<any[]>([])
const isLoading = ref(true)

useHead({ title: 'Audit Logs - Admin - Bidora' })

onMounted(async () => {
  const data = await $api('/admin/audit-logs/')
  logs.value = data.results || data
  isLoading.value = false
})

function getActionClass(action: string) {
  if (action.includes('create') || action.includes('add')) return 'text-green-600'
  if (action.includes('delete') || action.includes('remove')) return 'text-red-600'
  if (action.includes('update') || action.includes('edit')) return 'text-blue-600'
  return 'text-gray-600'
}
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold mb-6">Audit Logs</h1>

    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>

    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Time</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Resource</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Details</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="log in logs" :key="log.id">
            <td class="px-6 py-4 text-sm text-gray-500">{{ new Date(log.created_at).toLocaleString() }}</td>
            <td class="px-6 py-4">{{ log.user?.email || 'System' }}</td>
            <td class="px-6 py-4"><span :class="getActionClass(log.action)" class="font-medium">{{ log.action }}</span></td>
            <td class="px-6 py-4 text-gray-500">{{ log.resource_type }} {{ log.resource_id ? `#${log.resource_id}` : '' }}</td>
            <td class="px-6 py-4 text-sm text-gray-500 max-w-xs truncate">{{ log.details || '-' }}</td>
          </tr>
          <tr v-if="logs.length === 0"><td colspan="5" class="px-6 py-10 text-center text-gray-500">No audit logs</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
