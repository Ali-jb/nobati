import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';
import { VitePWA } from 'vite-plugin-pwa';
import { parse } from 'yaml';

// docs/design and specs stay the only source of looks and words.
const path = (relative: string) => fileURLToPath(new URL(relative, import.meta.url));
const design = path('../../docs/design');
const read = (file: string) => readFileSync(path(file), 'utf8');
const copy = parse(read('../../specs/copy.fa.yaml')) as { common: { app: string; tagline: string } };
const tokens = read('../../docs/design/styles/tokens.css');
const colour = (name: string) => new RegExp(`--${name}:(#\\w+)`).exec(tokens)?.[1] ?? '';

const brand: Plugin = {
  name: 'nobati-brand',
  transformIndexHtml: () => [
    { tag: 'title', children: copy.common.app, injectTo: 'head' },
    { tag: 'meta', attrs: { name: 'theme-color', content: colour('mist') }, injectTo: 'head' },
  ],
  generateBundle() {
    this.emitFile({
      type: 'asset',
      fileName: 'app-icon.svg',
      source: read('../../docs/design/assets/logos/app-icon.svg'),
    });
  },
};

export default defineConfig({
  resolve: { alias: { '@design': design } },
  server: { fs: { allow: ['.', design] }, proxy: { '/api': 'http://127.0.0.1:8000' } },
  build: { assetsInlineLimit: 0 },
  plugins: [
    react(),
    brand,
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'script-defer',
      manifest: {
        name: copy.common.app,
        short_name: copy.common.app,
        description: copy.common.tagline,
        lang: 'fa',
        dir: 'rtl',
        id: '/',
        start_url: '/',
        display: 'standalone',
        theme_color: colour('mist'),
        background_color: colour('mist'),
        icons: [
          { src: '/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icon-512.png', sizes: '512x512', type: 'image/png' },
        ],
      },
      // The shell is kept for later visits; the last view is kept by data/view.ts.
      workbox: {
        globPatterns: ['**/*.{html,js,css,woff2,svg}'],
        navigateFallbackDenylist: [/^\/api\//],
      },
    }),
  ],
});
