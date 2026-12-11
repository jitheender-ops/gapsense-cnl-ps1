import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'

const nm = (pkgs: string) => new RegExp(`[\\\\/]node_modules[\\\\/](?:${pkgs})[\\\\/]`)

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    // No changeOrigin: the backend's same-origin check compares Origin with Host.
    proxy: { '/api': 'http://127.0.0.1:8765', '/bc': 'http://127.0.0.1:8765' },
    // Transform every screen at startup, so the first visit to each one during a demo is not the slow one.
    warmup: { clientFiles: ['./src/routes/*.tsx', './src/components/CommandPalette.tsx', './src/components/reactbits/Aurora.tsx'] },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    target: 'es2022',
    rolldownOptions: {
      output: {
        // Vendor libraries in their own long-lived chunks: the entry chunk drops under the 500 kB warning and an
        // app-code change no longer re-downloads React. Recharts (and its d3/redux stack) and motion stay out of
        // the first load; they come with the dashboard and evidence screens only.
        codeSplitting: {
          groups: [
            { name: 'react', test: nm('react|react-dom|scheduler|react-router|cookie|set-cookie-parser'), priority: 40 },
            { name: 'query', test: nm('@tanstack[\\\\/](?:query-core|react-query)'), priority: 30 },
            {
              name: 'recharts',
              test: nm('recharts|d3-[^\\\\/]+|victory-vendor|internmap|decimal\\.js-light|es-toolkit|eventemitter3|immer|redux|redux-thunk|@reduxjs|react-redux|reselect|tiny-invariant'),
              priority: 20,
              // Split by which screens use each part: the line-chart code only Evidence draws stays off the dashboard.
              entriesAware: true,
            },
            { name: 'motion', test: nm('motion|framer-motion|motion-dom|motion-utils'), priority: 20 },
          ],
        },
      },
    },
  },
})
