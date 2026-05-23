import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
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
