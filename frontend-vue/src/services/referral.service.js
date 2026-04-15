import api from './api'

export const referralService = {
  async validateCode(code) {
    const response = await api.get(`/referral/validate/${code}/`)
    return response.data
  },

  async applyCode(code) {
    const response = await api.post('/referral/apply/', { code })
    return response.data
  },

  // Admin methods
  async getReferralPersons(params = {}) {
    const response = await api.get('/admin/referral-persons/', { params })
    return response.data
  },

  async getReferralPerson(id) {
    const response = await api.get(`/admin/referral-persons/${id}/`)
    return response.data
  },

  async createReferralPerson(data) {
    const response = await api.post('/admin/referral-persons/', data)
    return response.data
  },

  async updateReferralPerson(id, data) {
    const response = await api.patch(`/admin/referral-persons/${id}/`, data)
    return response.data
  },

  async deleteReferralPerson(id) {
    await api.delete(`/admin/referral-persons/${id}/`)
  },

  async getReferralPersonStats(id) {
    const response = await api.get(`/admin/referral-persons/${id}/stats/`)
    return response.data
  },

  // Referral codes
  async getReferralCodes(params = {}) {
    const response = await api.get('/admin/referral-codes/', { params })
    return response.data
  },

  async getReferralCode(id) {
    const response = await api.get(`/admin/referral-codes/${id}/`)
    return response.data
  },

  async createReferralCode(data) {
    const response = await api.post('/admin/referral-codes/', data)
    return response.data
  },

  async updateReferralCode(id, data) {
    const response = await api.patch(`/admin/referral-codes/${id}/`, data)
    return response.data
  },

  async deleteReferralCode(id) {
    await api.delete(`/admin/referral-codes/${id}/`)
  },

  async getReferralCodeUsage(id) {
    const response = await api.get(`/admin/referral-codes/${id}/usage/`)
    return response.data
  },
}
