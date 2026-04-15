<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentPage: {
    type: Number,
    required: true,
  },
  totalPages: {
    type: Number,
    required: true,
  },
  hasNext: {
    type: Boolean,
    default: false,
  },
  hasPrevious: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['page-change'])

const pages = computed(() => {
  const range = []
  const start = Math.max(1, props.currentPage - 2)
  const end = Math.min(props.totalPages, props.currentPage + 2)

  for (let i = start; i <= end; i++) {
    range.push(i)
  }

  return range
})

function goToPage(page) {
  if (page >= 1 && page <= props.totalPages && page !== props.currentPage) {
    emit('page-change', page)
  }
}
</script>

<template>
  <nav v-if="totalPages > 1" class="flex items-center justify-center space-x-2">
    <button
      @click="goToPage(currentPage - 1)"
      :disabled="!hasPrevious"
      :class="[
        'px-3 py-2 rounded-md text-sm font-medium',
        hasPrevious
          ? 'text-gray-700 hover:bg-gray-100'
          : 'text-gray-400 cursor-not-allowed'
      ]"
    >
      Previous
    </button>

    <template v-if="pages[0] > 1">
      <button
        @click="goToPage(1)"
        class="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-100"
      >
        1
      </button>
      <span v-if="pages[0] > 2" class="text-gray-500">...</span>
    </template>

    <button
      v-for="page in pages"
      :key="page"
      @click="goToPage(page)"
      :class="[
        'px-3 py-2 rounded-md text-sm font-medium',
        page === currentPage
          ? 'bg-primary-600 text-white'
          : 'text-gray-700 hover:bg-gray-100'
      ]"
    >
      {{ page }}
    </button>

    <template v-if="pages[pages.length - 1] < totalPages">
      <span v-if="pages[pages.length - 1] < totalPages - 1" class="text-gray-500">...</span>
      <button
        @click="goToPage(totalPages)"
        class="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-100"
      >
        {{ totalPages }}
      </button>
    </template>

    <button
      @click="goToPage(currentPage + 1)"
      :disabled="!hasNext"
      :class="[
        'px-3 py-2 rounded-md text-sm font-medium',
        hasNext
          ? 'text-gray-700 hover:bg-gray-100'
          : 'text-gray-400 cursor-not-allowed'
      ]"
    >
      Next
    </button>
  </nav>
</template>
