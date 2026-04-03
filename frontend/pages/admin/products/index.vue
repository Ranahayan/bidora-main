<script setup lang="ts">
definePageMeta({
  layout: 'admin',
  middleware: 'admin',
})

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const products = ref<any[]>([])
const isLoading = ref(true)
const pagination = ref({ count: 0, next: null, previous: null, currentPage: 1 })

useHead({
  title: 'Products - Admin - Bidora',
})

onMounted(async () => {
  await fetchProducts()
})

async function fetchProducts(page = 1) {
  try {
    const data = await $api('/products/', { query: { page } })
    products.value = data.results || data
    pagination.value = { count: data.count, next: data.next, previous: data.previous, currentPage: page }
  } catch (error) {
    console.error('Failed to fetch products:', error)
  } finally {
    isLoading.value = false
  }
}

async function deleteProduct(id: string) {
  if (!confirm('Are you sure you want to delete this product?')) return
  try {
    await $api(`/products/${id}/`, { method: 'DELETE' })
    uiStore.showSuccess('Product deleted!')
    await fetchProducts(pagination.value.currentPage)
  } catch (error) {
    uiStore.showError('Failed to delete product')
  }
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Products</h1>
      <NuxtLink to="/admin/products/new" class="btn-primary">Add Product</NuxtLink>
    </div>

    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>

    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Product</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Category</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Price</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-for="product in products" :key="product.id">
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="flex items-center">
                <img :src="product.primary_image?.image_url || '/placeholder.jpg'" class="w-10 h-10 rounded object-cover mr-3">
                <span class="font-medium">{{ product.name }}</span>
              </div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-gray-500">{{ product.category?.name }}</td>
            <td class="px-6 py-4 whitespace-nowrap">${{ product.price }}</td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span v-if="product.is_sold_out" class="badge-danger">Sold Out</span>
              <span v-else-if="product.is_bidding_enabled" class="badge-primary">Bidding</span>
              <span v-else class="badge-success">Available</span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-right">
              <NuxtLink :to="`/admin/products/${product.id}`" class="text-primary-600 hover:text-primary-700 mr-4">Edit</NuxtLink>
              <button @click="deleteProduct(product.id)" class="text-red-600 hover:text-red-700">Delete</button>
            </td>
          </tr>
          <tr v-if="products.length === 0"><td colspan="5" class="px-6 py-10 text-center text-gray-500">No products found</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
