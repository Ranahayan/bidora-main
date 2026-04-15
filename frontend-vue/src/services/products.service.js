import api from './api'

export const productsService = {
  async getProducts(params = {}) {
    const response = await api.get('/products/', { params })
    return response.data
  },

  async getProduct(id) {
    const response = await api.get(`/products/${id}/`)
    return response.data
  },

  async getPremiumProducts(params = {}) {
    const response = await api.get('/products/premium/', { params })
    return response.data
  },

  async getBiddingProducts(params = {}) {
    const response = await api.get('/products/bidding/', { params })
    return response.data
  },

  // Admin methods
  async createProduct(data) {
    const response = await api.post('/products/', data)
    return response.data
  },

  async updateProduct(id, data) {
    const response = await api.patch(`/products/${id}/`, data)
    return response.data
  },

  async deleteProduct(id) {
    await api.delete(`/products/${id}/`)
  },

  async uploadImage(productId, formData) {
    const response = await api.post(`/products/${productId}/images/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },

  async deleteImage(productId, imageId) {
    await api.delete(`/products/${productId}/images/${imageId}/`)
  },

  async updateInventory(productId, data) {
    const response = await api.patch(`/products/${productId}/inventory/`, data)
    return response.data
  },

  async addTag(productId, tagId) {
    const response = await api.post(`/products/${productId}/tags/`, { tag_id: tagId })
    return response.data
  },

  async removeTag(productId, tagId) {
    await api.delete(`/products/${productId}/tags/${tagId}/`)
  },
}
