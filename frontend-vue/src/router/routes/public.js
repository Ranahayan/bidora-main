import DefaultLayout from '@/layouts/DefaultLayout.vue'

export default [
  {
    path: '/',
    component: DefaultLayout,
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/pages/public/HomePage.vue'),
      },
      {
        path: 'products',
        name: 'Products',
        component: () => import('@/pages/public/ProductsPage.vue'),
      },
      {
        path: 'products/:id',
        name: 'ProductDetail',
        component: () => import('@/pages/public/ProductDetailPage.vue'),
      },
      {
        path: 'bidding',
        name: 'Bidding',
        component: () => import('@/pages/public/BiddingPage.vue'),
      },
      {
        path: 'bidding/:productId',
        name: 'BiddingDetail',
        component: () => import('@/pages/public/BiddingDetailPage.vue'),
      },
      {
        path: 'premium',
        name: 'PremiumProducts',
        component: () => import('@/pages/public/PremiumProductsPage.vue'),
      },
      {
        path: 'cart',
        name: 'Cart',
        component: () => import('@/pages/public/CartPage.vue'),
      },
      {
        path: 'checkout',
        name: 'Checkout',
        component: () => import('@/pages/public/CheckoutPage.vue'),
        meta: { requiresAuth: true },
      },
      {
        path: 'ref/:code',
        name: 'ReferralLanding',
        component: () => import('@/pages/public/ReferralLandingPage.vue'),
      },
    ],
  },
]
