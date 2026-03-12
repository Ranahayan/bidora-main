import { defineStore } from 'pinia'
import { ref } from 'vue'

interface ProductImage {
  id: number
  image_url: string
  is_primary: boolean
  sort_order: number
}

interface Product {
  id: number
  name: string
  description: string
  price: string
  category?: { id: number; name: string }
  primary_image?: { image_url: string }
  images?: ProductImage[]
  is_premium: boolean
  is_bidding_enabled: boolean
  is_sold_out: boolean
}

interface Category {
  id: number
  name: string
  slug: string
  sub_categories?: Category[]
}

interface Pagination {
  count: number
  next: string | null
  previous: string | null
  currentPage: number
}

interface Filters {
  category: number | null
  sub_category: number | null
  min_price: number | null
  max_price: number | null
  in_stock: boolean | null
  search: string
  gender: string | null
  size: string | null
}

export const useProductsStore = defineStore('products', () => {
  const products = ref<Product[]>([])
  const currentProduct = ref<Product | null>(null)
  const categories = ref<Category[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const pagination = ref<Pagination>({
    count: 0,
    next: null,
    previous: null,
    currentPage: 1,
  })
  const filters = ref<Filters>({
    category: null,
    sub_category: null,
    min_price: null,
    max_price: null,
    in_stock: null,
    search: '',
    gender: null,
    size: null,
  })

  async function fetchProducts(params: Record<string, any> = {}) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const queryParams = {
        ...filters.value,
        ...params,
      }
      // Remove null/empty values
      Object.keys(queryParams).forEach(key => {
        if (queryParams[key] === null || queryParams[key] === '') {
          delete queryParams[key]
        }
      })

      const data = await $api('/products/', { query: queryParams })
      products.value = data.results || data
      pagination.value = {
        count: data.count,
        next: data.next,
        previous: data.previous,
        currentPage: params.page || 1,
      }
    } catch (e: any) {
      error.value = e.data || 'Failed to fetch products'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchProduct(id: number | string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      currentProduct.value = await $api(`/products/${id}/`)
    } catch (e: any) {
      error.value = e.data || 'Failed to fetch product'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchCategories() {
    const { $api } = useNuxtApp()
    try {
      const data = await $api('/categories/')
      categories.value = data.results || data
    } catch (e) {
      console.error('Failed to fetch categories:', e)
    }
  }

  function setFilter(key: keyof Filters, value: any) {
    (filters.value as any)[key] = value
  }

  function clearFilters() {
    filters.value = {
      category: null,
      sub_category: null,
      min_price: null,
      max_price: null,
      in_stock: null,
      search: '',
      gender: null,
      size: null,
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
