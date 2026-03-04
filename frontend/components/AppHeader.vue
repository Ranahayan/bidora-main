<script setup lang="ts">
const authStore = useAuthStore()
const cartStore = useCartStore()
const isMenuOpen = ref(false)
const isUserMenuOpen = ref(false)

async function handleLogout() {
  await authStore.logout()
  navigateTo('/')
}
</script>

<template>
  <header class="bg-white shadow-sm sticky top-0 z-40">
    <nav class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16">
        <!-- Logo and main nav -->
        <div class="flex">
          <NuxtLink to="/" class="flex items-center">
            <span class="text-2xl font-bold text-primary-600">Bidora</span>
          </NuxtLink>
          <div class="hidden sm:ml-8 sm:flex sm:space-x-8">
            <NuxtLink
              to="/products"
              class="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Products
            </NuxtLink>
            <NuxtLink
              to="/bidding"
              class="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Bidding
            </NuxtLink>
            <NuxtLink
              to="/lottery"
              class="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Lottery
            </NuxtLink>
            <NuxtLink
              to="/premium"
              class="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Premium
            </NuxtLink>
          </div>
        </div>

        <!-- Right side -->
        <div class="flex items-center space-x-4">
          <!-- Cart -->
          <NuxtLink to="/cart" class="relative p-2 text-gray-600 hover:text-primary-600">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            <span
              v-if="cartStore.itemCount > 0"
              class="absolute -top-1 -right-1 bg-primary-600 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center"
            >
              {{ cartStore.itemCount }}
            </span>
          </NuxtLink>

          <!-- Wallet Balance -->
          <div v-if="authStore.isAuthenticated" class="hidden sm:flex items-center px-3 py-1 bg-green-50 rounded-lg">
            <svg class="w-4 h-4 text-green-600 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
            </svg>
            <span class="text-sm font-medium text-green-700">Rs. {{ parseFloat(authStore.user?.wallet_balance || '0').toFixed(0) }}</span>
          </div>

          <!-- User menu -->
          <div v-if="authStore.isAuthenticated" class="relative">
            <button
              @click="isUserMenuOpen = !isUserMenuOpen"
              class="flex items-center space-x-2 text-sm text-gray-700 hover:text-primary-600"
            >
              <span class="hidden sm:inline">{{ authStore.user?.first_name || authStore.user?.email }}</span>
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            <div
              v-if="isUserMenuOpen"
              class="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 z-50"
              @click="isUserMenuOpen = false"
            >
              <NuxtLink to="/account" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                My Account
              </NuxtLink>
              <NuxtLink to="/account/orders" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                My Orders
              </NuxtLink>
              <NuxtLink to="/account/bids" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                My Bids
              </NuxtLink>
              <NuxtLink to="/account/lottery" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                My Lottery Tickets
              </NuxtLink>
              <NuxtLink
                v-if="authStore.isAdmin"
                to="/admin"
                class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                Admin Panel
              </NuxtLink>
              <hr class="my-1">
              <button
                @click="handleLogout"
                class="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                Logout
              </button>
            </div>
          </div>
          <div v-else class="flex items-center space-x-4">
            <NuxtLink to="/auth/login" class="text-sm text-gray-700 hover:text-primary-600">
              Login
            </NuxtLink>
            <NuxtLink to="/auth/register" class="btn-primary text-sm">
              Register
            </NuxtLink>
          </div>

          <!-- Mobile menu button -->
          <button
            @click="isMenuOpen = !isMenuOpen"
            class="sm:hidden p-2 text-gray-600"
          >
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                :d="isMenuOpen ? 'M6 18L18 6M6 6l12 12' : 'M4 6h16M4 12h16M4 18h16'"
              />
            </svg>
          </button>
        </div>
      </div>

      <!-- Mobile menu -->
      <div v-if="isMenuOpen" class="sm:hidden py-4 border-t">
        <NuxtLink to="/products" class="block py-2 text-gray-700" @click="isMenuOpen = false">
          Products
        </NuxtLink>
        <NuxtLink to="/bidding" class="block py-2 text-gray-700" @click="isMenuOpen = false">
          Bidding
        </NuxtLink>
        <NuxtLink to="/lottery" class="block py-2 text-gray-700" @click="isMenuOpen = false">
          Lottery
        </NuxtLink>
        <NuxtLink to="/premium" class="block py-2 text-gray-700" @click="isMenuOpen = false">
          Premium
        </NuxtLink>
      </div>
    </nav>
  </header>
</template>
