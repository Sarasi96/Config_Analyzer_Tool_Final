import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  root: '.',
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:5004',
      '/upload': 'http://localhost:5004',
      '/upload-zip': 'http://localhost:5004',
      '/analyze-zip': 'http://localhost:5004',
      '/report': 'http://localhost:5004',
      '/files': 'http://localhost:5004',
      '/analyze-file': 'http://localhost:5004',
      '/login': 'http://localhost:5004',
      '/register': 'http://localhost:5004',
      '/logout': 'http://localhost:5004'
    }
  },
  build: {
    outDir: 'static/dist',
    emptyOutDir: true
  }
})

