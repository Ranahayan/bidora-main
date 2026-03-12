<script setup lang="ts">
const route = useRoute()
const productsStore = useProductsStore()
const cartStore = useCartStore()
const uiStore = useUiStore()

const productId = computed(() => route.params.id as string)
const quantity = ref(1)
const selectedImageIndex = ref(0)

const productImages = computed(() => {
  return productsStore.currentProduct?.images || []
})

const selectedImage = computed(() => {
  if (productImages.value.length > 0) {
    return productImages.value[selectedImageIndex.value]?.image_url
  }
  return productsStore.currentProduct?.primary_image?.image_url || '/placeholder.jpg'
})

function selectImage(index: number) {
  selectedImageIndex.value = index
}

function nextImage() {
  if (productImages.value.length > 0) {
    selectedImageIndex.value = (selectedImageIndex.value + 1) % productImages.value.length
  }
}

function prevImage() {
  if (productImages.value.length > 0) {
    selectedImageIndex.value = (selectedImageIndex.value - 1 + productImages.value.length) % productImages.value.length
  }
}

useHead({
  title: computed(() => productsStore.currentProduct?.name ? `${productsStore.currentProduct.name} - Bidora` : 'Product - Bidora'),
})

onMounted(() => {
  productsStore.fetchProduct(productId.value)
})

watch(productId, (newId) => {
  selectedImageIndex.value = 0
  productsStore.fetchProduct(newId)
})

function addToCart() {
  if (!productsStore.currentProduct) return

  if (productsStore.currentProduct.is_bidding_enabled) {
    uiStore.showWarning('This product is only available through bidding.')
    return
  }
  if (productsStore.currentProduct.is_sold_out) {
    uiStore.showError('This product is sold out.')
    return
  }

  cartStore.addItem(productsStore.currentProduct, quantity.value)
  uiStore.showSuccess('Added to cart!')
}

function buyNow() {
  if (!productsStore.currentProduct) return

  if (productsStore.currentProduct.is_bidding_enabled) {
    uiStore.showWarning('This product is only available through bidding.')
    return
  }
  if (productsStore.currentProduct.is_sold_out) {
    uiStore.showError('This product is sold out.')
    return
  }

  // Only add to cart if product is not already in cart
  const existingItem = cartStore.items.find(item => item.id === productsStore.currentProduct?.id)
  if (!existingItem) {
    cartStore.addItem(productsStore.currentProduct, quantity.value)
  }
  navigateTo('/cart')
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <div v-if="productsStore.isLoading" class="py-20">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="!productsStore.currentProduct" class="bg-white rounded-lg shadow p-8 text-center">
      <p class="text-gray-500">Product not found</p>
      <NuxtLink to="/products" class="btn-primary mt-4 inline-block">
        Back to Products
      </NuxtLink>
    </div>

    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 p-6">
        <!-- Product Image Carousel -->
        <div>
          <!-- Main Image with Navigation -->
          <div class="relative">
            <img
              :src="selectedImage"
              :alt="productsStore.currentProduct.name"
              class="w-full h-96 object-cover rounded-lg"
            >
            <!-- Navigation Arrows (show only if multiple images) -->
            <template v-if="productImages.length > 1">
              <button
                @click="prevImage"
                class="absolute left-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white rounded-full p-2 transition-colors"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
                </svg>
              </button>
              <button
                @click="nextImage"
                class="absolute right-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white rounded-full p-2 transition-colors"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </button>
              <!-- Image Counter -->
              <div class="absolute bottom-2 right-2 bg-black/50 text-white text-sm px-2 py-1 rounded">
                {{ selectedImageIndex + 1 }} / {{ productImages.length }}
              </div>
            </template>
          </div>

          <!-- Thumbnail Strip -->
          <div v-if="productImages.length > 1" class="flex gap-2 mt-4 overflow-x-auto pb-2">
            <button
              v-for="(image, index) in productImages"
              :key="image.id"
              @click="selectImage(index)"
              class="flex-shrink-0 w-20 h-20 rounded-md overflow-hidden border-2 transition-colors"
              :class="selectedImageIndex === index ? 'border-primary-500' : 'border-transparent hover:border-gray-300'"
            >
              <img
                :src="image.image_url"
                :alt="`${productsStore.currentProduct.name} - Image ${index + 1}`"
                class="w-full h-full object-cover"
              >
            </button>
          </div>
        </div>

        <!-- Product Info -->
        <div>
          <div class="flex flex-wrap gap-2 mb-4">
            <span v-if="productsStore.currentProduct.is_sold_out" class="badge-danger">Sold Out</span>
            <span v-if="productsStore.currentProduct.is_premium" class="badge-warning">Premium</span>
            <span v-if="productsStore.currentProduct.is_bidding_enabled" class="badge-primary">Bidding Only</span>
          </div>

          <h1 class="text-3xl font-bold text-gray-900 mb-2">
            {{ productsStore.currentProduct.name }}
          </h1>

          <p v-if="productsStore.currentProduct.category" class="text-gray-500 mb-4">
            {{ productsStore.currentProduct.category.name }}
          </p>

          <p class="text-2xl font-bold text-primary-600 mb-6">
            ${{ productsStore.currentProduct.price }}
          </p>

          <p class="text-gray-600 mb-6">
            {{ productsStore.currentProduct.description }}
          </p>

          <!-- Add to Cart / Buy Now -->
          <div v-if="!productsStore.currentProduct.is_bidding_enabled && !productsStore.currentProduct.is_sold_out" class="space-y-4">
            <div class="flex items-center gap-4">
              <div class="flex items-center border rounded-md">
                <button
                  @click="quantity = Math.max(1, quantity - 1)"
                  class="px-3 py-2 text-gray-600 hover:bg-gray-100"
                >
                  -
                </button>
                <span class="px-4 py-2">{{ quantity }}</span>
                <button
                  @click="quantity++"
                  class="px-3 py-2 text-gray-600 hover:bg-gray-100"
                >
                  +
                </button>
              </div>
              <button @click="addToCart" class="btn-secondary flex-1">
                Add to Cart
              </button>
            </div>
            <button @click="buyNow" class="btn-primary w-full">
              Buy Now
            </button>
          </div>

          <!-- Bidding Link -->
          <NuxtLink
            v-else-if="productsStore.currentProduct.is_bidding_enabled"
            :to="`/bidding/${productsStore.currentProduct.id}`"
            class="btn-primary w-full text-center block"
          >
            Go to Bidding
          </NuxtLink>

          <!-- Sold Out -->
          <button v-else class="btn-secondary w-full" disabled>
            Sold Out
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
