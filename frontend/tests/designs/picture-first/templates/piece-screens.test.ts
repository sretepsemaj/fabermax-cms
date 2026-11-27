import { test } from 'node:test';
import type { Page } from 'playwright';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { fromCms } from '../../../../src/designs/picture-first/cms.ts';
import { renderMediaPiece } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';

test('DES-PCE-3 DES-SCR-1: Mary pictures at five screens, both motion settings and no JavaScript', async () => {
  const directory = new URL('../../fixtures/mary/', import.meta.url);
  const fixture = JSON.parse(readFileSync(new URL('cms.json', directory), 'utf8'));
  const { site, library } = fromCms(fixture.site, fixture.pages, fixture.media);
  const images = ['Navajo Reservation No. 1 (88)', 'Chaco Series no. 74'].map(title => library.images.find(i => i.title === title)!);
  assert.deepEqual(images.map(i => [i.width, i.height]), [[1500, 998], [1109, 1597]]);
  const assets = new Map(images.map(i => ['/images/' + i.id, readFileSync(new URL(basename(i.original), directory))]));
  const documents = new Map();
  for (const image of images) documents.set('/piece/' + image.id, await bounded(renderMediaPiece(site, library, { image: image.id, backLabel: image.category, backPath: '/gallery' }, i => '/images/' + i.id, i => '/piece/' + i.id, i => '/ask/' + i.id), 'render'));
  const server = createServer((req, res) => {
    const path = new URL(req.url!, 'http://127.0.0.1').pathname;
    if (documents.has(path)) { res.writeHead(200, { 'Content-Type': 'text/html' }); res.end(documents.get(path)); }
    else if (assets.has(path)) { res.writeHead(200, { 'Content-Type': 'image/webp' }); res.end(assets.get(path)); }
    else { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  try {
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'listen', 5000);
    const origin = `http://127.0.0.1:${(server.address() as { port: number }).port}`;
    let cases = 0;
    await forEachScreen('about:blank', async (page, { size, motion }) => {
      const inspect = async (target: Page) => {
        await bounded(target.route('**/*', route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort()), 'local requests');
        for (const image of images) {
          await target.goto(origin + '/piece/' + image.id, { timeout: 5000, waitUntil: 'load' });
          await target.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 5000 });
          const state = await bounded(target.evaluate(price => {
            const img = document.querySelector('figure img') as HTMLImageElement;
            const title = document.querySelector('h1')!;
            const detail = [...document.querySelectorAll('p')].find(p => p.textContent === price)!;
            const box = (e: Element) => { const r = e.getBoundingClientRect(); return { top: r.top, left: r.left, right: r.right, bottom: r.bottom, width: r.width, height: r.height }; };
            const visible = (element: Element) => {
              for (let node: Element | null = element; node; node = node.parentElement) {
                const style = getComputedStyle(node);
                if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) < .99) return false;
              }
              return true;
            };
            return { width: document.documentElement.scrollWidth, loaded: img.naturalWidth > 0, visible: [img, title, detail].every(visible), fit: getComputedStyle(img).objectFit, boxes: [img, title, detail].map(box), title: title.textContent };
          }, image.piece!.price), 'geometry') as any;
          assert.ok(state.width <= size.width); assert.ok(state.loaded); assert.ok(state.visible); assert.equal(state.fit, 'contain'); assert.equal(state.title, image.title);
          for (const b of state.boxes) assert.ok(b.width > 0 && b.height > 0 && b.top >= 0 && b.left >= 0 && b.bottom <= size.height && b.right <= size.width, JSON.stringify(b));
          for (const words of state.boxes.slice(1)) assert.ok(size.width > size.height ? words.left >= state.boxes[0].right : words.top >= state.boxes[0].bottom);
          cases++;
        }
      };
      await inspect(page);
      const context = await bounded(page.context().browser()!.newContext({ viewport: { width: size.width, height: size.height }, reducedMotion: motion, javaScriptEnabled: false }), 'no JavaScript context');
      try { context.setDefaultTimeout(5000); await inspect(await bounded(context.newPage(), 'no JavaScript page')); }
      finally { await bounded(context.close(), 'context cleanup'); }
    });
    assert.equal(cases, 40);
  } finally {
    server.closeAllConnections();
    if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(error => error ? reject(error) : resolve())), 'server cleanup', 5000);
  }
});
