import AdminLayout from '@/layouts/AdminLayout.vue'

export default [
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/pages/admin/DashboardPage.vue'),
      },
      // Categories
      {
        path: 'categories',
        name: 'AdminCategories',
        component: () => import('@/pages/admin/categories/CategoriesListPage.vue'),
      },
      {
        path: 'categories/new',
        name: 'AdminCategoryCreate',
        component: () => import('@/pages/admin/categories/CategoryFormPage.vue'),
      },
      {
        path: 'categories/:id/edit',
        name: 'AdminCategoryEdit',
        component: () => import('@/pages/admin/categories/CategoryFormPage.vue'),
      },
      // Products
      {
        path: 'products',
        name: 'AdminProducts',
        component: () => import('@/pages/admin/products/ProductsListPage.vue'),
      },
      {
        path: 'products/new',
        name: 'AdminProductCreate',
        component: () => import('@/pages/admin/products/ProductFormPage.vue'),
      },
      {
        path: 'products/:id/edit',
        name: 'AdminProductEdit',
        component: () => import('@/pages/admin/products/ProductFormPage.vue'),
      },
      // Bidding
      {
        path: 'bidding',
        name: 'AdminBidding',
        component: () => import('@/pages/admin/bidding/BiddingListPage.vue'),
      },
      {
        path: 'bidding/new',
        name: 'AdminBiddingCreate',
        component: () => import('@/pages/admin/bidding/BiddingFormPage.vue'),
      },
      {
        path: 'bidding/:id',
        name: 'AdminBiddingManage',
        component: () => import('@/pages/admin/bidding/BiddingManagePage.vue'),
      },
      // Referrals
      {
        path: 'referrals/persons',
        name: 'AdminReferralPersons',
        component: () => import('@/pages/admin/referrals/ReferralPersonsPage.vue'),
      },
      {
        path: 'referrals/codes',
        name: 'AdminReferralCodes',
        component: () => import('@/pages/admin/referrals/ReferralCodesPage.vue'),
      },
      {
        path: 'referrals/reports',
        name: 'AdminReferralReports',
        component: () => import('@/pages/admin/referrals/ReferralReportsPage.vue'),
      },
      // Orders
      {
        path: 'orders',
        name: 'AdminOrders',
        component: () => import('@/pages/admin/orders/OrdersListPage.vue'),
      },
      {
        path: 'orders/:id',
        name: 'AdminOrderManage',
        component: () => import('@/pages/admin/orders/OrderManagePage.vue'),
      },
      // Users
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/pages/admin/users/UsersListPage.vue'),
      },
      {
        path: 'users/:id',
        name: 'AdminUserDetail',
        component: () => import('@/pages/admin/users/UserDetailPage.vue'),
      },
      // Reports & Audit
      {
        path: 'reports',
        name: 'AdminReports',
        component: () => import('@/pages/admin/reports/ReportsPage.vue'),
      },
      {
        path: 'audit-logs',
        name: 'AdminAuditLogs',
        component: () => import('@/pages/admin/audit/AuditLogsPage.vue'),
      },
    ],
  },
]
