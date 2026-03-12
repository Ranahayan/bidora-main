<script setup lang="ts">
const productsStore = useProductsStore()

useHead({
  title: 'All Products - Bidora',
})

onMounted(() => {
  productsStore.fetchProducts()
  productsStore.fetchCategories()
})

const totalPages = computed(() => Math.ceil(productsStore.pagination.count / 12))

const genderOptions = [
  { value: '', label: 'All' },
  { value: 'men', label: 'Men' },
  { value: 'women', label: 'Women' },
  { value: 'unisex', label: 'Unisex' },
]

const sizeOptions = ['36', '37', '38', '39', '40', '41', '42', '43', '44', '45', '46']

function handlePageChange(page: number) {
  productsStore.fetchProducts({ page })
}

function handleSearch() {
  productsStore.fetchProducts({ page: 1 })
}

function handleCategoryFilter(categoryId: number | null) {
  productsStore.setFilter('category', categoryId)
  productsStore.fetchProducts({ page: 1 })
}

function handleGenderFilter(gender: string) {
  productsStore.setFilter('gender', gender || null)
  productsStore.fetchProducts({ page: 1 })
}

function handleSizeFilter(size: string) {
  productsStore.setFilter('size', size || null)
  productsStore.fetchProducts({ page: 1 })
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-8">All Products</h1>

    <div class="flex flex-col lg:flex-row gap-8">
      <!-- Filters Sidebar -->
      <aside class="lg:w-64 flex-shrink-0">
        <div class="bg-white rounded-lg shadow p-4">
          <h3 class="font-semibold mb-4">Filters</h3>

          <!-- Search -->
          <div class="mb-4">
            <label class="label">Search</label>
            <input
              v-model="productsStore.filters.search"
              type="text"
              class="input"
              placeholder="Search products..."
              @keyup.enter="handleSearch"
            >
          </div>

          <!-- Categories -->
          <div class="mb-4">
            <label class="label">Category</label>
            <select
              :value="productsStore.filters.category"
              class="input"
              @change="handleCategoryFilter(($event.target as HTMLSelectElement).value ? Number(($event.target as HTMLSelectElement).value) : null)"
            >
              <option :value="null">All Categories</option>
              <option
                v-for="category in productsStore.categories"
                :key="category.id"
                :value="category.id"
              >
                {{ category.name }}
              </option>
            </select>
          </div>

          <!-- Gender Filter -->
          <div class="mb-4">
            <label class="label">Gender</label>
            <select
              :value="productsStore.filters.gender || ''"
              class="input"
              @change="handleGenderFilter(($event.target as HTMLSelectElement).value)"
            >
              <option
                v-for="option in genderOptions"
                :key="option.value"
                :value="option.value"
              >
                {{ option.label }}
              </option>
            </select>
          </div>

          <!-- Size Filter -->
          <div class="mb-4">
            <label class="label">Size</label>
            <select
              :value="productsStore.filters.size || ''"
              class="input"
              @change="handleSizeFilter(($event.target as HTMLSelectElement).value)"
            >
              <option value="">All Sizes</option>
              <option
                v-for="size in sizeOptions"
                :key="size"
                :value="size"
              >
                {{ size }}
              </option>
            </select>
          </div>

          <!-- Price Range -->
          <div class="mb-4">
            <label class="label">Price Range</label>
            <div class="flex gap-2">
              <input
                v-model="productsStore.filters.min_price"
                type="number"
                class="input"
                placeholder="Min"
              >
              <input
                v-model="productsStore.filters.max_price"
                type="number"
                class="input"
                placeholder="Max"
              >
            </div>
          </div>

          <button @click="handleSearch" class="btn-primary w-full mb-2">
            Apply Filters
          </button>
          <button @click="productsStore.clearFilters(); handleSearch()" class="btn-secondary w-full">
            Clear Filters
          </button>
        </div>
      </aside>

      <!-- Products Grid -->
      <div class="flex-1">
        <div v-if="productsStore.isLoading" class="py-20">
          <LoadingSpinner size="lg" />
        </div>

        <div v-else-if="productsStore.products.length === 0" class="bg-white rounded-lg shadow p-8 text-center">
          <p class="text-gray-500">No products found</p>
        </div>

        <template v-else>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            <ProductsProductCard
              v-for="product in productsStore.products"
              :key="product.id"
              :product="product"
            />
          </div>

          <div class="mt-8">
            <Pagination
              :current-page="productsStore.pagination.currentPage"
              :total-pages="totalPages"
              :has-next="!!productsStore.pagination.next"
              :has-previous="!!productsStore.pagination.previous"
              @page-change="handlePageChange"
            />
          </div>
        </template>
      </div>
    </div>
  </div>
</template>
