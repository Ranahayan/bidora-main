<script setup>
import { RouterLink } from 'vue-router'
import { useCartStore } from '@/stores/cart.store'
import { useUiStore } from '@/stores/ui.store'

const props = defineProps({
  product: {
    type: Object,
    required: true,
  },
})

const cartStore = useCartStore()
const uiStore = useUiStore()

function addToCart() {
  if (props.product.is_bidding_enabled) {
    uiStore.showWarning('This product is only available through bidding.')
    return
  }
  if (props.product.is_sold_out) {
    uiStore.showError('This product is sold out.')
    return
  }
  cartStore.addItem(props.product)
  uiStore.showSuccess('Added to cart!')
}
</script>

<template>
  <div class="card group hover:shadow-lg transition-shadow">
    <RouterLink :to="`/products/${product.id}`" class="block">
      <div class="relative">
        <img
          :src="product.primary_image?.image_url || '/placeholder.jpg'"
          :alt="product.name"
          class="w-full h-48 object-cover group-hover:opacity-90 transition-opacity"
        >
        <!-- Tags -->
        <div class="absolute top-2 left-2 flex flex-wrap gap-1">
          <span v-if="product.is_sold_out" class="badge-danger">Sold Out</span>
          <span v-if="product.is_premium" class="badge-warning">Premium</span>
          <span v-if="product.is_bidding_enabled" class="badge-primary">Bidding</span>
        </div>
      </div>
    </RouterLink>
    <div class="p-4">
      <RouterLink :to="`/products/${product.id}`">
        <h3 class="font-semibold text-gray-900 truncate hover:text-primary-600">
          {{ product.name }}
        </h3>
      </RouterLink>
      <p class="text-sm text-gray-500 mt-1">{{ product.category?.name }}</p>
      <div class="mt-3 flex items-center justify-between">
        <span class="text-lg font-bold text-primary-600">${{ product.price }}</span>
        <button
          v-if="!product.is_bidding_enabled && !product.is_sold_out"
          @click="addToCart"
          class="btn-primary text-sm py-1.5"
        >
          Add to Cart
        </button>
        <RouterLink
          v-else-if="product.is_bidding_enabled"
          :to="`/bidding/${product.id}`"
          class="btn-secondary text-sm py-1.5"
        >
          Place Bid
        </RouterLink>
      </div>
    </div>
  </div>
</template>
