import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { svelteTesting } from '@testing-library/svelte/vite';

// Pages serves the repository root. inflect/index.html forwards word-page
// links to docs/inflect/; keep built assets relative to that document.
export default defineConfig({
  plugins: [svelte(), svelteTesting()],
  base: './',
  build: {
    outDir: '../docs/inflect',
    emptyOutDir: false, // never wipe committed data/ shards under docs/inflect/
  },
  test: {
    environment: 'jsdom',
    globals: true,
  },
});
