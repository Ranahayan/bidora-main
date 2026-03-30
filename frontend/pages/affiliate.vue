<script setup lang="ts">
const { $api } = useNuxtApp()
const uiStore = useUiStore()

// Tab state: 'apply' or 'status'
const activeTab = ref('apply')

// Application form state
const isLoading = ref(false)
const isSubmitted = ref(false)
const submittedEmail = ref('')

// Status check state
const isCheckingStatus = ref(false)
const statusEmail = ref('')
const applicationStatus = ref<any>(null)

// Get site URL for referral links
const siteUrl = computed(() => {
  if (process.client) {
    return window.location.origin
  }
  return ''
})

// Debug: watch applicationStatus changes
watch(applicationStatus, (newVal) => {
  console.log('applicationStatus changed:', newVal)
}, { deep: true })

const form = ref({
  full_name: '',
  email: '',
  phone: '',
  city: '',
  country: 'Pakistan',
  instagram_handle: '',
  instagram_followers: 0,
  tiktok_handle: '',
  tiktok_followers: 0,
  youtube_channel: '',
  youtube_subscribers: 0,
  facebook_page: '',
  facebook_followers: 0,
  niche: 'lifestyle',
  why_join: '',
  promotion_plan: '',
})

const niches = [
  { value: 'fashion', label: 'Fashion' },
  { value: 'lifestyle', label: 'Lifestyle' },
  { value: 'beauty', label: 'Beauty' },
  { value: 'tech', label: 'Tech' },
  { value: 'food', label: 'Food' },
  { value: 'travel', label: 'Travel' },
  { value: 'fitness', label: 'Fitness' },
  { value: 'other', label: 'Other' },
]

const commissionTiers = [
  { tier: 'Micro', followers: '1K - 10K', commission: '5%', color: 'bg-blue-100 text-blue-800' },
  { tier: 'Mid-Tier', followers: '10K - 100K', commission: '7%', color: 'bg-green-100 text-green-800' },
  { tier: 'Macro', followers: '100K - 500K', commission: '10%', color: 'bg-purple-100 text-purple-800' },
  { tier: 'Mega', followers: '500K+', commission: '12%', color: 'bg-yellow-100 text-yellow-800' },
]

useHead({
  title: 'Become an Affiliate - Bidora',
})

async function handleSubmit() {
  isLoading.value = true
  try {
    await $api('/affiliates/apply/', {
      method: 'POST',
      body: form.value,
    })
    isSubmitted.value = true
    submittedEmail.value = form.value.email
    uiStore.showSuccess('Application submitted successfully!')
  } catch (error: any) {
    const message = error.data?.detail
      || error.data?.email?.[0]
      || error.data?.non_field_errors?.[0]
      || 'Failed to submit application'
    uiStore.showError(message)
  } finally {
    isLoading.value = false
  }
}

async function checkStatus() {
  if (!statusEmail.value) {
    uiStore.showError('Please enter your email address')
    return
  }

  isCheckingStatus.value = true
  applicationStatus.value = null
  console.log('Checking status for:', statusEmail.value)
  try {
    const data = await $api('/affiliates/status/', {
      method: 'POST',
      body: { email: statusEmail.value }
    })
    console.log('Status response:', data)
    // Force reactivity by creating a new object
    applicationStatus.value = { ...data }
    await nextTick()
    console.log('applicationStatus after nextTick:', applicationStatus.value)
    console.log('applicationStatus.status:', applicationStatus.value?.status)
  } catch (error: any) {
    console.error('Status check error:', error)
    const statusCode = error?.response?.status || error?.statusCode || error?.status
    const errorDetail = error?.data?.detail || error?.response?._data?.detail || error?.message

    if (statusCode === 404) {
      uiStore.showError('No application found with this email address')
    } else {
      uiStore.showError(errorDetail || 'Failed to check status')
    }
  } finally {
    console.log('Check status complete')
    isCheckingStatus.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Hero Section -->
    <div class="bg-gradient-to-r from-primary-600 to-primary-800 text-white py-16">
      <div class="max-w-4xl mx-auto px-4 text-center">
        <h1 class="text-4xl md:text-5xl font-bold mb-4">Join Our Affiliate Program</h1>
        <p class="text-xl text-primary-100 mb-8">
          Partner with Bidora and earn commissions by promoting our premium products to your audience.
        </p>
        <div class="flex flex-wrap justify-center gap-4">
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">Up to 12%</div>
            <div class="text-sm text-primary-200">Commission Rate</div>
          </div>
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">Instant</div>
            <div class="text-sm text-primary-200">Tracking</div>
          </div>
          <div class="bg-white/10 backdrop-blur px-6 py-3 rounded-lg">
            <div class="text-2xl font-bold">Monthly</div>
            <div class="text-sm text-primary-200">Payouts</div>
          </div>
        </div>
      </div>
    </div>

    <div class="max-w-6xl mx-auto px-4 py-12">
      <!-- Tab Navigation -->
      <div class="flex justify-center mb-8">
        <div class="bg-white rounded-lg shadow p-1 inline-flex">
          <button
            @click="activeTab = 'apply'"
            :class="[
              'px-6 py-2 rounded-md font-medium transition-colors',
              activeTab === 'apply' ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            ]"
          >
            Apply Now
          </button>
          <button
            @click="activeTab = 'status'"
            :class="[
              'px-6 py-2 rounded-md font-medium transition-colors',
              activeTab === 'status' ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            ]"
          >
            Check Status
          </button>
        </div>
      </div>

      <!-- Check Status Tab -->
      <div v-if="activeTab === 'status'" class="max-w-xl mx-auto">
        <div class="bg-white rounded-lg shadow p-8">
          <h2 class="text-2xl font-bold mb-2 text-center">Check Application Status</h2>
          <p class="text-gray-500 text-center mb-6">Enter your email to check your affiliate application status</p>

          <div class="space-y-4">
            <div>
              <label class="label">Email Address</label>
              <input
                v-model="statusEmail"
                type="email"
                class="input"
                placeholder="your@email.com"
                @keyup.enter="checkStatus"
              >
            </div>
            <button
              @click="checkStatus"
              :disabled="isCheckingStatus"
              class="btn-primary w-full"
            >
              <span v-if="isCheckingStatus">Checking...</span>
              <span v-else>Check Status</span>
            </button>
          </div>

          <!-- Debug -->
          <div v-if="applicationStatus" class="mt-4 p-2 bg-gray-200 rounded text-xs">
            Debug: Status = {{ applicationStatus.status }}
          </div>

          <!-- Status Result -->
          <div v-if="applicationStatus" class="mt-8">
            <!-- Pending Status -->
            <div v-if="applicationStatus.status === 'pending'" class="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
              <div class="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <svg class="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 class="text-lg font-bold text-yellow-800">Application Pending</h3>
              <p class="text-yellow-600 mt-1">Your application is being reviewed. We'll notify you once it's processed.</p>
              <p class="text-sm text-yellow-500 mt-2">Applied on {{ new Date(applicationStatus.created_at).toLocaleDateString() }}</p>
            </div>

            <!-- Approved Status -->
            <div v-else-if="applicationStatus.status === 'approved'" class="bg-green-50 border border-green-200 rounded-lg p-6">
              <div class="text-center mb-6">
                <div class="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <h3 class="text-lg font-bold text-green-800">Congratulations! You're Approved!</h3>
                <p class="text-green-600 mt-1">Welcome to the Bidora Affiliate Program</p>
              </div>

              <div v-if="applicationStatus.referral_code" class="bg-white rounded-lg p-6 text-center">
                <p class="text-sm text-gray-500 mb-2">Your Referral Code</p>
                <div class="text-3xl font-mono font-bold text-primary-600 mb-4">
                  {{ applicationStatus.referral_code.code }}
                </div>
                <div class="flex flex-wrap justify-center gap-4 text-sm">
                  <div class="bg-green-100 text-green-800 px-3 py-1 rounded-full">
                    {{ applicationStatus.referral_code.discount_value }}% Commission
                  </div>
                  <div class="bg-blue-100 text-blue-800 px-3 py-1 rounded-full">
                    {{ applicationStatus.tier_display }} Tier
                  </div>
                </div>

                <div class="mt-6 p-4 bg-gray-50 rounded-lg">
                  <p class="text-sm text-gray-500 mb-2">Share this link with your audience:</p>
                  <div class="flex items-center gap-2">
                    <input
                      type="text"
                      readonly
                      :value="`${siteUrl}/ref/${applicationStatus.referral_code.code}`"
                      class="input text-sm flex-1"
                    >
                    <button
                      @click="navigator.clipboard.writeText(`${siteUrl}/ref/${applicationStatus.referral_code.code}`); uiStore.showSuccess('Link copied!')"
                      class="btn-primary px-4"
                    >
                      Copy
                    </button>
                  </div>
                </div>

                <div class="mt-4 text-sm text-gray-500">
                  Used {{ applicationStatus.referral_code.usage_count || 0 }} times
                </div>
              </div>
            </div>

            <!-- Rejected Status -->
            <div v-else-if="applicationStatus.status === 'rejected'" class="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
              <div class="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <svg class="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </div>
              <h3 class="text-lg font-bold text-red-800">Application Not Approved</h3>
              <p class="text-red-600 mt-1">Unfortunately, your application was not approved at this time.</p>
              <p class="text-sm text-red-500 mt-2">You may reapply after 30 days with updated information.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Apply Tab Content -->
      <div v-else>
        <!-- Commission Tiers -->
        <div class="mb-12">
          <h2 class="text-2xl font-bold text-center mb-8">Commission Tiers</h2>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div
            v-for="tier in commissionTiers"
            :key="tier.tier"
            class="bg-white rounded-lg shadow p-6 text-center"
          >
            <span :class="[tier.color, 'px-3 py-1 rounded-full text-sm font-medium']">
              {{ tier.tier }}
            </span>
            <div class="mt-4 text-3xl font-bold text-primary-600">{{ tier.commission }}</div>
            <div class="text-gray-500 text-sm mt-1">{{ tier.followers }} followers</div>
          </div>
        </div>
      </div>

      <!-- Success Message -->
      <div v-if="isSubmitted" class="max-w-2xl mx-auto">
        <div class="bg-green-50 border border-green-200 rounded-lg p-8 text-center">
          <div class="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 class="text-2xl font-bold text-green-800 mb-2">Application Submitted!</h3>
          <p class="text-green-600 mb-4">
            Thank you for applying to our affiliate program. We'll review your application and get back to you at <strong>{{ submittedEmail }}</strong> within 2-3 business days.
          </p>
          <NuxtLink to="/" class="btn-primary">
            Back to Home
          </NuxtLink>
        </div>
      </div>

      <!-- Application Form -->
      <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div class="lg:col-span-2">
          <div class="bg-white rounded-lg shadow p-6 md:p-8">
            <h2 class="text-2xl font-bold mb-6">Apply Now</h2>

            <form @submit.prevent="handleSubmit" class="space-y-6">
              <!-- Personal Information -->
              <div>
                <h3 class="text-lg font-semibold mb-4 text-gray-700">Personal Information</h3>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label class="label">Full Name *</label>
                    <input v-model="form.full_name" type="text" required class="input" placeholder="Your full name">
                  </div>
                  <div>
                    <label class="label">Email *</label>
                    <input v-model="form.email" type="email" required class="input" placeholder="your@email.com">
                  </div>
                  <div>
                    <label class="label">Phone Number *</label>
                    <input v-model="form.phone" type="tel" required class="input" placeholder="+92 300 1234567">
                  </div>
                  <div>
                    <label class="label">City *</label>
                    <input v-model="form.city" type="text" required class="input" placeholder="Karachi">
                  </div>
                  <div class="md:col-span-2">
                    <label class="label">Country *</label>
                    <input v-model="form.country" type="text" required class="input" placeholder="Pakistan">
                  </div>
                </div>
              </div>

              <!-- Social Media -->
              <div>
                <h3 class="text-lg font-semibold mb-4 text-gray-700">Social Media Accounts</h3>
                <p class="text-sm text-gray-500 mb-4">Provide at least one social media account</p>

                <div class="space-y-4">
                  <!-- Instagram -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="label">Instagram Handle</label>
                      <div class="flex">
                        <span class="inline-flex items-center px-3 bg-gray-100 border border-r-0 border-gray-300 rounded-l-md text-gray-500">@</span>
                        <input v-model="form.instagram_handle" type="text" class="input rounded-l-none" placeholder="username">
                      </div>
                    </div>
                    <div>
                      <label class="label">Instagram Followers</label>
                      <input v-model.number="form.instagram_followers" type="number" min="0" class="input" placeholder="10000">
                    </div>
                  </div>

                  <!-- TikTok -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="label">TikTok Handle</label>
                      <div class="flex">
                        <span class="inline-flex items-center px-3 bg-gray-100 border border-r-0 border-gray-300 rounded-l-md text-gray-500">@</span>
                        <input v-model="form.tiktok_handle" type="text" class="input rounded-l-none" placeholder="username">
                      </div>
                    </div>
                    <div>
                      <label class="label">TikTok Followers</label>
                      <input v-model.number="form.tiktok_followers" type="number" min="0" class="input" placeholder="10000">
                    </div>
                  </div>

                  <!-- YouTube -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="label">YouTube Channel URL</label>
                      <input v-model="form.youtube_channel" type="url" class="input" placeholder="https://youtube.com/@channel">
                    </div>
                    <div>
                      <label class="label">YouTube Subscribers</label>
                      <input v-model.number="form.youtube_subscribers" type="number" min="0" class="input" placeholder="10000">
                    </div>
                  </div>

                  <!-- Facebook -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label class="label">Facebook Page URL</label>
                      <input v-model="form.facebook_page" type="url" class="input" placeholder="https://facebook.com/page">
                    </div>
                    <div>
                      <label class="label">Facebook Followers</label>
                      <input v-model.number="form.facebook_followers" type="number" min="0" class="input" placeholder="10000">
                    </div>
                  </div>
                </div>
              </div>

              <!-- Additional Info -->
              <div>
                <h3 class="text-lg font-semibold mb-4 text-gray-700">Additional Information</h3>
                <div class="space-y-4">
                  <div>
                    <label class="label">Content Niche *</label>
                    <select v-model="form.niche" required class="input">
                      <option v-for="niche in niches" :key="niche.value" :value="niche.value">
                        {{ niche.label }}
                      </option>
                    </select>
                  </div>
                  <div>
                    <label class="label">Why do you want to join our affiliate program? *</label>
                    <textarea
                      v-model="form.why_join"
                      required
                      rows="3"
                      class="input"
                      placeholder="Tell us why you're interested in partnering with Bidora..."
                    ></textarea>
                  </div>
                  <div>
                    <label class="label">How do you plan to promote our products? *</label>
                    <textarea
                      v-model="form.promotion_plan"
                      required
                      rows="3"
                      class="input"
                      placeholder="Describe your promotion strategy (e.g., Instagram stories, YouTube reviews, TikTok videos)..."
                    ></textarea>
                  </div>
                </div>
              </div>

              <button type="submit" :disabled="isLoading" class="btn-primary w-full text-lg py-3">
                <span v-if="isLoading" class="flex items-center justify-center gap-2">
                  <svg class="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Submitting...
                </span>
                <span v-else>Submit Application</span>
              </button>
            </form>
          </div>
        </div>

        <!-- Sidebar -->
        <div class="space-y-6">
          <!-- Benefits -->
          <div class="bg-white rounded-lg shadow p-6">
            <h3 class="text-lg font-bold mb-4">Why Partner With Us?</h3>
            <ul class="space-y-3">
              <li class="flex items-start gap-3">
                <svg class="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-600">Competitive commission rates up to 12%</span>
              </li>
              <li class="flex items-start gap-3">
                <svg class="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-600">Real-time tracking dashboard</span>
              </li>
              <li class="flex items-start gap-3">
                <svg class="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-600">Monthly payouts via bank transfer</span>
              </li>
              <li class="flex items-start gap-3">
                <svg class="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-600">Exclusive promo codes for your audience</span>
              </li>
              <li class="flex items-start gap-3">
                <svg class="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-600">Dedicated affiliate support team</span>
              </li>
            </ul>
          </div>

          <!-- FAQ -->
          <div class="bg-white rounded-lg shadow p-6">
            <h3 class="text-lg font-bold mb-4">FAQ</h3>
            <div class="space-y-4">
              <div>
                <h4 class="font-medium text-gray-800">How long does approval take?</h4>
                <p class="text-sm text-gray-600 mt-1">We review applications within 2-3 business days.</p>
              </div>
              <div>
                <h4 class="font-medium text-gray-800">When do I get paid?</h4>
                <p class="text-sm text-gray-600 mt-1">Payouts are processed monthly for balances over PKR 5,000.</p>
              </div>
              <div>
                <h4 class="font-medium text-gray-800">How do I track my earnings?</h4>
                <p class="text-sm text-gray-600 mt-1">You'll get access to a dashboard showing all clicks, conversions, and earnings.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
      </div> <!-- Close v-else Apply Tab -->
    </div>
  </div>
</template>
