import api from './api'

export const biddingService = {
  async getActiveBiddings(params = {}) {
    const response = await api.get('/bidding/', { params })
    return response.data
  },

  async getBiddingDetail(productId) {
    const response = await api.get(`/bidding/${productId}/`)
    return response.data
  },

  async placeBid(productId, amount) {
    const response = await api.post(`/bidding/${productId}/bid/`, { amount })
    return response.data
  },

  async instantBuy(productId) {
    const response = await api.post(`/bidding/${productId}/instant-buy/`)
    return response.data
  },

  async getBidHistory(productId) {
    const response = await api.get(`/bidding/${productId}/history/`)
    return response.data
  },

  async getMyBids() {
    const response = await api.get('/bidding/my-bids/')
    return response.data
  },

  // Admin methods
  async createBiddingConfig(data) {
    const response = await api.post('/admin/bidding/', data)
    return response.data
  },

  async updateBiddingConfig(id, data) {
    const response = await api.patch(`/admin/bidding/${id}/`, data)
    return response.data
  },

  async endBidding(id) {
    const response = await api.post(`/admin/bidding/${id}/end/`)
    return response.data
  },

  async cancelBidding(id) {
    const response = await api.post(`/admin/bidding/${id}/cancel/`)
    return response.data
  },

  async cancelBid(bidId) {
    const response = await api.delete(`/admin/bids/${bidId}/`)
    return response.data
  },
}
