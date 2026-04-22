import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    open: false
  },
  optimizeDeps: {
    include: ['vue', 'element-plus', 'axios', '@element-plus/icons-vue']
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'element-plus': ['element-plus'],
          'vue-vendor': ['vue', 'axios']
        }
      }
    }
  },
  // 开发服务器配置，避免缓存问题
  clearScreen: true,
  cacheDir: 'node_modules/.vite'
})
