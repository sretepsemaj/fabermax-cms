// @ts-check
import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import tailwindcss from '@tailwindcss/vite';

const allowedHosts = (process.env.ASTRO_ALLOWED_HOSTS || 'localhost,127.0.0.1,aaronmac.local,jrserver,jrserver.local,joycerobins.jrserver,marysilverwood.jrserver,satslist.jrserver')
  .split(',')
  .map((host) => host.trim())
  .filter(Boolean);
const checkOrigin = process.env.ASTRO_CHECK_ORIGIN !== 'false';

// https://astro.build/config
export default defineConfig({
  output: "server",
  adapter: node({
    mode: "standalone"
  }),
  security: {
    checkOrigin,
    allowedDomains: allowedHosts.map((hostname) => ({ hostname })),
  },
  server: {
    host: true,
    port: 3000,
  },
  vite: {
    plugins: [tailwindcss()],
    preview: {
      host: true,
      allowedHosts,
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
    server: {
      allowedHosts,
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
