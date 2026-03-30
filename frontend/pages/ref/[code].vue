<script setup lang="ts">
const route = useRoute()
const cartStore = useCartStore()
const uiStore = useUiStore()

const code = computed(() => route.params.code as string)

useHead({ title: 'Referral - Bidora' })

onMounted(async () => {
  if (code.value) {
    const result = await cartStore.applyReferralCode(code.value)
    if (result.success) {
      uiStore.showSuccess(`Referral code "${code.value}" applied! You'll get a discount on your next order.`)
    }
    navigateTo('/')
  }
})
</script>

<template>
  <div class="min-h-screen flex items-center justify-center">
    <div class="text-center">
      <LoadingSpinner size="lg" />
      <p class="mt-4 text-gray-600">Applying referral code...</p>
    </div>
  </div>
</template>
