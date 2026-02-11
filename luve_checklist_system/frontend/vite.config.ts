/// <reference path="./frappe-ui-vite.d.ts" />
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import frappeuiPlugin from 'frappe-ui/vite'
import tailwindcss from '@tailwindcss/vite'

const DEV_PORT = 8083


// https://vite.dev/config/
export default defineConfig({
  server: {
    host: true, // listen on 0.0.0.0 so both IPv4 (127.0.0.1) and IPv6 (::1) work
  },
  plugins: [
    tailwindcss(), /* antes de vue para que Tailwind procese el CSS de los componentes */
    vue(),
    frappeuiPlugin({
      frappeProxy: { port: DEV_PORT },
      lucideIcons: false,
      frappeTypes: false,
      jinjaBootData: false,
      buildConfig: false,
    }),
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  build: {
    outDir: path.resolve(__dirname, '../public/frontend'),
    emptyOutDir: true,
    target: 'es2015',
  },
  optimizeDeps: {
    include: ['frappe-ui > feather-icons', 'showdown', 'engine.io-client'],
  },
})