// Run against an exported public directory. Server is ephemeral and loopback-only.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile, readdir, mkdir, stat, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve, join, extname, sep } from 'node:path';
const [siteArg, baseArg, tools, reportsArg] = process.argv.slice(2);
const site = resolve(siteArg), reports = resolve(reportsArg);
const prefix = baseArg === '/' ? '' : baseArg;
const { chromium } = createRequire(join(resolve(tools), 'resolver.cjs'))('playwright');
const mime = {'.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.webp':'image/webp', '.png':'image/png', '.svg':'image/svg+xml', '.json':'application/json'};
const server = createServer(async (request, response) => {
  try {
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    assert(!prefix || pathname === prefix || pathname.startsWith(prefix + '/'));
    const file = resolve(site, '.' + (pathname.slice(prefix.length) || '/'));
    assert(file === site || file.startsWith(site + sep));
    const target = (await stat(file)).isDirectory() ? join(file, 'index.html') : file;
    response.setHeader('Content-Type', mime[extname(target)] || 'application/octet-stream');
    response.end(await readFile(target));
  } catch {
    response.writeHead(404); response.end('Not found');
  }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
let browser;
try {
  await mkdir(reports, {recursive:true});
  const origin = `http://127.0.0.1:${server.address().port}`;
  const files = (await readdir(site, {recursive:true})).filter(file => file.endsWith('index.html')).sort();
  const routes = files.map(file => '/' + file.slice(0, -'index.html'.length).replaceAll('\\', '/'));
  browser = await chromium.launch({headless:true});
  const context = await browser.newContext({reducedMotion:'reduce'});
  const external = [], errors = [];
  await context.route('**/*', route => {
    if (new URL(route.request().url()).origin === origin) return route.continue();
    external.push(route.request().url()); return route.abort();
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
  const checks = [];
  async function noOverflow(label) {
    const sizes = await page.evaluate(() => ({width:document.documentElement.clientWidth, scroll:document.documentElement.scrollWidth}));
    assert(sizes.scroll <= sizes.width + 1, `${label}: horizontal overflow ${JSON.stringify(sizes)}`);
  }
  for (const width of [320, 375, 768, 1024, 1440]) {
    await page.setViewportSize({width, height:900});
    for (const route of routes) {
      await page.goto(origin + prefix + route, {waitUntil:'networkidle'});
      assert.equal(await page.locator('main').count(), 1, route + ' main landmark');
      assert.equal(await page.locator('body').getAttribute('data-site-surface'), 'public');
      const fonts = await page.evaluate(() => {
        const body = getComputedStyle(document.body).fontFamily;
        const surrounding = [...document.querySelectorAll('header nav a, body > footer a, body > footer p')].map(el => getComputedStyle(el).fontFamily);
        return {body, surrounding};
      });
      assert(fonts.surrounding.length && fonts.surrounding.every(font => font === fonts.body), 'Header/footer fonts should match page text');
      if (route === '/') {
        assert.equal(await page.locator('main img').count(), 0, 'Homepage section pictures should be removed');
        assert.equal(await page.locator('[data-home-statement] a').count(), 0, 'No duplicate statement links');
        const links = page.locator('[data-home-hero="hero.link"] h2 a');
        assert.deepEqual(await links.allTextContents(), ['Wendy Foster Art', 'Wendy Foster Writing']);
        for (const [index, target] of ['/gallery', '/writing'].entries()) {
          assert(await links.nth(index).evaluate(a => a.getBoundingClientRect().height) >= 44);
          await links.nth(index).click();
          await page.waitForLoadState('networkidle');
          assert.equal(new URL(page.url()).pathname.replace(/\/$/, ''), prefix + target);
          await page.goto(origin + prefix + route, {waitUntil:'networkidle'});
        }
      }
      for (const image of await page.locator('img').all()) {
        if (!await image.isVisible()) continue;
        await image.scrollIntoViewIfNeeded();
        await image.evaluate(img => img.decode());
      }
      await noOverflow(`${width} ${route}`);
      const images = await page.locator('.public-art-image, .public-art-detail img, .public-media-figure[data-shape="natural"] img, .thumbnail-grid[data-thumbnail-shape="natural"] img').evaluateAll(images => images.map(img => {
        const box = img.getBoundingClientRect();
        return {src:img.getAttribute('src'), width:box.width, height:box.height, natural:img.naturalWidth/img.naturalHeight, fit:getComputedStyle(img).objectFit};
      }));
      for (const img of images) {
        assert(img.width && img.height && Number.isFinite(img.natural), JSON.stringify(img));
        assert(Math.abs(img.width/img.height - img.natural) < 0.025, `Aspect ratio ${width} ${route}: ${JSON.stringify(img)}`);
      }
      await page.evaluate(() => scrollTo(0, 0));
      // Keyboard-only entry into the content, then into the native mobile menu.
      await page.locator('.public-skip-link').focus();
      await page.keyboard.press('Enter');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'main-content');
      if (width < 1024) {
        const summary = page.locator('[data-public-mobile-menu] summary');
        assert.equal(await summary.locator('a').count(), 0, 'Home link must not be nested in menu toggle');
        await summary.focus(); await page.keyboard.press('Enter');
        assert(await page.locator('[data-public-mobile-menu]').evaluate(el => el.open));
        await noOverflow('Open mobile menu');
        await page.keyboard.press('Tab');
        const focus = await page.evaluate(() => ({tag:document.activeElement.tagName, outline:getComputedStyle(document.activeElement).outlineStyle, width:parseFloat(getComputedStyle(document.activeElement).outlineWidth)}));
        assert.equal(focus.tag, 'A'); assert.equal(focus.outline, 'solid'); assert(focus.width >= 2);
        const targets = await page.locator('[data-public-mobile-menu] nav a').evaluateAll(links => links.map(a => a.getBoundingClientRect().height));
        assert(targets.every(height => height >= 44), 'Mobile links need usable touch targets');
        if (width === 375 && route === '/') await page.screenshot({path:join(reports, 'home-mobile-menu.png')});
        await page.keyboard.press('Escape');
        assert(!await page.locator('[data-public-mobile-menu]').evaluate(el => el.open));
        assert.equal(await page.evaluate(() => document.activeElement.tagName), 'SUMMARY');
      }
      // Capture the resting design, not the browser's programmatic main-focus
      // outline from the preceding keyboard checks. Focus was verified above.
      await page.evaluate(() => { document.activeElement?.blur(); scrollTo(0, 0); });
      await page.mouse.move(0, 0);
      if (width === 375 || width === 1440) {
        const name = route === '/' ? 'home' : route.replace(/^\/+|\/+$/g, '').replaceAll('/', '-');
        await page.screenshot({path:join(reports, `${name}-${width}.png`), fullPage:true});
      }
      // Rem-based 200% text enlargement without shrinking the viewport.
      await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
      await noOverflow(`200% text ${width} ${route}`);
      if (width < 1024) {
        await page.locator('[data-public-mobile-menu] summary').click();
        await noOverflow('200% text mobile menu');
        const overlap = await page.evaluate(() => {
          const brand = document.querySelector('.public-mobile-brand').getBoundingClientRect();
          const menu = document.querySelector('[data-public-mobile-menu] summary').getBoundingClientRect();
          return brand.right > menu.left + 1;
        });
        assert(!overlap, 'Mobile brand overlaps menu at 200% text');
      }
      checks.push({route, width, images:images.length, textEnlargement:'200%'});
    }
  }
  // Public CSS must not leak its sizing into the admin surface.
  await page.goto(origin + prefix + '/', {waitUntil:'networkidle'});
  await page.evaluate(() => { document.body.dataset.siteSurface = 'admin'; });
  assert.equal(await page.evaluate(() => getComputedStyle(document.body).getPropertyValue('--public-space-hero').trim()), '');
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--admin-color-error-text').trim()), '#991b1b');
  assert.deepEqual(external, [], 'Web-safe theme should not request external resources');
  assert.deepEqual(errors, []);
  await writeFile(join(reports, 'browser-report.json'), JSON.stringify({browser:await browser.version(), checks, externalRequests:external, pageErrors:errors, reducedMotion:true, publicCssAdminIsolation:true}, null, 2));
  console.log(`PASS CP6 Chromium: ${checks.length} page/viewport cases, 200% text, image ratios, keyboard menu/escape/focus, local assets; screenshots in ${reports}`);
} finally {
  if (browser) await browser.close();
  await new Promise(resolve => server.close(resolve));
}
