<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const isLoading = ref(false)
const products = ref<any[]>([])
const form = ref({
  product: null as number | null,
  start_price: '',
  minimum_bid_increment: '1.00',
  instant_buy_price: '',
  start_time: '',
  end_time: '',
})

useHead({ title: 'New Auction - Admin - Bidora' })

onMounted(async () => {
  const data = await $api('/products/', { query: { is_bidding_enabled: true } })
  products.value = data.results || data
})

async function handleSubmit() {
  isLoading.value = true
  try {
    await $api('/bidding/', { method: 'POST', body: form.value })
    uiStore.showSuccess('Auction created!')
    navigateTo('/admin/bidding')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to create auction')
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/bidding" class="text-primary-600">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">New Auction</h1>
    </div>
    <div class="bg-white rounded-lg shadow p-6 max-w-2xl">
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div>
          <label class="label">Product</label>
          <select v-model="form.product" required class="input">
            <option :value="null">Select a product</option>
            <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
          </select>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div><label class="label">Start Price</label><input v-model="form.start_price" type="number" step="0.01" required class="input"></div>
          <div><label class="label">Min Increment</label><input v-model="form.minimum_bid_increment" type="number" step="0.01" required class="input"></div>
        </div>
        <div><label class="label">Instant Buy Price (optional)</label><input v-model="form.instant_buy_price" type="number" step="0.01" class="input"></div>
        <div class="grid grid-cols-2 gap-4">
          <div><label class="label">Start Time</label><input v-model="form.start_time" type="datetime-local" required class="input"></div>
          <div><label class="label">End Time</label><input v-model="form.end_time" type="datetime-local" required class="input"></div>
        </div>
        <div class="flex gap-4">
          <button type="submit" :disabled="isLoading" class="btn-primary">{{ isLoading ? 'Creating...' : 'Create Auction' }}</button>
          <NuxtLink to="/admin/bidding" class="btn-secondary">Cancel</NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
