<script setup lang="ts">
interface PaymentGateway {
  name: string
  display_name: string
  gateway_type: string
  is_default: boolean
}

const props = defineProps<{
  gateways: PaymentGateway[]
  modelValue: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const selectedGateway = computed({
  get: () => props.modelValue,
  set: (value: string) => emit('update:modelValue', value),
})

const gatewayIcons: Record<string, string> = {
  stripe: 'https://cdn.brandfolder.io/KGT2DTA4/at/8vbr8k4mr7kfx3qmkr8kv5k/Stripe_wordmark_-_slate_sm.svg',
  paypal: 'https://www.paypalobjects.com/webstatic/mktg/logo/pp_cc_mark_74x46.jpg',
  unionpay: '/images/unionpay-logo.png',
  visa_direct: '/images/visa-logo.png',
}
</script>

<template>
  <div class="payment-selector">
    <h3 class="text-lg font-semibold mb-3">Select Payment Method</h3>

    <div v-if="gateways.length === 0" class="text-gray-500 py-4 text-center">
      No payment methods available
    </div>

    <div v-else class="space-y-2">
      <label
        v-for="gateway in gateways"
        :key="gateway.name"
        class="flex items-center p-4 border rounded-lg cursor-pointer transition-all"
        :class="[
          selectedGateway === gateway.name
            ? 'border-primary-500 bg-primary-50 ring-2 ring-primary-500'
            : 'border-gray-200 hover:border-gray-300'
        ]"
      >
        <input
          v-model="selectedGateway"
          type="radio"
          :value="gateway.name"
          class="sr-only"
        />

        <div class="flex items-center gap-3 flex-1">
          <!-- Gateway Icon -->
          <div class="w-12 h-8 flex items-center justify-center">
            <img
              v-if="gatewayIcons[gateway.gateway_type]"
              :src="gatewayIcons[gateway.gateway_type]"
              :alt="gateway.display_name"
              class="max-w-full max-h-full object-contain"
            />
            <div v-else class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
              <svg class="w-6 h-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
              </svg>
            </div>
          </div>

          <!-- Gateway Name -->
          <div>
            <span class="font-medium text-gray-900">{{ gateway.display_name }}</span>
            <span v-if="gateway.is_default" class="ml-2 text-xs text-primary-600 bg-primary-100 px-2 py-0.5 rounded">
              Default
            </span>
          </div>
        </div>

        <!-- Selection Indicator -->
        <div
          class="w-5 h-5 rounded-full border-2 flex items-center justify-center"
          :class="selectedGateway === gateway.name ? 'border-primary-500' : 'border-gray-300'"
        >
          <div
            v-if="selectedGateway === gateway.name"
            class="w-2.5 h-2.5 rounded-full bg-primary-500"
          />
        </div>
      </label>
    </div>
  </div>
</template>
