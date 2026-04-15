import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { referralService } from '@/services/referral.service'

export const useCartStore = defineStore('cart', () => {
  const items = ref([])
  const referralCode = ref(null)
  const referralDiscount = ref(null)

  const itemCount = computed(() => items.value.reduce((sum, item) => sum + item.quantity, 0))

  const subtotal = computed(() =>
    items.value.reduce((sum, item) => sum + parseFloat(item.price) * item.quantity, 0)
  )

  const discountAmount = computed(() => {
    if (!referralDiscount.value) return 0
    if (referralDiscount.value.discount_type === 'percentage') {
      return (subtotal.value * parseFloat(referralDiscount.value.discount_value)) / 100
    }
    return Math.min(parseFloat(referralDiscount.value.discount_value), subtotal.value)
  })

  const total = computed(() => subtotal.value - discountAmount.value)

  function addItem(product, quantity = 1) {
    const existingItem = items.value.find((item) => item.id === product.id)
    if (existingItem) {
      existingItem.quantity += quantity
    } else {
      items.value.push({
        id: product.id,
        name: product.name,
        price: product.price,
        image: product.primary_image?.image_url,
        quantity,
      })
    }
    saveCart()
  }

  function updateQuantity(productId, quantity) {
    const item = items.value.find((item) => item.id === productId)
    if (item) {
      if (quantity <= 0) {
        removeItem(productId)
      } else {
        item.quantity = quantity
        saveCart()
      }
    }
  }

  function removeItem(productId) {
    items.value = items.value.filter((item) => item.id !== productId)
    saveCart()
  }

  function clearCart() {
    items.value = []
    referralCode.value = null
    referralDiscount.value = null
    localStorage.removeItem('cart')
  }

  async function applyReferralCode(code) {
    try {
      const data = await referralService.validateCode(code)
      if (data.valid) {
        referralCode.value = code
        referralDiscount.value = {
          discount_type: data.discount_type,
          discount_value: data.discount_value,
          minimum_order_value: data.minimum_order_value,
        }
        saveCart()
        return { success: true, message: 'Referral code applied!' }
      }
      return { success: false, message: 'Invalid referral code' }
    } catch (e) {
      return { success: false, message: e.response?.data?.error || 'Invalid referral code' }
    }
  }

  function removeReferralCode() {
    referralCode.value = null
    referralDiscount.value = null
    saveCart()
  }

  function saveCart() {
    localStorage.setItem(
      'cart',
      JSON.stringify({
        items: items.value,
        referralCode: referralCode.value,
        referralDiscount: referralDiscount.value,
      })
    )
  }

  function loadCart() {
    const savedCart = localStorage.getItem('cart')
    if (savedCart) {
      const data = JSON.parse(savedCart)
      items.value = data.items || []
      referralCode.value = data.referralCode || null
      referralDiscount.value = data.referralDiscount || null
    }
  }

  // Load cart on init
  loadCart()

  return {
    items,
    referralCode,
    referralDiscount,
    itemCount,
    subtotal,
    discountAmount,
    total,
    addItem,
    updateQuantity,
    removeItem,
    clearCart,
    applyReferralCode,
    removeReferralCode,
    loadCart,
  }
})
