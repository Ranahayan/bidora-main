interface PaymentGateway {
  name: string
  display_name: string
  gateway_type: string
  is_default: boolean
}

interface PaymentIntent {
  payment_id: string
  gateway_payment_id: string
  client_secret: string
  redirect_url?: string
  status: string
  amount: string
  currency: string
}

interface PaymentStatus {
  payment_id: string
  status: string
  gateway_status: string
  amount: string
  currency: string
  paid_at: string | null
}

// Shared state (singleton pattern)
const availableGateways = ref<PaymentGateway[]>([])
const selectedGateway = ref<string>('')
const selectedGatewayType = ref<string>('')
const isLoadingGateways = ref(false)
const isProcessingPayment = ref(false)

export function usePayments() {
  const { $api } = useNuxtApp()
  const config = useRuntimeConfig()

  async function fetchGateways(): Promise<PaymentGateway[]> {
    isLoadingGateways.value = true
    try {
      const gateways = await $api<PaymentGateway[]>('/payments/gateways/')
      availableGateways.value = gateways

      // Set default gateway
      const defaultGateway = gateways.find(g => g.is_default)
      if (defaultGateway) {
        selectedGateway.value = defaultGateway.name
        selectedGatewayType.value = defaultGateway.gateway_type
      } else if (gateways.length > 0) {
        selectedGateway.value = gateways[0].name
        selectedGatewayType.value = gateways[0].gateway_type
      }

      return gateways
    } catch (error) {
      console.error('Failed to fetch payment gateways:', error)
      return []
    } finally {
      isLoadingGateways.value = false
    }
  }

  async function initiatePayment(
    orderId: string,
    gateway?: string,
    currency: string = 'USD'
  ): Promise<PaymentIntent | null> {
    isProcessingPayment.value = true
    try {
      const result = await $api<PaymentIntent>('/payments/initiate/', {
        method: 'POST',
        body: {
          order_id: orderId,
          gateway: gateway || selectedGateway.value,
          currency,
        },
      })
      return result
    } catch (error: any) {
      console.error('Failed to initiate payment:', error)
      throw error
    } finally {
      isProcessingPayment.value = false
    }
  }

  async function confirmPayment(paymentId: string): Promise<{
    success: boolean
    status: string
    order_payment_status: string
    order_delivery_status: string
    error_message?: string
  }> {
    try {
      const result = await $api<{
        success: boolean
        status: string
        order_payment_status: string
        order_delivery_status: string
        error_message?: string
      }>(`/payments/${paymentId}/confirm/`, {
        method: 'POST',
      })
      return result
    } catch (error: any) {
      console.error('Failed to confirm payment:', error)
      throw error
    }
  }

  async function getPaymentStatus(paymentId: string): Promise<PaymentStatus> {
    const result = await $api<PaymentStatus>(`/payments/${paymentId}/status/`)
    return result
  }

  async function getUserPayments(): Promise<any[]> {
    const payments = await $api<any[]>('/payments/my-payments/')
    return payments
  }

  function setSelectedGateway(gatewayName: string) {
    selectedGateway.value = gatewayName
    const gateway = availableGateways.value.find(g => g.name === gatewayName)
    if (gateway) {
      selectedGatewayType.value = gateway.gateway_type
    }
  }

  return {
    availableGateways,
    selectedGateway,
    selectedGatewayType,
    isLoadingGateways,
    isProcessingPayment,
    stripePublicKey: config.public.stripePublicKey,
    fetchGateways,
    initiatePayment,
    confirmPayment,
    getPaymentStatus,
    getUserPayments,
    setSelectedGateway,
  }
}
