import { defineStore } from 'pinia'
import { ref } from 'vue'
import { productsService } from '@/services/products.service'
import { categoriesService } from '@/services/categories.service'

export const useProductsStore = defineStore('products', () => {
  const products = ref([])
  const currentProduct = ref(null)
  const categories = ref([])
  const isLoading = ref(false)
  const error = ref(null)
  const pagination = ref({
    count: 0,
    next: null,
    previous: null,
    currentPage: 1,
  })
  const filters = ref({
    category: null,
    sub_category: null,
    min_price: null,
    max_price: null,
    in_stock: null,
    search: '',
  })

  async function fetchProducts(params = {}) {
    isLoading.value = true
    error.value = null
    try {
      const data = await productsService.getProducts({
        ...filters.value,
        ...params,
      })
      products.value = data.results || data
      pagination.value = {
        count: data.count,
        next: data.next,
        previous: data.previous,
        currentPage: params.page || 1,
      }
    } catch (e) {
      error.value = e.response?.data || 'Failed to fetch products'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchProduct(id) {
    isLoading.value = true
    error.value = null
    try {
      currentProduct.value = await productsService.getProduct(id)
    } catch (e) {
      error.value = e.response?.data || 'Failed to fetch product'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchCategories() {
    try {
      const data = await categoriesService.getCategories()
      categories.value = data.results || data
    } catch (e) {
      console.error('Failed to fetch categories:', e)
    }
  }

  function setFilter(key, value) {
    filters.value[key] = value
  }

  function clearFilters() {
    filters.value = {
      category: null,
      sub_category: null,
      min_price: null,
      max_price: null,
      in_stock: null,
      search: '',
    }
  }

  return {
    products,
    currentProduct,
    categories,
    isLoading,
    error,
    pagination,
    filters,
    fetchProducts,
    fetchProduct,
    fetchCategories,
    setFilter,
    clearFilters,
  }
})
