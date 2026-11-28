import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { bounded, forEachScreen } from './screens/screen-helper.ts';

const fixtures = new URL('../fixtures/mary/', import.meta.url);
const fixture = JSON.parse(readFileSync(new URL('cms-live.json', fixtures), 'utf8'));

test('DES-SCR-1 DES-MAP-4: live Mary About Contact at ten screen/motion cases', { timeout: 120000 }, async () => {
  const documents = new Map<string, string>();
  const expected = new Map<string, { text: string[]; links: string[] }>();
  for (const path of ['/about', '/contact']) {
    const result = await bounded(renderSitePage({ ...fixture, path, imageUrl: (path: string) => '/images/' + basename(path) }), 'mapping');
    assert.equal(result.kind, 'page'); if (result.kind === 'page') documents.set(path, result.html);
    const text: string[] = [], links: string[] = [];
    for (const section of fixture.pages.find((p: any) => p.path === path).content.sections) {
      const v = section.content.values;
      const visit = (value: any) => {
        if (!value || typeof value !== 'object') return;
        for (const [key, item] of Object.entries(value)) {
          if (['title', 'intro', 'story', 'body', 'heading', 'question', 'answer', 'text', 'label'].includes(key) && typeof item === 'string' && item.trim()) text.push(...item.split('\n\n'));
          else if (!['image', 'photo'].includes(key)) visit(item);
        }
      };
      visit(v);
      for (const entry of v.links ?? []) { const link = entry.link ?? entry; text.push(link.label); links.push(link.href); }
      for (const key of ['email', 'phone']) if (v[key]) text.push(v[key].label);
      if (v.email) links.push(v.email.href);
    }
    expected.set(path, { text, links });
  }
  const assets = new Map(['portrait.webp', 'contact.webp', 'chaco-sereis-no-78.webp', 'soft-hues-near-gallup-640.webp', 'desert-greens-no-14.webp'].map(name => ['/images/' + name, readFileSync(new URL(name, fixtures))]));
  const server = createServer((req, res) => {
    const path = new URL(req.url!, 'http://127.0.0.1').pathname;
    if (documents.has(path)) { res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(documents.get(path)); }
    else if (assets.has(path)) { res.writeHead(200, { 'Content-Type': 'image/webp' }); res.end(assets.get(path)); }
    else { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  try {
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'server startup');
    const origin = `http://127.0.0.1:${(server.address() as { port: number }).port}`;
    let cases = 0;
    await forEachScreen('about:blank', async (page, { size }) => {
      cases++;
      await bounded(page.route('**/*', route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort()), 'local requests');
      for (const [path] of documents) {
        await page.goto(origin + path, { timeout: 5000, waitUntil: 'load' });
        await page.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 5000 });
        const state = await bounded(page.evaluate(() => ({ width: document.documentElement.scrollWidth, text: document.body.textContent!, links: [...document.querySelectorAll('a')].map(a => a.getAttribute('href')), images: document.images.length })), 'assertions');
        assert.ok(state.width <= size.width, path);
        assert.equal(state.images, path === '/about' ? 4 : 1);
        for (const text of expected.get(path)!.text) assert.ok(state.text.includes(text), text);
        for (const link of expected.get(path)!.links) assert.ok(state.links.includes(link), link);
        for (const section of await bounded(page.locator('section').all(), 'text sections')) {
          await bounded(section.evaluate(element => element.scrollIntoView()), 'below-fold scroll');
          const state = await bounded(section.evaluate(element => ({ width: document.documentElement.scrollWidth, opacity: getComputedStyle(element).opacity, height: element.getBoundingClientRect().height })), 'below-fold assertions');
          assert.ok(state.width <= size.width); assert.equal(state.opacity, '1'); assert.ok(state.height > 0);
        }
      }
    });
    assert.equal(cases, 10);
  } finally {
    server.closeAllConnections();
    if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(error => error ? reject(error) : resolve())), 'server shutdown');
  }
});
