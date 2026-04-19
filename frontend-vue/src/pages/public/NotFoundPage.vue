<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <div class="min-h-screen bg-gray-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
    <div class="text-center">
      <h1 class="text-9xl font-bold text-gray-200">404</h1>
      <h2 class="mt-4 text-3xl font-bold text-gray-900">Page Not Found</h2>
      <p class="mt-2 text-gray-600">Sorry, we couldn't find the page you're looking for.</p>
      <div class="mt-8">
        <RouterLink to="/" class="btn-primary">
          Go Back Home
        </RouterLink>
      </div>
    </div>
  </div>
</template>
