import { createServer } from 'vite';
import { lookFixture } from '../designs/picture-first/look-fixture.mjs';
import assert from 'node:assert/strict';

// Compare the complete visitor and snapshot-export HTML using identical Vite settings.
// Actual authenticated Preview is covered separately at the compiled route boundary.
export async function pictureFirstDocuments(root, cacheDir) {
  const vite = await createServer({ root, cacheDir, base: '/', configFile: false, envFile: false,
    server: { middlewareMode: true, watch: null, ws: false, hmr: false } });
  try {
    const { renderSitePage } = await vite.ssrLoadModule('/src/designs/picture-first/site.ts');
    const { drawPictureFirstExport } = await vite.ssrLoadModule('/src/features/export/pictureFirst.ts');
    const data = lookFixture();
    const path = '/about';
    const live = await renderSitePage({ ...data, path });
    const snapshot = await drawPictureFirstExport(data, path, 'https://fixture.test/about');
    assert.equal(live.kind, 'page');
    assert.equal(snapshot.status, 200);
    return { public: live.html, export: snapshot.html };
  } finally { await vite.close(); }
}
