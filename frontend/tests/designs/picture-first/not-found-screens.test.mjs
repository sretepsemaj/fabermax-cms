import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { basename, resolve } from 'node:path';
import { chromium } from 'playwright';
import { astro, bounded, notFound, root, start } from '../../support/picture-first-copies.mjs';

test('DES-ALL-1 DES-SCR-1 real missing and failed pages have Picture First chrome on five screens', { timeout: 180000 }, async () => {
  const h = await start(false); let browser;
  try {
    const { state: s, site } = h;
    const documents = new Map();
    let response = await h.respond(astro(s.host, '/never-existing-address'), site, '/never-existing-address');
    assert.ok(response, 'a missing address must not return null to Classic');
    let html = await response.text(); notFound(response, html); documents.set('/missing', html);
    const about = s.pages.find(page => page.path === '/about'); assert.ok(about);
    about.content = { schema: 'page.sections.v1', sections: [{ id: 'unsupported-for-acceptance', type: 'slot_section', layout: 'slot_section.fas_unknown', content: { values: {} } }] };
    response = await h.respond(); assert.ok(response, 'a real MappingError without a copy must not return null');
    html = await response.text(); notFound(response, html); documents.set('/failed', html);
    const kept = { html: '<!doctype html><html><body>Old published copy</body></html>', drawn_at: '2026-01-02T03:04:05Z' };
    s.kept.set(s.host + '|/about', kept);
    about.published = false;
    const reads = s.gets.length;
    response = await h.respond(); assert.ok(response); notFound(response, await response.text()); assert.equal(s.gets.length, reads, 'unpublished page must not use its old copy');
    s.pages = s.pages.filter(page => page.path !== '/about');
    response = await h.respond(); assert.ok(response); notFound(response, await response.text()); assert.equal(s.gets.length, reads, 'deleted page must not use its old copy');
    browser = await bounded(chromium.launch({ headless: true, args: ['--no-sandbox'], timeout: 15000 }), 'Chromium launch', 20000);
    const sizes = [[390,844],[844,390],[820,1180],[1180,820],[1440,900]];
    let cases = 0;
    for (const [width, height] of sizes) for (const reducedMotion of ['no-preference', 'reduce']) {
      const context = await bounded(browser.newContext({ viewport: { width, height }, reducedMotion }), 'browser context');
      try {
        await bounded(context.route('**/*', async route => {
          const url = new URL(route.request().url());
          if (url.origin !== 'http://fixture.test') { await route.fulfill({ status: 404, body: '' }); return; }
          if (documents.has(url.pathname)) { await route.fulfill({ contentType: 'text/html', body: documents.get(url.pathname) }); return; }
          // Read before replying. Missing optional fixture assets get a safe 404.
          let body;
          try { body = readFileSync(resolve(root, 'tests/designs/fixtures/mary', basename(url.pathname))); }
          catch { await route.fulfill({ status: 404, body: '' }); return; }
          await route.fulfill({ contentType: 'image/webp', body });
        }), 'fixture routes');
        const page = await bounded(context.newPage(), 'browser page'); page.setDefaultTimeout(5000); page.setDefaultNavigationTimeout(10000);
        const errors = []; page.on('pageerror', error => errors.push(error.message));
        for (const path of documents.keys()) {
          await page.goto('http://fixture.test' + path, { waitUntil: 'load', timeout: 10000 });
          assert.ok(await bounded(page.getByRole('heading', { name: 'Page not found', exact: true }).isVisible(), 'visible heading'));
          const info = await bounded(page.evaluate(() => ({ overflow: document.documentElement.scrollWidth > innerWidth + 1, header: !!document.querySelector('header.s-head'), footer: !!document.querySelector('footer.s-foot'), home: [...document.querySelectorAll('a[href="/"]')].some(a => { const r = a.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(a).visibility !== 'hidden'; }), body: document.body.innerText })), 'not-found geometry');
          assert.equal(info.overflow, false, `${width}x${height}/${reducedMotion}/${path}`);
          assert.ok(info.header && info.footer && info.home); assert.match(info.body, /Page not found/); assert.ok(info.body.includes(site.identity.site_name));
        }
        assert.deepEqual(errors, []); cases++;
      } finally { await bounded(context.close(), 'context close'); }
    }
    assert.equal(cases, 10);
  } finally { if (browser) await bounded(browser.close(), 'browser close'); await h.close(); }
});
