<script setup lang="ts">
// Components are auto-imported in Nuxt
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <AppHeader />
    <main class="flex-1">
      <slot />
    </main>
    <AppFooter />
    <Toast />
  </div>
</template>
