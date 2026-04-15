<script setup>
import { RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth.store'
import { onMounted } from 'vue'
import Toast from '@/components/common/Toast.vue'

const authStore = useAuthStore()

onMounted(() => {
  authStore.initializeAuth()
})
</script>

<template>
  <RouterView />
  <Toast />
</template>
