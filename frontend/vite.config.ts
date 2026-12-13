import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    rollupOptions: { output: {
      assetFileNames: asset => asset.names.includes('eng.traineddata.gz')
        ? 'assets/ocr-[hash]/eng.traineddata.gz' : 'assets/[name]-[hash][extname]',
    } },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: process.env.BAHI_API_ORIGIN || 'http://127.0.0.1:8008',
        changeOrigin: false,
        xfwd: true,
      },
    },
  },
})
