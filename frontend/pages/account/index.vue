<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const authStore = useAuthStore()
const uiStore = useUiStore()

const isEditing = ref(false)
const form = ref({
  first_name: '',
  last_name: '',
  phone: '',
})

useHead({
  title: 'My Account - Bidora',
})

onMounted(() => {
  if (authStore.user) {
    form.value = {
      first_name: authStore.user.first_name || '',
      last_name: authStore.user.last_name || '',
      phone: (authStore.user as any).phone || '',
    }
  }
})

async function handleUpdate() {
  try {
    await authStore.updateProfile(form.value)
    uiStore.showSuccess('Profile updated successfully!')
    isEditing.value = false
  } catch (error) {
    uiStore.showError('Failed to update profile')
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">My Account</h1>

    <div class="bg-white rounded-lg shadow">
      <!-- Profile Header -->
      <div class="p-6 border-b">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-4">
            <div class="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center">
              <span class="text-2xl font-bold text-primary-600">
                {{ authStore.user?.first_name?.[0] || authStore.user?.email?.[0]?.toUpperCase() }}
              </span>
            </div>
            <div>
              <h2 class="text-xl font-semibold">
                {{ authStore.user?.first_name }} {{ authStore.user?.last_name }}
              </h2>
              <p class="text-gray-500">{{ authStore.user?.email }}</p>
            </div>
          </div>
          <button
            v-if="!isEditing"
            @click="isEditing = true"
            class="btn-secondary"
          >
            Edit Profile
          </button>
        </div>
      </div>

      <!-- Profile Form -->
      <form v-if="isEditing" @submit.prevent="handleUpdate" class="p-6 space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="label">First Name</label>
            <input v-model="form.first_name" type="text" class="input">
          </div>
          <div>
            <label class="label">Last Name</label>
            <input v-model="form.last_name" type="text" class="input">
          </div>
        </div>
        <div>
          <label class="label">Phone</label>
          <input v-model="form.phone" type="tel" class="input">
        </div>
        <div class="flex gap-2">
          <button type="submit" class="btn-primary">Save Changes</button>
          <button type="button" @click="isEditing = false" class="btn-secondary">Cancel</button>
        </div>
      </form>

      <!-- Quick Links -->
      <div v-else class="p-6">
        <h3 class="font-semibold mb-4">Quick Links</h3>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <NuxtLink to="/account/orders" class="p-4 border rounded-lg hover:border-primary-500 text-center">
            <svg class="w-8 h-8 mx-auto mb-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
            <span class="text-gray-700">My Orders</span>
          </NuxtLink>
          <NuxtLink to="/account/bids" class="p-4 border rounded-lg hover:border-primary-500 text-center">
            <svg class="w-8 h-8 mx-auto mb-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            <span class="text-gray-700">My Bids</span>
          </NuxtLink>
          <NuxtLink to="/account/addresses" class="p-4 border rounded-lg hover:border-primary-500 text-center">
            <svg class="w-8 h-8 mx-auto mb-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span class="text-gray-700">Addresses</span>
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>
