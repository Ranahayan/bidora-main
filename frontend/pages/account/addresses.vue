<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
})

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const addresses = ref<any[]>([])
const isLoading = ref(true)
const showForm = ref(false)
const editingAddress = ref<any>(null)

const form = ref({
  address_line_1: '',
  address_line_2: '',
  city: '',
  state: '',
  postal_code: '',
  country: '',
  is_default: false,
})

useHead({
  title: 'My Addresses - Bidora',
})

onMounted(async () => {
  await fetchAddresses()
})

async function fetchAddresses() {
  try {
    const data = await $api('/addresses/')
    addresses.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch addresses:', error)
  } finally {
    isLoading.value = false
  }
}

function openForm(address?: any) {
  if (address) {
    editingAddress.value = address
    form.value = { ...address }
  } else {
    editingAddress.value = null
    form.value = {
      address_line_1: '',
      address_line_2: '',
      city: '',
      state: '',
      postal_code: '',
      country: '',
      is_default: false,
    }
  }
  showForm.value = true
}

async function handleSubmit() {
  try {
    if (editingAddress.value) {
      await $api(`/addresses/${editingAddress.value.id}/`, {
        method: 'PATCH',
        body: form.value,
      })
      uiStore.showSuccess('Address updated!')
    } else {
      await $api('/addresses/', {
        method: 'POST',
        body: form.value,
      })
      uiStore.showSuccess('Address added!')
    }
    showForm.value = false
    await fetchAddresses()
  } catch (error) {
    uiStore.showError('Failed to save address')
  }
}

async function deleteAddress(id: number) {
  if (!confirm('Are you sure you want to delete this address?')) return

  try {
    await $api(`/addresses/${id}/`, { method: 'DELETE' })
    uiStore.showSuccess('Address deleted!')
    await fetchAddresses()
  } catch (error) {
    uiStore.showError('Failed to delete address')
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <div class="flex justify-between items-center mb-8">
      <h1 class="text-3xl font-bold">My Addresses</h1>
      <button @click="openForm()" class="btn-primary">
        Add Address
      </button>
    </div>

    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <!-- Address Form Modal -->
    <div v-if="showForm" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-xl p-6 w-full max-w-md m-4">
        <h2 class="text-xl font-bold mb-4">
          {{ editingAddress ? 'Edit Address' : 'Add New Address' }}
        </h2>
        <form @submit.prevent="handleSubmit" class="space-y-4">
          <div>
            <label class="label">Address Line 1</label>
            <input v-model="form.address_line_1" type="text" required class="input">
          </div>
          <div>
            <label class="label">Address Line 2</label>
            <input v-model="form.address_line_2" type="text" class="input">
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">City</label>
              <input v-model="form.city" type="text" required class="input">
            </div>
            <div>
              <label class="label">State</label>
              <input v-model="form.state" type="text" required class="input">
            </div>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">Postal Code</label>
              <input v-model="form.postal_code" type="text" required class="input">
            </div>
            <div>
              <label class="label">Country</label>
              <input v-model="form.country" type="text" required class="input">
            </div>
          </div>
          <div class="flex items-center">
            <input v-model="form.is_default" type="checkbox" id="is_default" class="mr-2">
            <label for="is_default" class="text-sm text-gray-700">Set as default address</label>
          </div>
          <div class="flex gap-2">
            <button type="submit" class="btn-primary flex-1">Save</button>
            <button type="button" @click="showForm = false" class="btn-secondary flex-1">Cancel</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="addresses.length === 0 && !isLoading" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500">You haven't added any addresses yet</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        v-for="address in addresses"
        :key="address.id"
        class="bg-white rounded-lg shadow p-6"
      >
        <div class="flex justify-between items-start mb-2">
          <span v-if="address.is_default" class="badge-primary">Default</span>
          <div v-else></div>
          <div class="flex gap-2">
            <button @click="openForm(address)" class="text-primary-600 hover:text-primary-700 text-sm">
              Edit
            </button>
            <button @click="deleteAddress(address.id)" class="text-red-600 hover:text-red-700 text-sm">
              Delete
            </button>
          </div>
        </div>
        <p class="text-gray-700">
          {{ address.address_line_1 }}<br>
          <span v-if="address.address_line_2">{{ address.address_line_2 }}<br></span>
          {{ address.city }}, {{ address.state }} {{ address.postal_code }}<br>
          {{ address.country }}
        </p>
      </div>
    </div>
  </div>
</template>
