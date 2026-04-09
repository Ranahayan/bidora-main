<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()

const users = ref<any[]>([])
const isLoading = ref(true)

useHead({ title: 'Users - Admin - Bidora' })

onMounted(async () => {
  const data = await $api('/admin/users/')
  users.value = data.results || data
  isLoading.value = false
})
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold mb-6">Users</h1>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Joined</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="user in users" :key="user.id">
            <td class="px-6 py-4">
              <p class="font-medium">{{ user.first_name }} {{ user.last_name }}</p>
              <p class="text-sm text-gray-500">{{ user.email }}</p>
            </td>
            <td class="px-6 py-4"><span :class="user.role === 'admin' ? 'badge-primary' : 'badge-success'">{{ user.role }}</span></td>
            <td class="px-6 py-4 text-gray-500">{{ new Date(user.date_joined).toLocaleDateString() }}</td>
            <td class="px-6 py-4"><span :class="user.is_active ? 'badge-success' : 'badge-danger'">{{ user.is_active ? 'Active' : 'Inactive' }}</span></td>
            <td class="px-6 py-4 text-right">
              <NuxtLink :to="`/admin/users/${user.id}`" class="text-primary-600">View</NuxtLink>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
