import test from 'node:test';
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { gridFixture, gridSvg } from './gallery-all-fixture.ts';

test('DES-GAL-3 DES-GAL-4: five screens, both motion preferences and JavaScript off; whole ordered images and accessible switches', { timeout: 120000 }, async () => {
  const data = gridFixture(), docs = new Map<string, string>();
  for (const path of ['/work/studies', '/work/studies/all', '/work/studies/study-0']) {
    const r = await renderSitePage({ ...data, path }); assert.equal(r.kind, 'page'); if (r.kind === 'page') docs.set(path, r.html);
  }
  data.pages[2].content.show_page_header = false;
  const hidden = await renderSitePage({ ...data, path: '/work/studies' }); if (hidden.kind === 'page') docs.set('/hidden', hidden.html);
  const browser = await chromium.launch({ headless: true, timeout: 15000, args: ['--no-sandbox'] });
  const geometry = new Map<number, unknown>();
  try {
    for (const [index, viewport] of TESTED_SIZES.entries()) for (const reducedMotion of ['no-preference', 'reduce'] as const) for (const javaScriptEnabled of [true, false]) {
      const context = await browser.newContext({ viewport, reducedMotion, javaScriptEnabled }); context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
      try {
        await context.route('**/*', async route => {
          const path = new URL(route.request().url()).pathname, doc = docs.get(path), image = data.media.find(m => m.file_path === path);
          await route.fulfill(doc ? { status: 200, contentType: 'text/html', body: doc } : image ? { status: 200, contentType: 'image/svg+xml', body: gridSvg(image.width, image.height) } : { status: 404, body: '' });
        });
        const tab = await context.newPage();
        const switchBox = async (name: string, target: string, count: number) => {
          const link = tab.getByRole('link', { name, exact: true }); assert.equal(await link.count(), 1); assert.equal(await link.getAttribute('href'), target); assert.equal(await link.getAttribute('title'), name); assert.equal(await link.innerText(), ''); assert.equal(await link.locator('svg rect').count(), count);
          const box = await link.boundingBox(); assert.ok(box && box.width >= 44 && box.height >= 44 && box.x >= 0 && box.y >= 0 && box.x + box.width <= viewport.width && box.y + box.height <= viewport.height);
          assert.equal(await link.evaluate(e => { const a = e.getBoundingClientRect(); return [...document.querySelectorAll('h1,header a,main img')].some(n => { const b = n.getBoundingClientRect(); return b.width > 2 && b.height > 2 && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top; }); }), false);
          await link.focus(); assert.ok(await link.evaluate(e => getComputedStyle(e).outlineStyle !== 'none'));
          return box;
        };
        await tab.goto('https://grid.test/work/studies/all', { waitUntil: 'load' });
        const back = await switchBox('Back to the gallery', '/work/studies', 1);
        const tiles = tab.locator('main a'); assert.equal(await tiles.count(), 12);
        for (const [i, m] of data.media.entries()) {
          const tile = tiles.nth(i); assert.equal(await tile.getAttribute('href'), '/work/studies/' + m.slug); assert.equal(await tile.innerText(), m.title);
          await tile.scrollIntoViewIfNeeded();
          await tab.waitForFunction(i => { const image = document.querySelectorAll<HTMLImageElement>('main img')[i]; return image.complete && image.naturalWidth > 0; }, i, { timeout: 5000 });
          const image = tile.locator('img'); assert.equal(await image.getAttribute('width'), String(m.width)); assert.equal(await image.getAttribute('height'), String(m.height)); if (i >= 4) assert.equal(await image.getAttribute('loading'), 'lazy');
          const b = await image.boundingBox(), title = await tile.locator('span').boundingBox(); assert.ok(b && title && Math.abs(b.width / b.height - m.width / m.height) < .01 && title.y >= b.y + b.height);
          assert.deepEqual(await image.evaluate(e => { const s = getComputedStyle(e); return [s.opacity, s.animationName, s.objectFit]; }), ['1', 'none', 'contain']);
        }
        await tab.evaluate(() => scrollTo(0, 0));
        const boxes = await tiles.evaluateAll(es => es.map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]; }));
        const columns = [1, 2, 2, 3, 4][index]; assert.equal(boxes.filter(b => b[1] === boxes[0][1]).length, columns);
        if (!geometry.has(index)) geometry.set(index, boxes); else assert.deepEqual(boxes, geometry.get(index));
        assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        await tiles.first().click(); await tab.waitForURL('**/study-0'); await tab.goBack({ waitUntil: 'load' }); assert.ok(tab.url().endsWith('/all'));
        for (const path of ['/work/studies', '/hidden']) { await tab.goto('https://grid.test' + path, { waitUntil: 'load' }); assert.deepEqual(await switchBox('View all pictures', '/work/studies/all', 4), back); }
      } finally { await context.close(); }
    }
  } finally { await browser.close(); }
});
