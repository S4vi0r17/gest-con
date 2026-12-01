import { svelte } from '@sveltejs/vite-plugin-svelte';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => ({
  plugins: [svelte(), tailwindcss()],
  resolve: {
    alias: { $lib: '/src/lib' },
  },
  server: {
    port: 5173,
    proxy: {
      // En Docker la API es http://api:8000 (compose.yaml)
      '/api': loadEnv(mode, '.', '').API_URL || 'http://localhost:8000',
    },
  },
}));
