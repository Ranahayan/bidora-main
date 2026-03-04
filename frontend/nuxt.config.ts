// https://nuxt.com/docs/api/configuration/nuxt-config
import { defineNuxtConfig } from 'nuxt/config'

export default defineNuxtConfig({
  devtools: { enabled: false },

  modules: [
    '@nuxtjs/tailwindcss',
    '@pinia/nuxt',
  ],

  runtimeConfig: {
    public: {
      apiUrl: process.env.NUXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
      wsUrl: process.env.NUXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws',
      stripePublicKey: process.env.NUXT_PUBLIC_STRIPE_KEY || '',
    },
  },

  app: {
    head: {
      title: 'Bidora - Product Listing & Bidding',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Bidora - Your destination for premium products and exclusive bidding opportunities' },
      ],
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
      ],
    },
  },

  css: ['~/assets/styles/main.css'],

  tailwindcss: {
    configPath: 'tailwind.config.js',
  },

  imports: {
    dirs: ['stores'],
  },

  devServer: {
    port: 3000,
  },
})
