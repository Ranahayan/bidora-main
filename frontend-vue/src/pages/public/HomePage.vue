<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { productsService } from '@/services/products.service'
import { biddingService } from '@/services/bidding.service'
import ProductCard from '@/components/products/ProductCard.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const featuredProducts = ref([])
const activeBiddings = ref([])
const isLoading = ref(true)

onMounted(async () => {
  try {
    const [products, biddings] = await Promise.all([
      productsService.getProducts({ page_size: 8 }),
      biddingService.getActiveBiddings({ page_size: 4 }),
    ])
    featuredProducts.value = products.results || products
    activeBiddings.value = biddings.results || biddings
  } catch (error) {
    console.error('Failed to load homepage data:', error)
  } finally {
    isLoading.value = false
  }
})
</script>

<template>
  <div>
    <!-- Hero Section -->
    <section class="bg-gradient-to-r from-primary-600 to-primary-800 text-white py-20">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <h1 class="text-4xl md:text-5xl font-bold mb-6">
          Premium Footwear Collection
        </h1>
        <p class="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
          Discover exclusive shoes through our unique bidding system or shop premium products directly.
        </p>
        <div class="flex justify-center space-x-4">
          <RouterLink to="/products" class="btn bg-white text-primary-600 hover:bg-gray-100">
            Shop Now
          </RouterLink>
          <RouterLink to="/bidding" class="btn border-2 border-white text-white hover:bg-white/10">
            Start Bidding
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Loading State -->
    <div v-if="isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <template v-else>
      <!-- Active Biddings Section -->
      <section v-if="activeBiddings.length > 0" class="py-16 bg-gray-50">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div class="flex justify-between items-center mb-8">
            <h2 class="text-2xl font-bold text-gray-900">Active Biddings</h2>
            <RouterLink to="/bidding" class="text-primary-600 hover:text-primary-700 font-medium">
              View All &rarr;
            </RouterLink>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <div
              v-for="bidding in activeBiddings"
              :key="bidding.id"
              class="card hover:shadow-lg transition-shadow"
            >
              <RouterLink :to="`/bidding/${bidding.product.id}`">
                <img
                  :src="bidding.product.primary_image?.image_url || '/placeholder.jpg'"
                  :alt="bidding.product.name"
                  class="w-full h-48 object-cover"
                >
                <div class="p-4">
                  <h3 class="font-semibold text-gray-900 truncate">{{ bidding.product.name }}</h3>
                  <div class="mt-2 flex justify-between items-center">
                    <span class="text-primary-600 font-bold">${{ bidding.current_price }}</span>
                    <span class="text-sm text-gray-500">{{ bidding.bid_count }} bids</span>
                  </div>
                  <div class="mt-2 text-sm text-red-600">
                    Ends in {{ Math.floor(bidding.time_remaining / 3600) }}h {{ Math.floor((bidding.time_remaining % 3600) / 60) }}m
                  </div>
                </div>
              </RouterLink>
            </div>
          </div>
        </div>
      </section>

      <!-- Featured Products Section -->
      <section class="py-16">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div class="flex justify-between items-center mb-8">
            <h2 class="text-2xl font-bold text-gray-900">Featured Products</h2>
            <RouterLink to="/products" class="text-primary-600 hover:text-primary-700 font-medium">
              View All &rarr;
            </RouterLink>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <ProductCard
              v-for="product in featuredProducts"
              :key="product.id"
              :product="product"
            />
          </div>
        </div>
      </section>

      <!-- Features Section -->
      <section class="py-16 bg-gray-50">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 class="text-2xl font-bold text-gray-900 text-center mb-12">Why Choose Us</h2>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div class="text-center">
              <div class="bg-primary-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <h3 class="text-lg font-semibold mb-2">Authentic Products</h3>
              <p class="text-gray-600">100% genuine products with quality guarantee</p>
            </div>
            <div class="text-center">
              <div class="bg-primary-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
              <h3 class="text-lg font-semibold mb-2">Unique Bidding</h3>
              <p class="text-gray-600">Win exclusive products through our bidding system</p>
            </div>
            <div class="text-center">
              <div class="bg-primary-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" />
                </svg>
              </div>
              <h3 class="text-lg font-semibold mb-2">Fast Shipping</h3>
              <p class="text-gray-600">Quick and secure delivery to your doorstep</p>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>
