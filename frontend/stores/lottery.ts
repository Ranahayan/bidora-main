import { defineStore } from 'pinia'
import { ref } from 'vue'

interface Lottery {
  id: string
  title: string
  product: any
  product_name: string
  product_image: string | null
  ticket_price: string
  total_tickets_sold: number
  total_participants: number
  max_tickets: number | null
  tickets_available: number | null
  start_time: string
  end_time: string
  status: string
  status_display: string
  is_active: boolean
  is_ended: boolean
  time_remaining_seconds: number
}

interface LotteryTicket {
  id: string
  lottery: string
  lottery_title: string
  ticket_number: string
  purchase_price: string
  is_winner: boolean
  created_at: string
}

export const useLotteryStore = defineStore('lottery', () => {
  const lotteries = ref<Lottery[]>([])
  const currentLottery = ref<Lottery | null>(null)
  const myTickets = ref<LotteryTicket[]>([])
  const isLoading = ref(false)

  async function fetchLotteries(status?: string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    try {
      const params = status ? `?status=${status}` : ''
      const data = await $api(`/lottery/${params}`)
      lotteries.value = data.results || data
    } catch (error) {
      console.error('Failed to fetch lotteries:', error)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchLotteryDetail(id: string) {
    const { $api } = useNuxtApp()
    isLoading.value = true
    try {
      currentLottery.value = await $api(`/lottery/${id}/`)
      return currentLottery.value
    } catch (error) {
      console.error('Failed to fetch lottery:', error)
      throw error
    } finally {
      isLoading.value = false
    }
  }

  async function buyTickets(lotteryId: string, quantity: number) {
    const { $api } = useNuxtApp()
    try {
      const data = await $api(`/lottery/${lotteryId}/buy/`, {
        method: 'POST',
        body: { quantity }
      })
      // Refresh lottery detail to get updated ticket count
      await fetchLotteryDetail(lotteryId)
      return { success: true, data }
    } catch (error: any) {
      return {
        success: false,
        error: error.data?.detail || 'Failed to buy tickets'
      }
    }
  }

  async function fetchMyTickets() {
    const { $api } = useNuxtApp()
    try {
      const data = await $api('/lottery/my-tickets/')
      myTickets.value = data.results || data
    } catch (error) {
      console.error('Failed to fetch my tickets:', error)
    }
  }

  return {
    lotteries,
    currentLottery,
    myTickets,
    isLoading,
    fetchLotteries,
    fetchLotteryDetail,
    buyTickets,
    fetchMyTickets,
  }
})
