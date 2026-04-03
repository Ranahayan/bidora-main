<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const productId = computed(() => route.params.id as string)
const isLoading = ref(true)
const isSaving = ref(false)
const categories = ref<any[]>([])
const form = ref({ name: '', description: '', price: '', category: null as number | null, stock_quantity: 0, is_premium: false, is_bidding_enabled: false })

useHead({ title: 'Edit Product - Admin - Bidora' })

onMounted(async () => {
  const [product, cats] = await Promise.all([
    $api(`/products/${productId.value}/`),
    $api('/categories/'),
  ])
  form.value = { name: product.name, description: product.description || '', price: product.price, category: product.category?.id, stock_quantity: product.stock_quantity, is_premium: product.is_premium, is_bidding_enabled: product.is_bidding_enabled }
  categories.value = cats.results || cats
  isLoading.value = false
})

async function handleSubmit() {
  isSaving.value = true
  try {
    await $api(`/products/${productId.value}/`, { method: 'PATCH', body: form.value })
    uiStore.showSuccess('Product updated!')
    navigateTo('/admin/products')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to update')
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/products" class="text-primary-600">&larr; Back</NuxtLink>
      <h1 class="text-2xl font-bold mt-2">Edit Product</h1>
    </div>
    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow p-6 max-w-2xl">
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
          <button type="submit" :disabled="isSaving" class="btn-primary">{{ isSaving ? 'Saving...' : 'Save' }}</button>
          <NuxtLink to="/admin/products" class="btn-secondary">Cancel</NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
