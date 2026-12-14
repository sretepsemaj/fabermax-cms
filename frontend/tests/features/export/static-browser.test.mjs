import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { resolve, extname, sep } from 'node:path';
import { chromium } from 'playwright';

// The backend real-build test supplies this disposable static artifact, not a CMS.
test('DES-ALL-4 real exported pages and five-screen 404 have no CMS dependency', {
  timeout: 80000, skip: !process.env.PICTURE_FIRST_TEST_REPO,
}, async () => {
  const repo = resolve(process.env.PICTURE_FIRST_TEST_REPO), paths = JSON.parse(process.env.PICTURE_FIRST_TEST_PATHS);
  const origin = 'https://static.example', base = '/folio';
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'], timeout: 15000 });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
    const forbidden = [], errors = [];
    const artifact = async route => {
      const url = new URL(route.request().url());
      if (url.origin !== origin || /\/(?:api|internal)(?:\/|$)/.test(url.pathname) || !url.pathname.startsWith(base + '/')) {
        forbidden.push(url.href); return route.fulfill({ status: 404, body: '' });
      }
      let relative = decodeURIComponent(url.pathname.slice(base.length));
      if (relative.endsWith('/')) relative += 'index.html';
      else if (!extname(relative)) relative += '/index.html';
      const file = resolve(repo, '.' + relative);
      let body;
      try { if (!file.startsWith(repo + sep)) throw Error('outside fixture'); body = readFileSync(file); }
      catch { return route.fulfill({ status: 404, body: '' }); }
      const contentType = ({ '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg' })[extname(file)] || 'text/html';
      return route.fulfill({ status: 200, contentType, body });
    };
    await context.route('**/*', artifact);
    const page = await context.newPage(); page.on('pageerror', error => errors.push(error.message));
    for (const path of paths) {
      await page.goto(origin + base + (path === '/' ? '/' : path + '/'), { waitUntil: 'load' });
      assert.equal(await page.locator('header.s-head,header.h-head').count(), 1, path);
      const canonical = await page.locator('link[rel="canonical"]').getAttribute('href');
      assert.equal(new URL(canonical).origin, origin); assert.ok(new URL(canonical).pathname.startsWith(base + '/'));
      for (const ref of await page.locator('a[href],img[src]').evaluateAll(elements => elements.map(e => ({ image: e.tagName === 'IMG', value: e.getAttribute(e.tagName === 'IMG' ? 'src' : 'href') })))) {
        if (!ref.value || /^(?:#|mailto:|tel:|data:)/i.test(ref.value)) continue;
        const target = new URL(ref.value, page.url()); if (target.origin !== origin) continue;
        assert.ok(target.pathname.startsWith(base + '/'), ref.value);
        const file = resolve(repo, decodeURIComponent(target.pathname.slice(base.length)).replace(/^\//, ''));
        assert.ok(existsSync(file) || (!ref.image && (existsSync(resolve(file, 'index.html')) || existsSync(file + '.html'))), ref.value);
      }
    }
    for (const [width, height] of [[390, 844], [844, 390], [820, 1180], [1180, 820], [1440, 900]]) for (const reducedMotion of ['no-preference', 'reduce']) {
      await page.setViewportSize({ width, height }); await page.emulateMedia({ reducedMotion });
      await page.goto(origin + base + '/404.html', { waitUntil: 'load' });
      assert.ok(await page.getByRole('heading', { name: 'Page not found', exact: true }).isVisible());
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      assert.equal(await page.locator('footer.s-foot').count(), 1);
      assert.ok(await page.locator('a[href="/folio/"]').count());
    }
    assert.deepEqual(forbidden, []); assert.deepEqual(errors, []);
    await context.close();
    // DES-GAL-3: browse the actual built grid with scripting disabled, then Back.
    const gridPath = paths.find(path => path.endsWith('/all'));
    assert.ok(gridPath, 'the build test must supply a grid artifact');
    const still = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 1440, height: 900 } });
    still.setDefaultTimeout(5000); still.setDefaultNavigationTimeout(10000);
    try {
      await still.route('**/*', artifact);
      const grid = await still.newPage();
      await grid.goto(origin + base + gridPath + '/', { waitUntil: 'load' });
      const first = grid.locator('main.g-all a').first();
      assert.ok(await first.isVisible());
      const title = await first.innerText(), target = await first.getAttribute('href');
      await first.click(); await grid.waitForURL(origin + target);
      assert.equal(await grid.locator('main h1').innerText(), title);
      await grid.goBack({ waitUntil: 'load' });
      assert.ok(await grid.getByRole('link', { name: 'Back to the gallery', exact: true }).isVisible());
      assert.deepEqual(forbidden, []);
    } finally { await still.close(); }
  } finally { await browser.close(); }
});
