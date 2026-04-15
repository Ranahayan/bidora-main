import { defineStore } from 'pinia'
import { ref } from 'vue'
import { biddingService } from '@/services/bidding.service'

export const useBiddingStore = defineStore('bidding', () => {
  const activeBiddings = ref([])
  const currentBidding = ref(null)
  const bidHistory = ref([])
  const myBids = ref([])
  const isLoading = ref(false)
  const error = ref(null)
  const wsConnection = ref(null)

  async function fetchActiveBiddings() {
    isLoading.value = true
    error.value = null
    try {
      const data = await biddingService.getActiveBiddings()
      activeBiddings.value = data.results || data
    } catch (e) {
      error.value = e.response?.data || 'Failed to fetch biddings'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBiddingDetail(productId) {
    isLoading.value = true
    error.value = null
    try {
      currentBidding.value = await biddingService.getBiddingDetail(productId)
    } catch (e) {
      error.value = e.response?.data || 'Failed to fetch bidding detail'
    } finally {
      isLoading.value = false
    }
  }

  async function fetchBidHistory(productId) {
    try {
      const data = await biddingService.getBidHistory(productId)
      bidHistory.value = data.results || data
    } catch (e) {
      console.error('Failed to fetch bid history:', e)
    }
  }

  async function fetchMyBids() {
    isLoading.value = true
    try {
      const data = await biddingService.getMyBids()
      myBids.value = data.results || data
    } catch (e) {
      error.value = e.response?.data || 'Failed to fetch your bids'
    } finally {
      isLoading.value = false
    }
  }

  async function placeBid(productId, amount) {
    isLoading.value = true
    error.value = null
    try {
      const result = await biddingService.placeBid(productId, amount)
      // Update current bidding state
      if (currentBidding.value) {
        currentBidding.value.current_price = result.current_price
        currentBidding.value.minimum_next_bid = result.minimum_next_bid
      }
      return result
    } catch (e) {
      error.value = e.response?.data?.detail || 'Failed to place bid'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function instantBuy(productId) {
    isLoading.value = true
    error.value = null
    try {
      const result = await biddingService.instantBuy(productId)
      return result
    } catch (e) {
      error.value = e.response?.data?.detail || 'Failed to instant buy'
      throw e
    } finally {
      isLoading.value = false
    }
  }

  // WebSocket connection for real-time updates
  function connectWebSocket(productId) {
    const wsUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws'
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

  function handleWebSocketMessage(data) {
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
