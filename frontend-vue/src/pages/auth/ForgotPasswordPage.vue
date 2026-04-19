<template>
  <div>
    <h2 class="text-2xl font-bold text-center mb-6">Forgot Password</h2>
    <form class="space-y-4">
      <div>
        <label class="block text-sm font-medium text-gray-700">Email</label>
        <input type="email" class="mt-1 block w-full rounded-md border-gray-300 shadow-sm" placeholder="Enter your email">
      </div>
      <button type="submit" class="w-full btn-primary">Send Reset Link</button>
    </form>
    <p class="mt-4 text-center text-sm">
      <RouterLink to="/auth/login" class="text-primary-600 hover:underline">Back to Login</RouterLink>
    </p>
  </div>
</template>
