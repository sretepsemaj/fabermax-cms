import test from 'node:test';
import assert from 'node:assert/strict';
import { start, astro } from '../../../support/picture-first-copies.mjs';
import { gridFixture } from '../../../designs/picture-first/gallery-all-fixture.ts';

test('DES-GAL-3: actual visitor and preview grids; absent/draft reservations outrank stale copies, broken grids recover explicitly', { timeout: 30000 }, async () => {
  const h = await start(false, true), data = gridFixture(), path = '/work/studies/all';
  try {
    h.state.pages = data.pages; h.state.media = data.media;
    for (const url of [path, '/admin/preview?id=3']) {
      const r = await h.respond(astro(h.state.host, url), data.site, path); assert.equal(r.status, 200); assert.match(await r.text(), /<title>Studies — all pictures \| Grid Studio<\/title>/);
    }
    h.state.kept.set(h.state.host + '|' + path, { html: '<html><body>Kept grid</body></html>', drawn_at: '2026-01-01T00:00:00Z' });
    h.state.pages[2].published = false;
    assert.equal((await h.respond(astro(h.state.host, path), data.site, path)).status, 404);
    h.state.pages[2].published = true;
    h.state.media[1].width = 0;
    const failed = await h.respond(astro(h.state.host, path), data.site, path); assert.equal(failed.status, 200); assert.match(await failed.text(), /Kept grid/); assert.ok(h.state.logs.some(log => log.includes('dimensions')));
    h.state.pages.push({ ...h.state.pages[2], id: 10, path, published: false });
    assert.equal((await h.respond(astro(h.state.host, path), data.site, path)).status, 404);
    for (const absent of ['/work/empty/all', '/work/all', path + '/extra']) assert.equal((await h.respond(astro(h.state.host, absent), data.site, absent)).status, 404);
  } finally { await h.close(); }
});
