import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// W trybie dev (bez VITE_MOCK) przekazujemy /api i /socket.io do lokalnego API na porcie 8000.
const API_TARGET = process.env.API_TARGET ?? 'http://localhost:8000';
// Stała w czasie budowania: bez VITE_MOCK=1 dane przykładowe nie trafiają do paczki produkcyjnej.
const MOCK = process.env.VITE_MOCK === '1';
// Wersja demonstracyjna na zapisanych wynikach (public/demo/*.json), do hostingu statycznego.
const SNAPSHOT = process.env.VITE_SNAPSHOT === '1';

export default defineConfig({
  plugins: [react()],
  define: { __MOCK__: JSON.stringify(MOCK), __SNAPSHOT__: JSON.stringify(SNAPSHOT) },
  // Zapisane wyniki i film trafiają do paczki tylko w wersji demonstracyjnej.
  publicDir: SNAPSHOT ? 'demo-data' : 'public',
  build: {
    // Sam Recharts ma ok. 550 kB po minifikacji; to akceptowalne dla panelu wewnętrznego.
    chunkSizeWarningLimit: 600,
    rollupOptions: {
      output: {
        manualChunks: { recharts: ['recharts'], vendor: ['react', 'react-dom', 'socket.io-client'] },
      },
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': { target: API_TARGET, changeOrigin: true },
      '/socket.io': { target: API_TARGET, changeOrigin: true, ws: true },
    },
  },
});
