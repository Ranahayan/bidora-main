<script setup lang="ts">
const props = defineProps<{
  endTime: string
}>()

const timeRemaining = ref({
  days: 0,
  hours: 0,
  minutes: 0,
  seconds: 0
})

const isExpired = ref(false)

let timer: ReturnType<typeof setInterval> | null = null

function updateCountdown() {
  const now = new Date().getTime()
  const end = new Date(props.endTime).getTime()
  const diff = end - now

  if (diff <= 0) {
    isExpired.value = true
    timeRemaining.value = { days: 0, hours: 0, minutes: 0, seconds: 0 }
    if (timer) {
      clearInterval(timer)
    }
    return
  }

  timeRemaining.value = {
    days: Math.floor(diff / (1000 * 60 * 60 * 24)),
    hours: Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60)),
    minutes: Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60)),
    seconds: Math.floor((diff % (1000 * 60)) / 1000)
  }
}

onMounted(() => {
  updateCountdown()
  timer = setInterval(updateCountdown, 1000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})

function padZero(num: number): string {
  return num.toString().padStart(2, '0')
}
</script>

<template>
  <div v-if="isExpired" class="text-center">
    <span class="text-xl font-bold text-red-600">Expired</span>
  </div>
  <div v-else class="flex justify-center gap-3">
    <div class="text-center" v-if="timeRemaining.days > 0">
      <div class="bg-gray-100 rounded-lg px-3 py-2">
        <span class="text-2xl font-bold text-gray-800">{{ padZero(timeRemaining.days) }}</span>
      </div>
      <span class="text-xs text-gray-500 mt-1 block">Days</span>
    </div>
    <div class="text-center">
      <div class="bg-gray-100 rounded-lg px-3 py-2">
        <span class="text-2xl font-bold text-gray-800">{{ padZero(timeRemaining.hours) }}</span>
      </div>
      <span class="text-xs text-gray-500 mt-1 block">Hours</span>
    </div>
    <div class="text-center">
      <div class="bg-gray-100 rounded-lg px-3 py-2">
        <span class="text-2xl font-bold text-gray-800">{{ padZero(timeRemaining.minutes) }}</span>
      </div>
      <span class="text-xs text-gray-500 mt-1 block">Min</span>
    </div>
    <div class="text-center">
      <div class="bg-gray-100 rounded-lg px-3 py-2">
        <span class="text-2xl font-bold text-gray-800">{{ padZero(timeRemaining.seconds) }}</span>
      </div>
      <span class="text-xs text-gray-500 mt-1 block">Sec</span>
    </div>
  </div>
</template>
