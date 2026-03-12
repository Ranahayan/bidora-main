<script setup lang="ts">
const { $api } = useNuxtApp()

const products = ref<any[]>([])
const isLoading = ref(true)

useHead({
  title: 'Premium Products - Bidora',
})

onMounted(async () => {
  try {
    const data = await $api('/products/', { query: { is_premium: true } })
    products.value = data.results || data
  } catch (error) {
    console.error('Failed to load premium products:', error)
  } finally {
    isLoading.value = false
  }
})
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <div class="text-center mb-12">
      <h1 class="text-3xl font-bold mb-4">Premium Collection</h1>
      <p class="text-gray-600 max-w-2xl mx-auto">
        Discover our exclusive selection of premium products, curated for the discerning customer.
      </p>
    </div>

    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="products.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500 mb-4">No premium products available at the moment</p>
      <NuxtLink to="/products" class="btn-primary">
        Browse All Products
      </NuxtLink>
    </div>

    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      <ProductsProductCard
        v-for="product in products"
        :key="product.id"
        :product="product"
      />
    </div>
  </div>
</template>
