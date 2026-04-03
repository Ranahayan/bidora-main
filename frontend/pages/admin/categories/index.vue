<script setup lang="ts">
definePageMeta({
  layout: 'admin',
  middleware: 'admin',
})

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const categories = ref<any[]>([])
const isLoading = ref(true)

useHead({
  title: 'Categories - Admin - Bidora',
})

onMounted(async () => {
  await fetchCategories()
})

async function fetchCategories() {
  try {
    const data = await $api('/categories/')
    categories.value = data.results || data
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  } finally {
    isLoading.value = false
  }
}

async function deleteCategory(id: string) {
  if (!confirm('Are you sure you want to delete this category?')) return

  try {
    await $api(`/categories/${id}/`, { method: 'DELETE' })
    uiStore.showSuccess('Category deleted!')
    await fetchCategories()
  } catch (error) {
    uiStore.showError('Failed to delete category')
  }
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Categories</h1>
      <NuxtLink to="/admin/categories/new" class="btn-primary">
        Add Category
      </NuxtLink>
    </div>

    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Slug</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Products</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-for="category in categories" :key="category.id">
            <td class="px-6 py-4 whitespace-nowrap">
              <span class="font-medium text-gray-900">{{ category.name }}</span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-gray-500">
              {{ category.slug }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-gray-500">
              {{ category.product_count || 0 }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-right">
              <NuxtLink
                :to="`/admin/categories/${category.id}`"
                class="text-primary-600 hover:text-primary-700 mr-4"
              >
                Edit
              </NuxtLink>
              <button
                @click="deleteCategory(category.id)"
                class="text-red-600 hover:text-red-700"
              >
                Delete
              </button>
            </td>
          </tr>
          <tr v-if="categories.length === 0">
            <td colspan="4" class="px-6 py-10 text-center text-gray-500">
              No categories found
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
