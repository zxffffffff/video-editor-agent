import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 10202,  // 指定 Vite 运行端口
    proxy: {
      '/api': {
        target: 'http://localhost:10201',
        changeOrigin: true,
      },
    },
  },
})
