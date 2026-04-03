<script setup lang="ts">
definePageMeta({
  layout: 'admin',
  middleware: 'admin',
})

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const categoryId = computed(() => route.params.id as string)
const isLoading = ref(true)
const isSaving = ref(false)
const form = ref({
  name: '',
  description: '',
  parent: null as number | null,
})
const categories = ref<any[]>([])

useHead({
  title: 'Edit Category - Admin - Bidora',
})

onMounted(async () => {
  try {
    const [category, cats] = await Promise.all([
      $api(`/categories/${categoryId.value}/`),
      $api('/categories/'),
    ])
    form.value = {
      name: category.name,
      description: category.description || '',
      parent: category.parent,
    }
    categories.value = (cats.results || cats).filter((c: any) => c.id !== Number(categoryId.value))
  } catch (error) {
    console.error('Failed to fetch category:', error)
  } finally {
    isLoading.value = false
  }
})

async function handleSubmit() {
  isSaving.value = true
  try {
    await $api(`/categories/${categoryId.value}/`, {
      method: 'PATCH',
      body: form.value,
    })
    uiStore.showSuccess('Category updated!')
    navigateTo('/admin/categories')
  } catch (error: any) {
    uiStore.showError(error.data?.detail || 'Failed to update category')
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/categories" class="text-primary-600 hover:text-primary-700">
        &larr; Back to Categories
      </NuxtLink>
      <h1 class="text-2xl font-bold mt-2">Edit Category</h1>
    </div>

    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else class="bg-white rounded-lg shadow p-6 max-w-2xl">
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
          <button type="submit" :disabled="isSaving" class="btn-primary">
            {{ isSaving ? 'Saving...' : 'Save Changes' }}
          </button>
          <NuxtLink to="/admin/categories" class="btn-secondary">
            Cancel
          </NuxtLink>
        </div>
      </form>
    </div>
  </div>
</template>
