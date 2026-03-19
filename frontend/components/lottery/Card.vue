<script setup lang="ts">
const config = useRuntimeConfig()

const props = defineProps<{
  lottery: {
    id: string
    title: string
    product_name: string
    product_image: string | null
    ticket_price: string
    total_tickets_sold: number
    total_participants: number
    max_tickets: number | null
    tickets_available: number | null
    show_stats: boolean
    end_time: string
    status: string
    status_display: string
    is_active: boolean
    is_ended: boolean
    time_remaining_seconds: number
  }
}>()

const imageUrl = computed(() => {
  if (!props.lottery.product_image) return null
  // If already a full URL, use as-is
  if (props.lottery.product_image.startsWith('http')) return props.lottery.product_image
  // Prepend backend base URL
  const baseUrl = config.public.apiUrl?.replace('/api/v1', '') || 'http://localhost:8000'
  return `${baseUrl}${props.lottery.product_image}`
})

function getStatusClass(status: string) {
  return {
    active: 'bg-green-100 text-green-800',
    completed: 'bg-gray-100 text-gray-800',
    cancelled: 'bg-red-100 text-red-800',
  }[status] || 'bg-gray-100 text-gray-800'
}
</script>

<template>
  <NuxtLink
    :to="`/lottery/${lottery.id}`"
    class="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow duration-300 block"
  >
    <!-- Product Image -->
    <div class="h-48 bg-gray-100 relative">
      <img
        v-if="imageUrl"
        :src="imageUrl"
        :alt="lottery.title"
        class="w-full h-full object-cover"
      >
      <div v-else class="w-full h-full flex items-center justify-center">
        <svg class="w-16 h-16 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
      </div>
      
      <!-- Status Badge -->
      <span
        :class="[getStatusClass(lottery.status), 'absolute top-3 right-3 px-2 py-1 rounded-full text-xs font-medium']"
      >
        {{ lottery.status_display }}
      </span>
    </div>

    <!-- Content -->
    <div class="p-5">
      <h3 class="text-lg font-bold text-gray-900 mb-1 line-clamp-1">{{ lottery.title }}</h3>
      <p class="text-sm text-gray-500 mb-4">{{ lottery.product_name }}</p>

      <!-- Countdown Timer -->
      <div v-if="lottery.is_active" class="mb-4">
        <LotteryTimer :end-time="lottery.end_time" />
      </div>
      <div v-else-if="lottery.status === 'completed'" class="mb-4 text-center">
        <span class="text-gray-500 text-sm">Draw completed</span>
      </div>

      <!-- Stats -->
      <div class="grid grid-cols-2 gap-4 mb-4">
        <div class="text-center p-2 bg-gray-50 rounded-lg">
          <div class="text-lg font-bold text-primary-600">Rs. {{ lottery.ticket_price }}</div>
          <div class="text-xs text-gray-500">Per Ticket</div>
        </div>
        <div v-if="lottery.show_stats" class="text-center p-2 bg-gray-50 rounded-lg">
          <div class="text-lg font-bold text-gray-800">{{ lottery.total_tickets_sold }}</div>
          <div class="text-xs text-gray-500">Tickets Sold</div>
        </div>
      </div>

      <!-- Availability -->
      <div v-if="lottery.show_stats && lottery.max_tickets" class="mb-3">
        <div class="flex justify-between text-xs text-gray-500 mb-1">
          <span>Tickets Sold</span>
          <span>{{ lottery.total_tickets_sold }} / {{ lottery.max_tickets }}</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2">
          <div
            class="bg-primary-600 h-2 rounded-full"
            :style="{ width: `${(lottery.total_tickets_sold / lottery.max_tickets) * 100}%` }"
          ></div>
        </div>
      </div>

      <!-- Participants -->
      <div class="flex items-center justify-between text-sm text-gray-500">
        <span v-if="lottery.show_stats">{{ lottery.total_participants }} participant(s)</span>
        <span v-else></span>
        <span v-if="lottery.is_active" class="text-primary-600 font-medium">Buy Tickets →</span>
        <span v-else class="text-gray-400">View Details →</span>
      </div>
    </div>
  </NuxtLink>
</template>
