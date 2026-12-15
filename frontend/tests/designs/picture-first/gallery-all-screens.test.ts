import test from 'node:test';
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { renderNotFound } from '../../../src/designs/picture-first/templates/not-found.ts';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { gridFixture, gridSvg } from './gallery-all-fixture.ts';

// Bound each screen independently: the complete matrix can exceed one test's
// deadline when Node runs the other browser test files concurrently.
for (const [index, viewport] of TESTED_SIZES.entries()) test(`DES-GAL-3 DES-GAL-4: ${viewport.width}x${viewport.height}, both motion preferences and JavaScript off; whole ordered images and accessible switches`, { timeout: 120000 }, async () => {
  const data = gridFixture(), docs = new Map<string, string>();
  data.pages[4].show_in_nav = true;
  data.pages.push({ ...data.pages[4], id: 6, path: '/about', title: 'About', template: 'content' });
  docs.set('/missing', renderNotFound({ ...data, path: '/missing' }));
  for (const path of ['/', '/work', '/about', '/contact', '/work/empty', '/work/studies', '/work/studies/all', '/work/studies/study-0']) {
    const r = await renderSitePage({ ...data, path }); assert.equal(r.kind, 'page'); if (r.kind === 'page') docs.set(path, r.html);
  }
  data.pages[2].content.show_page_header = false;
  const hidden = await renderSitePage({ ...data, path: '/work/studies' }); if (hidden.kind === 'page') docs.set('/hidden', hidden.html);
  const browser = await chromium.launch({ headless: true, timeout: 15000, args: ['--no-sandbox'] });
  const geometry = new Map<number, unknown>();
  try {
    for (const reducedMotion of ['no-preference', 'reduce'] as const) for (const javaScriptEnabled of [true, false]) for (const colorScheme of ['light', 'dark'] as const) {
      const context = await browser.newContext({ viewport, reducedMotion, javaScriptEnabled, colorScheme }); context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
      try {
        await context.route('**/*', async route => {
          const path = new URL(route.request().url()).pathname, doc = docs.get(path), image = data.media.find(m => m.file_path === path);
          await route.fulfill(doc ? { status: 200, contentType: 'text/html', body: doc } : image ? { status: 200, contentType: 'image/svg+xml', body: gridSvg(image.width, image.height) } : { status: 404, body: '' });
        });
        const tab = await context.newPage();
        const switchBox = async (name: string, target: string, count: number) => {
          const link = tab.getByRole('link', { name, exact: true }); assert.equal(await link.count(), 1); assert.equal(await link.getAttribute('href'), target); assert.equal(await link.getAttribute('title'), name); assert.equal(await link.innerText(), ''); assert.equal(await link.locator('svg rect').count(), count);
          const box = await link.boundingBox(); assert.ok(box && box.width >= 44 && box.height >= 44 && box.x >= 0 && box.y >= 0 && box.x + box.width <= viewport.width && box.y + box.height <= viewport.height);
          assert.equal(await link.evaluate(e => e.parentElement?.matches('nav.s-nav') && e === e.parentElement.lastElementChild && !e.closest('details') && !e.classList.contains('wide')), true);
          const noOverlap = async () => assert.equal(await link.evaluate(e => { const a = e.getBoundingClientRect(); return [...document.querySelectorAll('h1,header a,header summary,main img')].filter(n => n !== e && !n.closest('details:not([open]) .s-menu')).some(n => { const b = n.getBoundingClientRect(); return b.width > 2 && b.height > 2 && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top; }); }), false);
          await noOverlap();
          assert.ok(await link.evaluate(e => {
            const nav = e.parentElement!, text = [...nav.querySelectorAll('.wide, summary')];
            const positions = () => text.map(n => n.getBoundingClientRect()).filter(r => r.height > 0).map(r => r.y);
            const padded = positions(); e.remove(); const unpadded = positions(); nav.append(e);
            return padded.length === unpadded.length && padded.every((y, i) => Math.abs(y - unpadded[i]) < .1);
          }), 'target padding must not displace nav writing vertically');
          assert.equal(await link.locator('svg').getAttribute('viewBox'), '0 0 20 20');
          const colour = await link.evaluate(e => getComputedStyle(e).color);
          assert.equal(colour, await tab.locator('.s-nav .s-menu a').last().evaluate(e => getComputedStyle(e).color));
          for (const rect of await link.locator('rect').all()) {
            assert.equal(await rect.getAttribute('fill'), 'none'); assert.equal(await rect.getAttribute('stroke'), 'currentColor');
            assert.deepEqual(await rect.evaluate(e => [getComputedStyle(e).fill, getComputedStyle(e).stroke]), ['none', colour]);
            const stroke = await rect.evaluate(e => parseFloat(getComputedStyle(e).strokeWidth)); assert.ok(stroke >= 1 && stroke <= 2);
          }
          const scale = await link.evaluate(e => e.querySelector('svg')!.getBoundingClientRect().height / parseFloat(getComputedStyle(e.closest('nav')!).fontSize)); assert.ok(scale >= .7 && scale <= 1.7);
          if (viewport.width === 390) {
            const menu = tab.locator('.s-nav summary'), mb = await menu.boundingBox();
            assert.ok(mb && box.x >= mb.x + mb.width && Math.abs(box.y + box.height / 2 - mb.y - mb.height / 2) < 8);
            await menu.click(); assert.ok(await link.isVisible()); await noOverlap(); assert.deepEqual(await link.boundingBox(), box); await menu.click();
          }
          await link.hover(); assert.equal(await link.evaluate(e => getComputedStyle(e).color), colour);
          await link.focus(); assert.ok(await link.evaluate(e => document.activeElement === e && getComputedStyle(e).outlineStyle !== 'none'));
          assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
          assert.doesNotMatch(await tab.content(), /Ask about this piece|g-view-row/);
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
        for (const path of ['/work/studies', '/hidden']) {
          await tab.goto('https://grid.test' + path, { waitUntil: 'load' }); assert.deepEqual(await switchBox('View all pictures', '/work/studies/all', 4), back);
          if (path === '/hidden') { assert.equal(await tab.locator('h1').innerText(), 'Studies'); assert.ok(await tab.locator('h1').evaluate(e => e.getBoundingClientRect().height <= 1)); }
        }
        for (const path of ['/', '/work', '/about', '/contact', '/work/empty', '/work/studies/study-0', '/missing']) {
          await tab.goto('https://grid.test' + path, { waitUntil: 'load' });
          assert.equal(await tab.locator('a.g-view').count(), 0); assert.doesNotMatch(await tab.content(), /Ask about this piece/);
          assert.ok(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        }
      } finally { await context.close(); }
    }
  } finally { await browser.close(); }
});
