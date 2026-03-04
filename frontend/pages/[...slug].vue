<script setup lang="ts">
useHead({ title: '404 - Page Not Found - Bidora' })
</script>

<template>
  <div class="min-h-[60vh] flex items-center justify-center">
    <div class="text-center">
      <h1 class="text-6xl font-bold text-gray-300 mb-4">404</h1>
      <h2 class="text-2xl font-bold text-gray-900 mb-2">Page Not Found</h2>
      <p class="text-gray-600 mb-6">The page you're looking for doesn't exist or has been moved.</p>
      <NuxtLink to="/" class="btn-primary">
        Go to Homepage
      </NuxtLink>
    </div>
  </div>
</template>
