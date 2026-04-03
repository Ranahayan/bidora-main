<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const isLoading = ref(false)
const categories = ref<any[]>([])
const form = ref({
  name: '',
  description: '',
  price: '',
  category: null as number | null,
  stock_quantity: 0,
  is_premium: false,
  is_bidding_enabled: false,
})

useHead({ title: 'New Product - Admin - Bidora' })

onMounted(async () => {
  const data = await $api('/categories/')
  categories.value = data.results || data
})

async function handleSubmit() {
  isLoading.value = true
  try {
    await $api('/products/', { method: 'POST', body: form.value })
    uiStore.showSuccess('Product created!')
    navigateTo('/admin/products')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to create product')
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/products" class="text-primary-600 hover:text-primary-700">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">New Product</h1>
    </div>
    <div class="bg-white rounded-lg shadow p-6 max-w-2xl">
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div><label class="label">Name</label><input v-model="form.name" required class="input"></div>
        <div><label class="label">Description</label><textarea v-model="form.description" rows="4" class="input"></textarea></div>
        <div class="grid grid-cols-2 gap-4">
          <div><label class="label">Price</label><input v-model="form.price" type="number" step="0.01" required class="input"></div>
          <div><label class="label">Stock</label><input v-model="form.stock_quantity" type="number" class="input"></div>
        </div>
        <div><label class="label">Category</label>
          <select v-model="form.category" class="input">
            <option :value="null">Select</option>
            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div class="flex gap-6">
          <label class="flex items-center"><input v-model="form.is_premium" type="checkbox" class="mr-2"> Premium</label>
          <label class="flex items-center"><input v-model="form.is_bidding_enabled" type="checkbox" class="mr-2"> Bidding Only</label>
        </div>
        <div class="flex gap-4">
          <button type="submit" :disabled="isLoading" class="btn-primary">{{ isLoading ? 'Creating...' : 'Create' }}</button>
          <NuxtLink to="/admin/products" class="btn-secondary">Cancel</NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
