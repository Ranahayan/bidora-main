import api from './api'

export const authService = {
  async login(email, password) {
    const response = await api.post('/auth/login/', { email, password })
    return response.data
  },

  async register(data) {
    const response = await api.post('/auth/register/', data)
    return response.data
  },

  async logout(refreshToken) {
    await api.post('/auth/logout/', { refresh: refreshToken })
  },

  async getMe() {
    const response = await api.get('/auth/me/')
    return response.data
  },

  async updateProfile(data) {
    const response = await api.patch('/auth/me/', data)
    return response.data
  },

  async changePassword(data) {
    const response = await api.post('/auth/password/change/', data)
    return response.data
  },

  async requestPasswordReset(email) {
    const response = await api.post('/auth/password/reset/', { email })
    return response.data
  },

  async confirmPasswordReset(data) {
    const response = await api.post('/auth/password/reset/confirm/', data)
    return response.data
  },

  // Addresses
  async getAddresses() {
    const response = await api.get('/auth/addresses/')
    return response.data
  },

  async createAddress(data) {
    const response = await api.post('/auth/addresses/', data)
    return response.data
  },

  async updateAddress(id, data) {
    const response = await api.patch(`/auth/addresses/${id}/`, data)
    return response.data
  },

  async deleteAddress(id) {
    await api.delete(`/auth/addresses/${id}/`)
  },
}
