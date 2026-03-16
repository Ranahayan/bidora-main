import { defineStore } from 'pinia'
import { ref } from 'vue'

interface Bidding {
  id: number
  product: any
  start_price: string
  current_price: string
  minimum_bid_increment: string
  minimum_next_bid: string
  instant_buy_price?: string
  start_time: string
  end_time: string
  status: 'scheduled' | 'active' | 'ended'
  bid_count: number
  has_ended: boolean
}

interface Bid {
  id: number
  bidding: number
  amount: string
  created_at: string
  is_winning: boolean
}

export const useBiddingStore = defineStore('bidding', () => {
  const activeBiddings = ref<Bidding[]>([])
  const currentBidding = ref<Bidding | null>(null)
  const bidHistory = ref<Bid[]>([])
  const myBids = ref<Bid[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const wsConnection = ref<WebSocket | null>(null)

  async function fetchActiveBiddings() {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const data = await $api('/bidding/')
      activeBiddings.value = data.results || data
    } catch (e: any) {
      error.value = e.data || 'Failed to fetch biddings'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBiddingDetail(productId: number | string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      currentBidding.value = await $api(`/bidding/${productId}/`)
    } catch (e: any) {
      error.value = e.data || 'Failed to fetch bidding detail'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBidHistory(productId: number | string) {
    const { $api } = useNuxtApp()
    try {
      const data = await $api(`/bidding/${productId}/history/`)
      bidHistory.value = data.results || data
    } catch (e) {
      console.error('Failed to fetch bid history:', e)
    }
  }

  async function fetchMyBids() {
    const { $api } = useNuxtApp()
    isLoading.value = true
    try {
      const data = await $api('/bidding/my-bids/')
      myBids.value = data.results || data
    } catch (e: any) {
      error.value = e.data || 'Failed to fetch your bids'
    } finally {
      isLoading.value = false
    }
  }

  async function placeBid(productId: number | string, amount: number) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const result = await $api(`/bidding/${productId}/bid/`, {
        method: 'POST',
        body: { amount },
      })
      // Update current bidding state
      if (currentBidding.value) {
        currentBidding.value.current_price = result.current_price
        currentBidding.value.minimum_next_bid = result.minimum_next_bid
      }
      return result
    } catch (e: any) {
      error.value = e.data?.detail || 'Failed to place bid'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function instantBuy(productId: number | string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    error.value = null
    try {
      const result = await $api(`/bidding/${productId}/instant-buy/`, {
        method: 'POST',
      })
      return result
    } catch (e: any) {
      error.value = e.data?.detail || 'Failed to instant buy'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  // WebSocket connection for real-time updates
  function connectWebSocket(productId: number | string) {
    if (import.meta.server) return

    const config = useRuntimeConfig()
    const wsUrl = config.public.wsUrl || 'ws://localhost:8001/ws'
    wsConnection.value = new WebSocket(`${wsUrl}/bidding/${productId}/`)

    wsConnection.value.onmessage = (event) => {
      const data = JSON.parse(event.data)
      handleWebSocketMessage(data)
    }

    wsConnection.value.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    wsConnection.value.onclose = () => {
      console.log('WebSocket connection closed')
    }
  }

  function handleWebSocketMessage(data: any) {
    switch (data.type) {
      case 'bid_update':
        if (currentBidding.value) {
          currentBidding.value.current_price = data.data.current_price
          currentBidding.value.minimum_next_bid = data.data.minimum_next_bid
          currentBidding.value.bid_count = data.data.bid_count
        }
        break
      case 'bidding_ended':
        if (currentBidding.value) {
          currentBidding.value.status = 'ended'
          currentBidding.value.has_ended = true
        }
        break
      case 'bidding_state':
        if (currentBidding.value && data.data) {
          Object.assign(currentBidding.value, data.data)
        }
        break
    }
  }

  function disconnectWebSocket() {
    if (wsConnection.value) {
      wsConnection.value.close()
      wsConnection.value = null
    }
  }

  return {
    activeBiddings,
    currentBidding,
    bidHistory,
    myBids,
    isLoading,
    error,
    fetchActiveBiddings,
    fetchBiddingDetail,
    fetchBidHistory,
    fetchMyBids,
    placeBid,
    instantBuy,
    connectWebSocket,
    disconnectWebSocket,
  }
})
