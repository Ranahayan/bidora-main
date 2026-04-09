<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const codes = ref<any[]>([])
const persons = ref<any[]>([])
const isLoading = ref(true)
const showForm = ref(false)
const form = ref({ code: '', referral_person: null as number | null, discount_type: 'percentage', discount_value: '10', is_active: true })

useHead({ title: 'Referral Codes - Admin - Bidora' })

onMounted(async () => {
  const [codesData, personsData] = await Promise.all([
    $api('/admin/referral-codes/'),
    $api('/admin/referral-persons/'),
  ])
  codes.value = codesData.results || codesData
  persons.value = personsData.results || personsData
  isLoading.value = false
})

async function handleSubmit() {
  try {
    await $api('/admin/referral-codes/', { method: 'POST', body: form.value })
    uiStore.showSuccess('Referral code created!')
    showForm.value = false
    const data = await $api('/admin/referral-codes/')
    codes.value = data.results || data
  } catch (error) {
    uiStore.showError('Failed to create code')
  }
}

async function toggleCode(code: any) {
  try {
    const newStatus = code.status === 'active' ? 'inactive' : 'active'
    await $api(`/admin/referral-codes/${code.id}/`, { method: 'PATCH', body: { status: newStatus } })
    code.status = newStatus
    uiStore.showSuccess('Code updated!')
  } catch (error) {
    uiStore.showError('Failed to update')
  }
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Referral Codes</h1>
      <button @click="showForm = true" class="btn-primary">Add Code</button>
    </div>

    <!-- Add Form Modal -->
    <div v-if="showForm" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-xl p-6 w-full max-w-md m-4">
        <h2 class="text-xl font-bold mb-4">Add Referral Code</h2>
        <form @submit.prevent="handleSubmit" class="space-y-4">
          <div><label class="label">Code</label><input v-model="form.code" required class="input" placeholder="e.g., SAVE10"></div>
          <div>
            <label class="label">Referral Person</label>
            <select v-model="form.referral_person" class="input">
              <option :value="null">Select person</option>
              <option v-for="p in persons" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">Discount Type</label>
              <select v-model="form.discount_type" class="input">
                <option value="percentage">Percentage</option>
                <option value="fixed">Fixed Amount</option>
              </select>
            </div>
            <div><label class="label">Value</label><input v-model="form.discount_value" type="number" step="0.01" class="input"></div>
          </div>
          <div class="flex gap-2">
            <button type="submit" class="btn-primary flex-1">Create</button>
            <button type="button" @click="showForm = false" class="btn-secondary flex-1">Cancel</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="isLoading" class="py-10"><LoadingSpinner size="lg" /></div>
    <div v-else class="bg-white rounded-lg shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Code</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Discount</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Full Name</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Uses</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="code in codes" :key="code.id">
            <td class="px-6 py-4 font-medium font-mono">{{ code.code }}</td>
            <td class="px-6 py-4">{{ code.discount_type === 'percentage' ? `${code.discount_value}%` : `$${code.discount_value}` }}</td>
            <td class="px-6 py-4 text-gray-500">{{ code.referral_person_name || '-' }}</td>
            <td class="px-6 py-4">{{ code.usage_count || 0 }}</td>
            <td class="px-6 py-4"><span :class="code.status === 'active' ? 'badge-success' : 'badge-danger'">{{ code.status === 'active' ? 'Active' : 'Inactive' }}</span></td>
            <td class="px-6 py-4 text-right">
              <button @click="toggleCode(code)" :class="code.status === 'active' ? 'text-red-600' : 'text-green-600'">
                {{ code.status === 'active' ? 'Deactivate' : 'Activate' }}
              </button>
            </td>
          </tr>
          <tr v-if="codes.length === 0"><td colspan="6" class="px-6 py-10 text-center text-gray-500">No referral codes</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
