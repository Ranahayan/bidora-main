<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const userId = computed(() => route.params.id as string)
const user = ref<any>(null)
const isLoading = ref(true)

useHead({ title: 'User Details - Admin - Bidora' })

onMounted(async () => {
  user.value = await $api(`/admin/users/${userId.value}/`)
  isLoading.value = false
})

async function toggleActive() {
  try {
    await $api(`/admin/users/${userId.value}/`, { method: 'PATCH', body: { is_active: !user.value.is_active } })
    user.value.is_active = !user.value.is_active
    uiStore.showSuccess('User updated!')
  } catch (error) {
    uiStore.showError('Failed to update user')
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/users" class="text-primary-600">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">User Details</h1>
    </div>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow p-6 max-w-2xl">
      <div class="flex items-center mb-6">
        <div class="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mr-4">
          <span class="text-2xl font-bold text-primary-600">{{ user.first_name?.[0] || user.email[0].toUpperCase() }}</span>
        </div>
        <div>
          <h2 class="text-xl font-bold">{{ user.first_name }} {{ user.last_name }}</h2>
          <p class="text-gray-500">{{ user.email }}</p>
        </div>
      </div>
      <div class="grid grid-cols-2 gap-4 mb-6">
        <div><label class="text-sm text-gray-500">Role</label><p class="font-medium">{{ user.role }}</p></div>
        <div><label class="text-sm text-gray-500">Status</label><p><span :class="user.is_active ? 'badge-success' : 'badge-danger'">{{ user.is_active ? 'Active' : 'Inactive' }}</span></p></div>
        <div><label class="text-sm text-gray-500">Joined</label><p>{{ new Date(user.date_joined).toLocaleDateString() }}</p></div>
        <div><label class="text-sm text-gray-500">Last Login</label><p>{{ user.last_login ? new Date(user.last_login).toLocaleDateString() : 'Never' }}</p></div>
      </div>
      <button @click="toggleActive" :class="user.is_active ? 'btn-danger' : 'btn-success'">
        {{ user.is_active ? 'Deactivate User' : 'Activate User' }}
      </button>
    </div>
  </div>
</template>
