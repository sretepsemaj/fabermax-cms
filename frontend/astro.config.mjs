// @ts-check
import { defineConfig } from 'astro/config';

import tailwindcss from '@tailwindcss/vite';

// https://astro.build/config
export default defineConfig({
  server: {
    host: true,
    port: 3000,
  },
  vite: {
    plugins: [tailwindcss()],
    server: {
      allowedHosts: ["aaronmac.local", "jrserver.local"],
      strictPort: true,
      proxy: {
        '/api': {
          target: process.env.API_PROXY_TARGET || 'http://localhost:4000',
          changeOrigin: true,
        },
        '/media': {
          target: process.env.API_PROXY_TARGET || 'http://localhost:4000',
          changeOrigin: true,
        },
      },
    },
  }
});