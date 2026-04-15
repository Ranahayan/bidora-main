<script setup>
</script>

<template>
  <footer class="bg-gray-800 text-white">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
        <!-- Brand -->
        <div>
          <h3 class="text-xl font-bold mb-4">Bidora</h3>
          <p class="text-gray-400 text-sm">
            Your destination for premium footwear and exclusive bidding opportunities.
          </p>
        </div>

        <!-- Quick Links -->
        <div>
          <h4 class="text-sm font-semibold uppercase tracking-wider mb-4">Quick Links</h4>
          <ul class="space-y-2">
            <li><RouterLink to="/products" class="text-gray-400 hover:text-white text-sm">All Products</RouterLink></li>
            <li><RouterLink to="/bidding" class="text-gray-400 hover:text-white text-sm">Bidding</RouterLink></li>
            <li><RouterLink to="/premium" class="text-gray-400 hover:text-white text-sm">Premium Products</RouterLink></li>
          </ul>
        </div>

        <!-- Customer Service -->
        <div>
          <h4 class="text-sm font-semibold uppercase tracking-wider mb-4">Customer Service</h4>
          <ul class="space-y-2">
            <li><a href="#" class="text-gray-400 hover:text-white text-sm">Contact Us</a></li>
            <li><a href="#" class="text-gray-400 hover:text-white text-sm">FAQs</a></li>
            <li><a href="#" class="text-gray-400 hover:text-white text-sm">Shipping Info</a></li>
            <li><a href="#" class="text-gray-400 hover:text-white text-sm">Returns</a></li>
          </ul>
        </div>

        <!-- Newsletter -->
        <div>
          <h4 class="text-sm font-semibold uppercase tracking-wider mb-4">Newsletter</h4>
          <p class="text-gray-400 text-sm mb-4">Subscribe to get updates on new arrivals and special offers.</p>
          <form class="flex">
            <input
              type="email"
              placeholder="Enter your email"
              class="flex-1 px-3 py-2 bg-gray-700 text-white rounded-l-md focus:outline-none focus:ring-1 focus:ring-primary-500"
            >
            <button type="submit" class="px-4 py-2 bg-primary-600 text-white rounded-r-md hover:bg-primary-700">
              Subscribe
            </button>
          </form>
        </div>
      </div>

      <div class="mt-8 pt-8 border-t border-gray-700 text-center">
        <p class="text-gray-400 text-sm">&copy; {{ new Date().getFullYear() }} Bidora. All rights reserved.</p>
      </div>
    </div>
  </footer>
</template>
