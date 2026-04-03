<script setup lang="ts">
definePageMeta({
  layout: 'admin',
  middleware: 'admin',
})

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const isLoading = ref(false)
const form = ref({
  name: '',
  description: '',
  parent: null as number | null,
})
const categories = ref<any[]>([])

useHead({
  title: 'New Category - Admin - Bidora',
})

onMounted(async () => {
  try {
    const data = await $api('/categories/')
    categories.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
})

async function handleSubmit() {
  isLoading.value = true
  try {
    await $api('/categories/', {
      method: 'POST',
      body: form.value,
    })
    uiStore.showSuccess('Category created!')
    navigateTo('/admin/categories')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to create category')
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/categories" class="text-primary-600 hover:text-primary-700">
        &larr; Back to Categories
      </NuxtLink>
      <h1 class="text-2xl font-bold mt-2">New Category</h1>
    </div>

    <div class="bg-white rounded-lg shadow p-6 max-w-2xl">
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div>
          <label class="label">Category Name</label>
          <input v-model="form.name" type="text" required class="input">
        </div>

        <div>
          <label class="label">Description</label>
          <textarea v-model="form.description" rows="3" class="input"></textarea>
        </div>

        <div>
          <label class="label">Parent Category (optional)</label>
          <select v-model="form.parent" class="input">
            <option :value="null">None (Top Level)</option>
            <option v-for="category in categories" :key="category.id" :value="category.id">
              {{ category.name }}
            </option>
          </select>
        </div>

        <div class="flex gap-4">
          <button type="submit" :disabled="isLoading" class="btn-primary">
            {{ isLoading ? 'Creating...' : 'Create Category' }}
          </button>
          <NuxtLink to="/admin/categories" class="btn-secondary">
            Cancel
          </NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
