<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()
const router = useRouter()

const products = ref<any[]>([])
const isLoading = ref(false)
const isSubmitting = ref(false)

const form = ref({
  product: '',
  title: '',
  description: '',
  ticket_price: '10',
  max_tickets: '',
  max_tickets_per_user: '100',
  min_tickets_to_draw: '1',
  show_stats: true,
  start_time: '',
  end_time: '',
  status: 'draft',
})

useHead({ title: 'Create Lottery - Admin - Bidora' })

onMounted(async () => {
  isLoading.value = true
  try {
    const data = await $api('/products/')
    products.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch products:', error)
  } finally {
    isLoading.value = false
  }

  // Set default start time to now
  const now = new Date()
  form.value.start_time = now.toISOString().slice(0, 16)

  // Set default end time to 24 hours from now
  const endTime = new Date(now.getTime() + 24 * 60 * 60 * 1000)
  form.value.end_time = endTime.toISOString().slice(0, 16)
})

async function handleSubmit() {
  if (!form.value.product) {
    uiStore.showError('Please select a product')
    return
  }

  isSubmitting.value = true
  try {
    const payload = {
      ...form.value,
      max_tickets: form.value.max_tickets ? parseInt(form.value.max_tickets) : null,
      max_tickets_per_user: parseInt(form.value.max_tickets_per_user),
      min_tickets_to_draw: parseInt(form.value.min_tickets_to_draw),
      ticket_price: form.value.ticket_price,
    }

    await $api('/admin/lottery/create/', {
      method: 'POST',
      body: payload
    })

    uiStore.showSuccess('Lottery created successfully!')
    router.push('/admin/lottery')
  } catch (error: any) {
    const message = error.data?.detail
      || Object.values(error.data || {}).flat()[0]
      || 'Failed to create lottery'
    uiStore.showError(message as string)
  } finally {
    isSubmitting.value = false
  }
}

// Auto-fill title when product is selected
watch(() => form.value.product, (productId) => {
  if (productId) {
    const product = products.value.find(p => p.id === productId)
    if (product && !form.value.title) {
      form.value.title = `Win ${product.name}`
    }
  }
})
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/lottery" class="text-primary-600 hover:text-primary-700">
        ← Back to Lotteries
      </NuxtLink>
    </div>

    <div class="bg-white rounded-lg shadow p-6 max-w-2xl">
      <h1 class="text-2xl font-bold mb-6">Create New Lottery</h1>

      <div v-if="isLoading" class="py-10">
        <LoadingSpinner />
      </div>

      <form v-else @submit.prevent="handleSubmit" class="space-y-6">
        <!-- Product Selection -->
        <div>
          <label class="label">Product *</label>
          <select v-model="form.product" required class="input">
            <option value="">Select a product</option>
            <option v-for="product in products" :key="product.id" :value="product.id">
              {{ product.name }} - Rs. {{ product.price }}
            </option>
          </select>
        </div>

        <!-- Title -->
        <div>
          <label class="label">Lottery Title *</label>
          <input v-model="form.title" type="text" required class="input" placeholder="e.g., Win iPhone 15 Pro">
        </div>

        <!-- Description -->
        <div>
          <label class="label">Description</label>
          <textarea v-model="form.description" rows="3" class="input" placeholder="Optional lottery description..."></textarea>
        </div>

        <!-- Ticket Settings -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="label">Ticket Price (Rs.) *</label>
            <input v-model="form.ticket_price" type="number" min="1" step="0.01" required class="input" placeholder="10">
          </div>
          <div>
            <label class="label">Max Tickets (optional)</label>
            <input v-model="form.max_tickets" type="number" min="1" class="input" placeholder="Unlimited">
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="label">Max Tickets Per User</label>
            <input v-model="form.max_tickets_per_user" type="number" min="1" required class="input" placeholder="100">
          </div>
          <div>
            <label class="label">Min Tickets to Draw</label>
            <input v-model="form.min_tickets_to_draw" type="number" min="1" required class="input" placeholder="1">
          </div>
        </div>

        <!-- Time Settings -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="label">Start Time *</label>
            <input v-model="form.start_time" type="datetime-local" required class="input">
          </div>
          <div>
            <label class="label">End Time *</label>
            <input v-model="form.end_time" type="datetime-local" required class="input">
          </div>
        </div>

        <!-- Visibility Settings -->
        <div class="flex items-center gap-3">
          <input
            type="checkbox"
            id="show_stats"
            v-model="form.show_stats"
            class="w-4 h-4 text-primary-600 rounded border-gray-300 focus:ring-primary-500"
          >
          <label for="show_stats" class="text-sm text-gray-700">
            Show stats to users (Tickets Sold, Participants, Available)
          </label>
        </div>

        <!-- Status -->
        <div>
          <label class="label">Initial Status</label>
          <select v-model="form.status" class="input">
            <option value="draft">Draft (won't be visible)</option>
            <option value="active">Active (visible & accepting tickets)</option>
          </select>
        </div>

        <!-- Submit -->
        <div class="flex gap-4">
          <button
            type="submit"
            :disabled="isSubmitting"
            class="btn-primary flex-1"
          >
            {{ isSubmitting ? 'Creating...' : 'Create Lottery' }}
          </button>
          <NuxtLink to="/admin/lottery" class="btn-secondary flex-1 text-center">
            Cancel
          </NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
