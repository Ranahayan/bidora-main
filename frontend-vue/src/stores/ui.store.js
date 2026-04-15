import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUiStore = defineStore('ui', () => {
  const toasts = ref([])
  const isLoading = ref(false)
  const isSidebarOpen = ref(false)
  const modal = ref({
    isOpen: false,
    component: null,
    props: {},
  })

  let toastId = 0

  function showToast(message, type = 'info', duration = 5000) {
    const id = ++toastId
    toasts.value.push({ id, message, type })

    if (duration > 0) {
      setTimeout(() => {
        removeToast(id)
      }, duration)
    }

    return id
  }

  function removeToast(id) {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
  }

  function showSuccess(message, duration = 5000) {
    return showToast(message, 'success', duration)
  }

  function showError(message, duration = 5000) {
    return showToast(message, 'error', duration)
  }

  function showWarning(message, duration = 5000) {
    return showToast(message, 'warning', duration)
  }

  function showInfo(message, duration = 5000) {
    return showToast(message, 'info', duration)
  }

  function setLoading(value) {
    isLoading.value = value
  }

  function toggleSidebar() {
    isSidebarOpen.value = !isSidebarOpen.value
  }

  function openModal(component, props = {}) {
    modal.value = {
      isOpen: true,
      component,
      props,
    }
  }

  function closeModal() {
    modal.value = {
      isOpen: false,
      component: null,
      props: {},
    }
  }

  return {
    toasts,
    isLoading,
    isSidebarOpen,
    modal,
    showToast,
    removeToast,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    setLoading,
    toggleSidebar,
    openModal,
    closeModal,
  }
})
