import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, join } from 'node:path';
import { createServer } from 'vite';

async function bounded<T>(promise: Promise<T>): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([promise, new Promise<never>((_, reject) => {
      timer = setTimeout(() => reject(new Error('Vite operation timed out')), 10000);
    })]);
  } finally {
    clearTimeout(timer);
  }
}

test('DES-OLD-1: Classic gallery registry and picker retain grid drawer flow', { timeout: 40000 }, async () => {
  const root = resolve(import.meta.dirname, '../../../../..');
  const cacheDir = mkdtempSync(join(tmpdir(), 'classic-gallery-'));
  const server = await bounded(createServer({
    root, configFile: false, envFile: false, cacheDir, logLevel: 'error',
    server: { middlewareMode: true, watch: null },
    // Only the Astro component boundary is stubbed; the registry and choices are real.
    plugins: [{
      name: 'astro-components', enforce: 'pre',
      resolveId(id) { if (id.endsWith('.astro')) return '\0component:' + id; },
      load(id) { if (id.startsWith('\0component:')) return 'export default ' + JSON.stringify(id.slice('\0component:'.length)); },
    }],
  }));
  try {
    const base = root + '/src/features/pages/templates/media';
    const { imageGalleryLayoutRegistry: registry } = await bounded(server.ssrLoadModule(base + '/public/layouts/registry.ts'));
    const layouts = await bounded(server.ssrLoadModule(base + '/layouts.ts')) as typeof import('../../../../../src/features/pages/templates/media/layouts');
    const choices = ['grid', 'drawer', 'flow'];
    assert.deepEqual(Object.keys(registry), choices);
    assert.deepEqual(Object.values(registry), ['./ImageGrid.astro', './ImageDrawerGrid.astro', './ImageFlow.astro']);
    assert.deepEqual([...layouts.IMAGE_GALLERY_LAYOUT_VALUES], choices);
    assert.deepEqual(layouts.IMAGE_GALLERY_LAYOUT_OPTIONS.map(option => option.value), choices);
    for (const choice of choices) {
      assert.equal(layouts.isImageGalleryLayout(choice), true);
      assert.equal(layouts.resolveImageGalleryLayout(choice), choice);
    }
    for (const unknown of ['scenes', 'unknown-gallery', '', null, undefined, {}, 4]) {
      assert.equal(layouts.isImageGalleryLayout(unknown), false);
      assert.equal(layouts.resolveImageGalleryLayout(unknown), 'grid');
    }
  } finally {
    await bounded(server.close());
    rmSync(cacheDir, { recursive: true, force: true });
  }
});
