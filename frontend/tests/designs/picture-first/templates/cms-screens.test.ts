import { test } from 'node:test';
import type { Page } from 'playwright';
import type { LibraryImage } from '../../../../src/designs/picture-first/library.ts';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { fromCms, featuredPieces } from '../../../../src/designs/picture-first/cms.ts';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { renderMediaIndex, renderMediaCategory } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory, renderContentContact } from '../../../../src/designs/picture-first/templates/content/index.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';

const fixtureUrl = new URL('../../fixtures/mary/', import.meta.url);
const fixture = JSON.parse(readFileSync(new URL('cms.json', fixtureUrl), 'utf8'));

test('DES-SCR-1 DES-CMS-1: Mary five renderers at every screen and motion, including below-fold content', async () => {
  const { site, library } = fromCms(fixture.site, fixture.pages, fixture.media);
  const selected = featuredPieces(fixture.media, library);
  const imageUrl = (image: LibraryImage) => '/images/' + basename(image.original);
  const category = library.images[0].category;
  const covers = [...new Set(library.images.map(i => i.category))].map(name => ({ name, path: '/gallery/' + name, image: library.images.find(i => i.category === name)!.id }));
  const storyImages = library.images.slice(0, 3);
  const documents = new Map([
    ['/', await renderHome(site, library, { featuredPieces: selected, homeLinkLabel: 'Pastels', homeLinkPath: '/gallery' }, imageUrl)],
    ['/gallery', await renderMediaIndex(site, library, { title: 'Pastels', categories: covers }, imageUrl)],
    ['/category', await renderMediaCategory(site, library, { title: 'Pastels', category }, imageUrl, () => '/contact')],
    ['/contact', await renderContentContact(site, library, { title: 'Contact', image: library.images[0].id, details: [{ label: 'Artist', text: site.name }], emailLink: 'mailto:fixture@example.test' }, imageUrl)],
    ['/story', await renderContentStory(site, library, { title: 'About', sections: storyImages.map((image, i) => ({ number: i + 1, heading: image.title, body: image.alt, image: image.id })), textSections: [{ kind: 'text', heading: 'Below the pictures', body: 'Local story text.' }] }, imageUrl, () => '/document')],
  ]);
  const expected = new Map([
    ['/', selected.map(id => library.images.find(i => i.id === id)!)],
    ['/gallery', covers.map(c => library.images.find(i => i.id === c.image)!)],
    ['/category', library.images.filter(i => i.category === category)],
    ['/contact', [library.images[0]]], ['/story', storyImages],
  ]);
  const assets = new Map(library.images.map(image => [imageUrl(image), readFileSync(new URL(basename(image.original), fixtureUrl))]));
  const server = createServer((req, res) => {
    const path = new URL(req.url!, 'http://127.0.0.1').pathname;
    if (documents.has(path)) { res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(documents.get(path)); }
    else if (assets.has(path)) { res.writeHead(200, { 'Content-Type': 'image/webp' }); res.end(assets.get(path)); }
    else { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  try {
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'server startup', 5000);
    const origin = `http://127.0.0.1:${(server.address() as { port: number }).port}`;
    let cases = 0;
    await forEachScreen('about:blank', async (page, { size, motion }) => {
      cases++;
      await bounded(page.route('**/*', route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort()), 'local routing');
      await bounded(page.addInitScript(() => { Date.now = () => 4000; }), 'readable Home clock');
      for (const [path] of documents) {
        await page.goto(origin + path, { timeout: 5000, waitUntil: 'load' });
        await page.waitForFunction(() => document.images.length > 0 && [...document.images].every(image => image.complete && image.naturalWidth > 0), null, { timeout: 5000 });
        const state = await bounded(page.evaluate(() => ({ width: document.documentElement.scrollWidth, headings: [...document.querySelectorAll('h1,h2')].map(e => e.textContent), alts: [...document.images].map(i => i.alt), slides: document.querySelector('[data-slides]')?.getAttribute('data-slides') })), 'page assertions');
        assert.ok(state.width <= size.width, `${path}: sideways scroll`);
        for (const image of expected.get(path)!) {
          if (path === '/') assert.ok(JSON.parse(state.slides!).some((slide: { title: string }) => slide.title === image.title));
          else assert.ok(state.headings.includes(image.title) || state.alts.includes(image.title));
        }
        if (path === '/') assert.ok(state.headings.includes(expected.get(path)![0].title));
        if (path === '/category' || path === '/story') {
          for (const [index, track] of (await page.locator(path === '/category' ? '[data-gallery-layer]' : '.g-track').all()).entries()) {
            await bounded(track.evaluate((element, index) => { const gallery=element.closest('[data-gallery-track]');const rect = (gallery||element).getBoundingClientRect(); scrollTo(0, scrollY + rect.top + (gallery ? index*innerHeight : (rect.height-innerHeight)/2)); }, index), 'below-fold scroll');
            assert.ok(await bounded(page.evaluate(() => document.documentElement.scrollWidth), 'below-fold width') <= size.width);
          }
          if (path === '/story') {
            assert.equal(await page.locator('.c-text-section h2').textContent({ timeout: 5000 }), 'Below the pictures');
            const inspect = async (target: Page, active: boolean) => {
              for (let i = 0; i < storyImages.length; i++) {
                const track = target.locator('.c-track').nth(i);
                await bounded(track.evaluate(element => { const rect = element.getBoundingClientRect(); scrollTo(0, scrollY + rect.top + (rect.height - innerHeight) / 2); }), 'story scene scroll');
                if (active) await target.waitForFunction(index => [...document.querySelectorAll('.c-track')][index].querySelectorAll('.g-photo,.g-words').length === 2 && [...[...document.querySelectorAll('.c-track')][index].querySelectorAll('.g-photo,.g-words')].every(e => +getComputedStyle(e).opacity > .99), i, { timeout: 5000 });
                const state = await bounded(track.evaluate(element => {
                  const img = element.querySelector('img')!, words = element.querySelector('.g-words')!;
                  const box = (e: Element) => { const r = e.getBoundingClientRect(); return { x: r.x, right: r.right, y: r.y, bottom: r.bottom, width: r.width, height: r.height }; };
                  return { image: box(img), words: box(words), title: words.querySelector('h2')!.textContent, fit: getComputedStyle(img).objectFit, loaded: img.complete && img.naturalWidth > 0, overflow: document.documentElement.scrollWidth, parts: [...element.querySelectorAll('.g-photo,.g-words')].map(e => ({ opacity: +getComputedStyle(e).opacity, transform: getComputedStyle(e).transform })) };
                }), 'story layout');
                assert.equal(state.title, storyImages[i].title); assert.equal(state.fit, 'contain'); assert.ok(state.loaded); assert.ok(state.overflow <= size.width);
                for (const box of [state.image, state.words]) assert.ok(box.width > 0 && box.height > 0 && box.x >= -1 && box.right <= size.width + 1);
                for (const part of state.parts) { assert.ok(part.opacity > .99); if (!active || motion === 'reduce') assert.ok(['none', 'matrix(1, 0, 0, 1, 0, 0)'].includes(part.transform)); }
                if (size.width < size.height) assert.ok(state.image.bottom <= state.words.y + 2);
                else if (i % 2 === 0) assert.ok(state.image.right <= state.words.x + 2);
                else assert.ok(state.words.right <= state.image.x + 2);
              }
              await bounded(target.locator('.c-text-section').evaluate(e => e.scrollIntoView()), 'plain story scroll');
              assert.equal(await target.locator('.c-text-section').evaluate(e => getComputedStyle(e).opacity), '1');
            };
            await inspect(page, true);
            const disabled = await bounded(page.context().browser()!.newContext({ javaScriptEnabled: false, viewport: { width: size.width, height: size.height }, reducedMotion: motion }), 'disabled story context');
            try {
              disabled.setDefaultTimeout(5000);
              const plain = await bounded(disabled.newPage(), 'disabled story page');
              await plain.goto(origin + '/story', { timeout: 5000 });
              await inspect(plain, false);
            } finally { await bounded(disabled.close(), 'disabled story cleanup'); }
          }
        }
      }
    });
    assert.equal(cases, 10);
  } finally {
    server.closeAllConnections();
    if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(error => error ? reject(error) : resolve())), 'server cleanup', 5000);
  }
});
