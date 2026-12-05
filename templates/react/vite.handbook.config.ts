// Builds the single-file offline handbook templates/html/ui-handbook.html from this React template (decision 0027 D2).
// Every script, stylesheet, image, the Rive runtime and its wasm are inlined, so the file opens from any folder or server
// with no network request. The multi-asset build stays in vite.config.ts, whose plugins and @core alias this build reuses.
import {defineConfig, type Plugin, type UserConfig} from 'vite';
import {viteSingleFile} from 'vite-plugin-singlefile';
import {fileURLToPath, URL} from 'node:url';
import base from './vite.config';

const shared = base as UserConfig;

// The handbook makes no external request: drop the web-font links, so type falls back to the local font stacks of core.
const offline: Plugin = {
  name: 'handbook-offline',
  transformIndexHtml: html => html
    .replace(/\s*<link rel="preconnect" href="https:\/\/fonts\.googleapis\.com">/g, '')
    .replace(/\s*<link href="https:\/\/fonts\.googleapis\.com[^>]*>/g, ''),
};

// The page is written as ui-handbook.html beside starter.html and README.md, which the build never deletes.
const rename: Plugin = {
  name: 'handbook-file-name',
  enforce: 'post',
  generateBundle(_, bundle) {
    const page = bundle['index.html'];
    if (!page) throw new Error('handbook build produced no index.html');
    page.fileName = 'ui-handbook.html';
  },
};

export default defineConfig({
  plugins: [...(shared.plugins ?? []), offline, viteSingleFile({removeViteModuleLoader: true}), rename],
  resolve: shared.resolve,
  build: {
    outDir: fileURLToPath(new URL('../html', import.meta.url)),
    emptyOutDir: false,
    copyPublicDir: false,
    assetsInlineLimit: () => true,
    chunkSizeWarningLimit: 100000,
    rollupOptions: {input: fileURLToPath(new URL('./index.html', import.meta.url))},
  },
});
