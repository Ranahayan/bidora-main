import api from './api'

export const ordersService = {
  async getOrders(params = {}) {
    const response = await api.get('/orders/', { params })
    return response.data
  },

  async getOrder(id) {
    const response = await api.get(`/orders/${id}/`)
    return response.data
  },

  async createOrder(data) {
    const response = await api.post('/orders/', data)
    return response.data
  },

  async payOrder(id) {
    const response = await api.post(`/orders/${id}/pay/`)
    return response.data
  },

  async cancelOrder(id) {
    const response = await api.post(`/orders/${id}/cancel/`)
    return response.data
  },

  // Admin methods
  async getAllOrders(params = {}) {
    const response = await api.get('/admin/orders/', { params })
    return response.data
  },

  async getAdminOrder(id) {
    const response = await api.get(`/admin/orders/${id}/`)
    return response.data
  },

  async updateOrderStatus(id, status) {
    const response = await api.patch(`/admin/orders/${id}/status/`, { status })
    return response.data
  },

  async refundOrder(id) {
    const response = await api.post(`/admin/orders/${id}/refund/`)
    return response.data
  },
}
