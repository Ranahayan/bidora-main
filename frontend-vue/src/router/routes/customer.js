import DefaultLayout from '@/layouts/DefaultLayout.vue'

export default [
  {
    path: '/account',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Profile',
        component: () => import('@/pages/customer/ProfilePage.vue'),
      },
      {
        path: 'orders',
        name: 'Orders',
        component: () => import('@/pages/customer/OrdersPage.vue'),
      },
      {
        path: 'orders/:id',
        name: 'OrderDetail',
        component: () => import('@/pages/customer/OrderDetailPage.vue'),
      },
      {
        path: 'bids',
        name: 'MyBids',
        component: () => import('@/pages/customer/MyBidsPage.vue'),
      },
      {
        path: 'addresses',
        name: 'Addresses',
        component: () => import('@/pages/customer/AddressesPage.vue'),
      },
    ],
  },
]
