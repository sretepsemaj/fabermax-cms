// @ts-check
import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import tailwindcss from '@tailwindcss/vite';
import { namedScreens } from './src/styles/screens.mjs';

const isExportBuild = Boolean(process.env.CMS_EXPORT_SNAPSHOT_DIR);
// A leading dot allows the domain and every subdomain, as in Vite's
// allowedHosts: '.localhost' lets each site open on <slug>.localhost.
const allowedHosts = (process.env.ASTRO_ALLOWED_HOSTS || 'localhost,.localhost,127.0.0.1')
  .split(',')
  .map((host) => host.trim())
  .filter(Boolean);
const allowedDomains = allowedHosts.map((host) => ({
  hostname: host.startsWith('.') ? `*${host}` : host,
}));
const checkOrigin = process.env.ASTRO_CHECK_ORIGIN !== 'false';
/** @type {'static' | 'server'} */
const output = isExportBuild ? 'static' : 'server';
const exportBasePath = process.env.CMS_EXPORT_BASE_PATH || '/';
const exportSite = process.env.CMS_EXPORT_SITE_URL;
if (isExportBuild && !exportSite) {
  throw new Error('CMS_EXPORT_SITE_URL is required for static export builds.');
}

/** @satisfies {Parameters<typeof defineConfig>[0]} */
const config = {
  output,
  ...(isExportBuild ? { base: exportBasePath, site: exportSite } : {}),
  ...(isExportBuild ? {} : {
    adapter: node({
      mode: "standalone"
    }),
  }),
  ...(process.env.CMS_EXPORT_OUT_DIR ? { outDir: process.env.CMS_EXPORT_OUT_DIR } : {}),
  ...(process.env.CMS_EXPORT_PUBLIC_DIR ? { publicDir: process.env.CMS_EXPORT_PUBLIC_DIR } : {}),
  ...(process.env.CMS_EXPORT_SRC_DIR ? { srcDir: process.env.CMS_EXPORT_SRC_DIR } : {}),
  security: {
    checkOrigin,
    allowedDomains,
  },
  server: {
    host: true,
    port: 3000,
  },
  vite: {
    plugins: [tailwindcss()],
    // Shared styles and pages name the three screens, @media (--laptop); see src/styles/screens.mjs.
    css: { postcss: { plugins: [namedScreens()] } },
    preview: {
      host: true,
      allowedHosts,
      proxy: {
        '/api': {
          target: process.env.API_PROXY_TARGET || 'http://localhost:4000',
          changeOrigin: true,
          xfwd: true,
        },
        '/media': {
          target: process.env.API_PROXY_TARGET || 'http://localhost:4000',
          changeOrigin: true,
          xfwd: true,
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
          xfwd: true,
        },
        '/media': {
          target: process.env.API_PROXY_TARGET || 'http://localhost:4000',
          changeOrigin: true,
          xfwd: true,
        },
      },
    },
  }
};

// https://astro.build/config
export default defineConfig(config);
