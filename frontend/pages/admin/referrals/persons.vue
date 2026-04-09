<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const { $api } = useNuxtApp()
const uiStore = useUiStore()

const persons = ref<any[]>([])
const isLoading = ref(true)
const showForm = ref(false)
const form = ref({ name: '', email: '', phone: '', commission_rate: '10' })

useHead({ title: 'Referral Persons - Admin - Bidora' })

onMounted(fetchPersons)

async function fetchPersons() {
  const data = await $api('/admin/referral-persons/')
  persons.value = data.results || data
  isLoading.value = false
}

async function handleSubmit() {
  try {
    await $api('/admin/referral-persons/', { method: 'POST', body: form.value })
    uiStore.showSuccess('Referral person created!')
    showForm.value = false
    form.value = { name: '', email: '', phone: '', commission_rate: '10' }
    await fetchPersons()
  } catch (error) {
    uiStore.showError('Failed to create referral person')
  }
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold">Referral Persons</h1>
      <button @click="showForm = true" class="btn-primary">Add Person</button>
    </div>

    <!-- Add Form Modal -->
    <div v-if="showForm" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-xl p-6 w-full max-w-md m-4">
        <h2 class="text-xl font-bold mb-4">Add Referral Person</h2>
        <form @submit.prevent="handleSubmit" class="space-y-4">
          <div><label class="label">Name</label><input v-model="form.name" required class="input"></div>
          <div><label class="label">Email</label><input v-model="form.email" type="email" required class="input"></div>
          <div><label class="label">Phone</label><input v-model="form.phone" class="input"></div>
          <div><label class="label">Commission Rate (%)</label><input v-model="form.commission_rate" type="number" step="0.01" class="input"></div>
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
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Commission</th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total Referrals</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="person in persons" :key="person.id">
            <td class="px-6 py-4 font-medium">{{ person.name }}</td>
            <td class="px-6 py-4 text-gray-500">{{ person.email }}</td>
            <td class="px-6 py-4">{{ person.commission_rate }}%</td>
            <td class="px-6 py-4">{{ person.total_referrals || 0 }}</td>
          </tr>
          <tr v-if="persons.length === 0"><td colspan="4" class="px-6 py-10 text-center text-gray-500">No referral persons</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
