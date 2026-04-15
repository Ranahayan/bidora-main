import api from './api'

export const categoriesService = {
  async getCategories(params = {}) {
    const response = await api.get('/categories/', { params })
    return response.data
  },

  async getCategory(id) {
    const response = await api.get(`/categories/${id}/`)
    return response.data
  },

  async getCategorySubcategories(categoryId) {
    const response = await api.get(`/categories/${categoryId}/subcategories/`)
    return response.data
  },

  async createCategory(data) {
    const response = await api.post('/categories/', data)
    return response.data
  },

  async updateCategory(id, data) {
    const response = await api.patch(`/categories/${id}/`, data)
    return response.data
  },

  async deleteCategory(id) {
    await api.delete(`/categories/${id}/`)
  },

  // Subcategories
  async getSubcategories(params = {}) {
    const response = await api.get('/subcategories/', { params })
    return response.data
  },

  async getSubcategory(id) {
    const response = await api.get(`/subcategories/${id}/`)
    return response.data
  },

  async createSubcategory(data) {
    const response = await api.post('/subcategories/', data)
    return response.data
  },

  async updateSubcategory(id, data) {
    const response = await api.patch(`/subcategories/${id}/`, data)
    return response.data
  },

  async deleteSubcategory(id) {
    await api.delete(`/subcategories/${id}/`)
  },
}
