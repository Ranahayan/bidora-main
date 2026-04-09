<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

const route = useRoute()
const { $api } = useNuxtApp()
const uiStore = useUiStore()

const applicationId = computed(() => route.params.id as string)
const application = ref<any>(null)
const isLoading = ref(true)
const isProcessing = ref(false)
const adminNotes = ref('')
const customCommission = ref<number | null>(null)

useHead({ title: 'Affiliate Details - Admin - Bidora' })

onMounted(async () => {
  await fetchApplication()
})

async function fetchApplication() {
  isLoading.value = true
  try {
    application.value = await $api(`/affiliates/admin/${applicationId.value}/`)
    adminNotes.value = application.value.admin_notes || ''
    customCommission.value = parseFloat(application.value.commission_rate)
  } catch (error) {
    console.error('Failed to fetch application:', error)
    uiStore.showError('Failed to load application')
  } finally {
    isLoading.value = false
  }
}

async function handleReview(action: 'approve' | 'reject') {
  isProcessing.value = true
  try {
    const body: any = {
      action,
      admin_notes: adminNotes.value,
    }
    if (action === 'approve' && customCommission.value) {
      body.commission_rate = customCommission.value
    }

    await $api(`/affiliates/admin/${applicationId.value}/review/`, {
      method: 'PATCH',
      body
    })
    uiStore.showSuccess(`Application ${action}d successfully!`)
    await fetchApplication()
  } catch (error: any) {
    uiStore.showError(error.data?.detail || `Failed to ${action} application`)
  } finally {
    isProcessing.value = false
  }
}

function getStatusClass(status: string) {
  return {
    pending: 'bg-yellow-100 text-yellow-800',
    approved: 'bg-green-100 text-green-800',
    rejected: 'bg-red-100 text-red-800',
  }[status] || 'bg-gray-100 text-gray-800'
}

function getTierClass(tier: string) {
  return {
    micro: 'bg-blue-100 text-blue-800',
    mid: 'bg-green-100 text-green-800',
    macro: 'bg-purple-100 text-purple-800',
    mega: 'bg-yellow-100 text-yellow-800',
  }[tier] || 'bg-gray-100 text-gray-800'
}

function formatFollowers(count: number): string {
  if (count >= 1000000) return `${(count / 1000000).toFixed(1)}M`
  if (count >= 1000) return `${(count / 1000).toFixed(1)}K`
  return count.toString()
}

function getSocialUrl(platform: string, handle: string): string {
  const urls: Record<string, string> = {
    instagram: `https://instagram.com/${handle}`,
    tiktok: `https://tiktok.com/@${handle}`,
  }
  return urls[platform] || handle
}
</script>

<template>
  <div>
    <div class="mb-6">
      <NuxtLink to="/admin/affiliates" class="text-primary-600 hover:text-primary-700">
        &larr; Back to Affiliates
      </NuxtLink>
    </div>

    <div v-if="isLoading" class="py-10">
      <LoadingSpinner size="lg" />
    </div>

    <div v-else-if="application" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Main Content -->
      <div class="lg:col-span-2 space-y-6">
        <!-- Header -->
        <div class="bg-white rounded-lg shadow p-6">
          <div class="flex justify-between items-start">
            <div>
              <h1 class="text-2xl font-bold">{{ application.full_name }}</h1>
              <p class="text-gray-500">{{ application.email }}</p>
            </div>
            <span :class="[getStatusClass(application.status), 'px-3 py-1 rounded-full text-sm font-medium']">
              {{ application.status_display }}
            </span>
          </div>

          <div class="mt-4 flex flex-wrap gap-4 text-sm">
            <div>
              <span class="text-gray-500">Phone:</span>
              <span class="ml-1">{{ application.phone }}</span>
            </div>
            <div>
              <span class="text-gray-500">Location:</span>
              <span class="ml-1">{{ application.city }}, {{ application.country }}</span>
            </div>
            <div>
              <span class="text-gray-500">Applied:</span>
              <span class="ml-1">{{ new Date(application.created_at).toLocaleDateString() }}</span>
            </div>
          </div>
        </div>

        <!-- Social Media -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4">Social Media Accounts</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- Instagram -->
            <div v-if="application.instagram_handle" class="flex items-center gap-3 p-3 bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg">
              <div class="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
                </svg>
              </div>
              <div class="flex-1">
                <a :href="getSocialUrl('instagram', application.instagram_handle)" target="_blank" class="font-medium text-gray-800 hover:text-primary-600">
                  @{{ application.instagram_handle }}
                </a>
                <div class="text-sm text-gray-500">{{ formatFollowers(application.instagram_followers) }} followers</div>
              </div>
            </div>

            <!-- TikTok -->
            <div v-if="application.tiktok_handle" class="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
              <div class="w-10 h-10 bg-black rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M19.59 6.69a4.83 4.83 0 01-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 01-5.2 1.74 2.89 2.89 0 012.31-4.64 2.93 2.93 0 01.88.13V9.4a6.84 6.84 0 00-1-.05A6.33 6.33 0 005 20.1a6.34 6.34 0 0010.86-4.43v-7a8.16 8.16 0 004.77 1.52v-3.4a4.85 4.85 0 01-1-.1z"/>
                </svg>
              </div>
              <div class="flex-1">
                <a :href="getSocialUrl('tiktok', application.tiktok_handle)" target="_blank" class="font-medium text-gray-800 hover:text-primary-600">
                  @{{ application.tiktok_handle }}
                </a>
                <div class="text-sm text-gray-500">{{ formatFollowers(application.tiktok_followers) }} followers</div>
              </div>
            </div>

            <!-- YouTube -->
            <div v-if="application.youtube_channel" class="flex items-center gap-3 p-3 bg-red-50 rounded-lg">
              <div class="w-10 h-10 bg-red-600 rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M23.498 6.186a3.016 3.016 0 00-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 00.502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 002.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 002.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/>
                </svg>
              </div>
              <div class="flex-1">
                <a :href="application.youtube_channel" target="_blank" class="font-medium text-gray-800 hover:text-primary-600">
                  YouTube Channel
                </a>
                <div class="text-sm text-gray-500">{{ formatFollowers(application.youtube_subscribers) }} subscribers</div>
              </div>
            </div>

            <!-- Facebook -->
            <div v-if="application.facebook_page" class="flex items-center gap-3 p-3 bg-blue-50 rounded-lg">
              <div class="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
                </svg>
              </div>
              <div class="flex-1">
                <a :href="application.facebook_page" target="_blank" class="font-medium text-gray-800 hover:text-primary-600">
                  Facebook Page
                </a>
                <div class="text-sm text-gray-500">{{ formatFollowers(application.facebook_followers) }} followers</div>
              </div>
            </div>
          </div>

          <div class="mt-4 pt-4 border-t">
            <div class="flex items-center gap-4">
              <div>
                <span class="text-gray-500">Total Followers:</span>
                <span class="ml-2 font-bold text-lg">{{ formatFollowers(application.total_followers) }}</span>
              </div>
              <div>
                <span class="text-gray-500">Primary Platform:</span>
                <span class="ml-2 font-medium capitalize">{{ application.primary_platform || 'N/A' }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Application Details -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4">Application Details</h2>

          <div class="space-y-4">
            <div>
              <h3 class="font-medium text-gray-700">Content Niche</h3>
              <p class="mt-1 text-gray-600">{{ application.niche_display }}</p>
            </div>

            <div>
              <h3 class="font-medium text-gray-700">Why they want to join</h3>
              <p class="mt-1 text-gray-600 whitespace-pre-wrap">{{ application.why_join }}</p>
            </div>

            <div>
              <h3 class="font-medium text-gray-700">Promotion Plan</h3>
              <p class="mt-1 text-gray-600 whitespace-pre-wrap">{{ application.promotion_plan }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Sidebar -->
      <div class="space-y-6">
        <!-- Tier & Commission -->
        <div class="bg-white rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4">Tier & Commission</h2>

          <div class="space-y-4">
            <div>
              <span class="text-gray-500">Follower Tier:</span>
              <span v-if="application.follower_tier" :class="[getTierClass(application.follower_tier), 'ml-2 px-2 py-1 rounded-full text-sm font-medium']">
                {{ application.tier_display }}
              </span>
              <span v-else class="ml-2 text-gray-400">Not determined</span>
            </div>

            <div>
              <span class="text-gray-500">Recommended Commission:</span>
              <span class="ml-2 font-bold text-primary-600">{{ application.recommended_commission }}%</span>
            </div>

            <div>
              <span class="text-gray-500">Current Commission:</span>
              <span class="ml-2 font-bold">{{ application.commission_rate }}%</span>
            </div>
          </div>
        </div>

        <!-- Referral Code (if approved) -->
        <div v-if="application.referral_code" class="bg-green-50 rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4 text-green-800">Referral Code</h2>
          <div class="bg-white rounded-lg p-4 text-center">
            <div class="text-2xl font-mono font-bold text-primary-600">{{ application.referral_code.code }}</div>
            <div class="text-sm text-gray-500 mt-2">
              {{ application.referral_code.discount_value }}% discount
            </div>
            <div class="text-sm text-gray-500">
              Used {{ application.referral_code.usage_count }} times
            </div>
          </div>
        </div>

        <!-- Review Actions -->
        <div v-if="application.status === 'pending'" class="bg-white rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4">Review Application</h2>

          <div class="space-y-4">
            <div>
              <label class="label">Custom Commission Rate (%)</label>
              <input
                v-model.number="customCommission"
                type="number"
                min="1"
                max="50"
                step="0.5"
                class="input"
                placeholder="Leave blank to use recommended"
              >
              <p class="text-xs text-gray-500 mt-1">Recommended: {{ application.recommended_commission }}%</p>
            </div>

            <div>
              <label class="label">Admin Notes</label>
              <textarea
                v-model="adminNotes"
                rows="3"
                class="input"
                placeholder="Add notes about this application..."
              ></textarea>
            </div>

            <div class="flex gap-3">
              <button
                @click="handleReview('approve')"
                :disabled="isProcessing"
                class="flex-1 bg-green-600 hover:bg-green-700 text-white py-2 px-4 rounded-lg font-medium disabled:opacity-50"
              >
                Approve
              </button>
              <button
                @click="handleReview('reject')"
                :disabled="isProcessing"
                class="flex-1 bg-red-600 hover:bg-red-700 text-white py-2 px-4 rounded-lg font-medium disabled:opacity-50"
              >
                Reject
              </button>
            </div>
          </div>
        </div>

        <!-- Review Info (if already reviewed) -->
        <div v-else class="bg-white rounded-lg shadow p-6">
          <h2 class="text-lg font-bold mb-4">Review Info</h2>
          <div class="space-y-2 text-sm">
            <div>
              <span class="text-gray-500">Reviewed by:</span>
              <span class="ml-2">{{ application.reviewed_by_name || 'N/A' }}</span>
            </div>
            <div>
              <span class="text-gray-500">Reviewed at:</span>
              <span class="ml-2">{{ application.reviewed_at ? new Date(application.reviewed_at).toLocaleString() : 'N/A' }}</span>
            </div>
            <div v-if="application.admin_notes">
              <span class="text-gray-500">Notes:</span>
              <p class="mt-1 text-gray-600">{{ application.admin_notes }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
