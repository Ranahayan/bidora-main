export function useApi() {
  const config = useRuntimeConfig()
  const baseURL = config.public.apiUrl as string

  function getHeaders() {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }
    return headers
  }

  async function fetchApi<T>(
    endpoint: string,
    options: {
      method?: string
      body?: any
      query?: Record<string, any>
    } = {}
  ): Promise<T> {
    const { data, error } = await useFetch<T>(`${baseURL}${endpoint}`, {
      method: options.method || 'GET',
      body: options.body,
      query: options.query,
      headers: getHeaders(),
      credentials: 'include', // Send cookies with requests
    })

    if (error.value) {
      throw error.value
    }

    return data.value as T
  }

  return {
    fetchApi,
    baseURL,
  }
}

// Type-safe composable for products
export function useProducts() {
  const { $api } = useNuxtApp()

  async function getProducts(params?: Record<string, any>) {
    return $api('/products/', { query: params })
  }

  async function getProduct(id: number | string) {
    return $api(`/products/${id}/`)
  }

  async function getCategories() {
    return $api('/categories/')
  }

  return {
    getProducts,
    getProduct,
    getCategories,
  }
}

// Type-safe composable for bidding
export function useBidding() {
  const { $api } = useNuxtApp()

  async function getActiveBiddings() {
    return $api('/bidding/')
  }

  async function getBiddingDetail(productId: number | string) {
    return $api(`/bidding/${productId}/`)
  }

  async function placeBid(productId: number | string, amount: number) {
    return $api(`/bidding/${productId}/bid/`, {
      method: 'POST',
      body: { amount },
    })
  }

  async function instantBuy(productId: number | string) {
    return $api(`/bidding/${productId}/instant-buy/`, {
      method: 'POST',
    })
  }

  return {
    getActiveBiddings,
    getBiddingDetail,
    placeBid,
    instantBuy,
  }
}

// Type-safe composable for orders
export function useOrders() {
  const { $api } = useNuxtApp()

  async function getOrders(params?: Record<string, any>) {
    return $api('/orders/', { query: params })
  }

  async function getOrder(id: number | string) {
    return $api(`/orders/${id}/`)
  }

  async function createOrder(data: any) {
    return $api('/orders/', {
      method: 'POST',
      body: data,
    })
  }

  return {
    getOrders,
    getOrder,
    createOrder,
  }
}
