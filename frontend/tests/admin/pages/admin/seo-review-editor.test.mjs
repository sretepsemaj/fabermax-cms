import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { join, resolve, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { createServer } from 'vite';
import { chromium } from 'playwright';
import { bounded } from '../../../support/picture-first-copies.mjs';

function fixturePages() {
  const pages = [];
  for (const template of ['content', 'contact', 'home', 'media']) {
    for (const marked of [true, false]) {
      const content = template === 'media'
        ? { page_header: { heading: 'Editor page', intro: '' }, source: { mode: 'filtered', collection: 'work' }, links: [] }
        : { schema: 'page.sections.v1', sections: template === 'home' ? [] : [{
          // DES-ONE-5: section pages hold slot sections only.
          id: 'first', type: 'slot_section', layout: 'slot_section.text',
          content: { source: '<section></section>', css: '', slots: [{ name: 'title', kind: 'text' }, { name: 'body', kind: 'rich_text' }],
            values: { title: 'First section', body: 'Original paragraph' } },
        }] };
      pages.push({
        id: pages.length + 1, title: 'Editor page', template, path: template === 'home' ? '/' : '/editor',
        published: true, show_in_nav: false, nav_label: null, nav_order: null, nav_parent_id: null,
        seo_title: 'SEO stays', seo_description: 'Description stays', seo_unchecked: marked, content,
        created_at: '2026-01-01', updated_at: '2026-01-01', fixtureCase: `${template}-${marked ? 'marked' : 'unmarked'}`,
      });
    }
  }
  const legacy = { ...pages[0], id: 9, fixtureCase: 'legacy' };
  delete legacy.seo_unchecked;
  return [...pages, legacy];
}

test('private getAdminPage feeds the compiled editor; only a checked review box reaches the actual update action', { timeout: 240000 }, async () => {
  const tmp = mkdtempSync('/tmp/seo-review-editor-'), root = join(tmp, 'frontend');
  const originalFetch = globalThis.fetch, oldApi = process.env.API_BASE_URL;
  let vite, browser;
  try {
    cpSync(fileURLToPath(new URL('../../../../', import.meta.url)), root, {
      recursive: true, filter: path => !['node_modules', 'dist', '.astro', '.git'].includes(path.split('/').at(-1)),
    });
    mkdirSync(join(tmp, 'home'));
    mkdirSync(join(root, '.review-src/pages'), { recursive: true });
    const env = { ...process.env, HOME: join(tmp, 'home'), ASTRO_TELEMETRY_DISABLED: '1', XDG_CACHE_HOME: join(tmp, 'cache') };
    const raw = fixturePages(), patches = [];
    process.env.API_BASE_URL = 'http://backend.invalid/api/';
    globalThis.fetch = async (input, init = {}) => {
      const request = new Request(input, init), url = new URL(request.url);
      assert.equal(url.origin, 'http://backend.invalid');
      if (url.pathname === '/api/admin/v1/pages' && request.method === 'GET') {
        return Response.json({ ok: true, data: { items: raw } });
      }
      const match = /^\/api\/admin\/v1\/pages\/(\d+)$/.exec(url.pathname);
      assert.ok(match, `Unexpected network request ${url.href}`);
      const page = raw.find(item => item.id === Number(match[1]));
      assert.ok(page);
      if (request.method === 'PATCH') {
        assert.equal(request.headers.get('cookie'), 'session=synthetic');
        const payload = await request.json();
        patches.push(payload);
        return Response.json({ ok: true, data: { page: { ...page, ...payload } } });
      }
      assert.equal(request.method, 'GET');
      return Response.json({ ok: true, data: { page } });
    };
    vite = await bounded(createServer({
      root, configFile: false, envFile: false, cacheDir: join(tmp, 'api-vite'), logLevel: 'error',
      server: { middlewareMode: true, watch: null, ws: false, hmr: false },
    }), 'Vite start');
    const api = await bounded(vite.ssrLoadModule('/src/admin/pages/admin/api.ts'), 'admin API');
    const { normalizeCmsPage } = await bounded(vite.ssrLoadModule('/src/admin/pages/core/normalize.ts'), 'public normalizer');
    const { POST } = await bounded(vite.ssrLoadModule('/src/pages/admin/action/pages/update.ts'), 'update action');
    const pages = [];
    const listed = await bounded(api.getAdminPages(), 'admin list');
    for (const item of raw) {
      const loaded = await bounded(api.getAdminPage(item.id), 'admin detail');
      assert.equal(loaded.seo_unchecked, item.seo_unchecked === true);
      assert.equal(listed.find(page => page.id === item.id).seo_unchecked, loaded.seo_unchecked);
      assert.equal(Object.hasOwn(normalizeCmsPage(item), 'seo_unchecked'), false);
      pages.push({ ...loaded, fixtureCase: item.fixtureCase });
    }
    writeFileSync(join(root, '.review-src/pages.json'), JSON.stringify(pages));
    cpSync(new URL('./seo-review-editor.astro.txt', import.meta.url), join(root, '.review-src/pages/[case].astro'));
    writeFileSync(join(root, '.review-src/settings.ts'), `export async function loadAdminSiteConfig(){return {identity:{site_name:'Synthetic studio'},seo_defaults:{}}}`);
    writeFileSync(join(root, '.review-src/drawing.ts'), `export async function editorDrawingNotice(){return null}`);
    const boundaries = [
      [join(root, 'src/admin/site-settings/admin/ssr'), join(root, '.review-src/settings.ts')],
      [join(root, 'src/admin/pages/admin/ssr/drawing'), join(root, '.review-src/drawing.ts')],
    ];
    writeFileSync(join(root, '.review.config.mjs'), `import {resolve,dirname} from 'node:path';const boundaries=new Map(${JSON.stringify(boundaries)});export default {output:'static',srcDir:'.review-src',outDir:'.review-dist',publicDir:'.empty',cacheDir:${JSON.stringify(join(tmp, 'astro'))},vite:{cacheDir:${JSON.stringify(join(tmp, 'build-vite'))},plugins:[{name:'offline-settings-and-diagnostics',enforce:'pre',resolveId(id,importer){if(importer&&(id.startsWith('.')||id.startsWith('/')))return boundaries.get(resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,''));}}]}};`);
    const build = spawnSync(process.execPath, [join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js'), 'build', '--config', './.review.config.mjs'], {
      cwd: root, env, timeout: 150000, encoding: 'utf8', maxBuffer: 20 * 1024 * 1024,
    });
    assert.ifError(build.error);
    assert.equal(build.status, 0, build.stdout + build.stderr);
    browser = await chromium.launch({ timeout: 10000 });
    const context = await bounded(browser.newContext(), 'browser context');
    context.setDefaultTimeout(5000);
    context.setDefaultNavigationTimeout(10000);
    const dist = join(root, '.review-dist');
    await bounded(context.route('**/*', async route => {
      const url = new URL(route.request().url());
      let file, body;
      try {
        assert.equal(url.origin, 'http://fixture.test');
        file = resolve(dist, '.' + decodeURIComponent(url.pathname) + (url.pathname.endsWith('/') ? 'index.html' : ''));
        assert.ok(file.startsWith(dist + '/'));
        body = readFileSync(file);
      } catch {
        await route.fulfill({ status: 404, body: '' });
        return;
      }
      await route.fulfill({ status: 200, body, contentType: extname(file) === '.js' ? 'text/javascript' : extname(file) === '.css' ? 'text/css' : 'text/html' });
    }), 'offline files');
    const tab = await bounded(context.newPage(), 'browser page'), errors = [];
    tab.on('pageerror', error => errors.push(error.message));
    async function entries() {
      return bounded(tab.evaluate(() => {
        const form = document.querySelector('form[action="/admin/action/pages/update"]');
        form.addEventListener('submit', event => event.preventDefault(), { once: true });
        form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
        return [...new FormData(form).entries()].map(([key, value]) => [key, String(value)]);
      }), 'actual form data');
    }
    async function save(fields) {
      const body = new FormData();
      for (const [key, value] of fields) body.append(key, value);
      const url = new URL('http://fixture.test/admin/action/pages/update'), before = patches.length;
      const response = await bounded(POST({
        request: new Request(url, { method: 'POST', body, headers: { cookie: 'session=synthetic' } }), url,
        redirect: (location, status) => new Response(null, { status, headers: { location } }),
      }), 'real action');
      assert.equal(response.status, 303);
      assert.equal(patches.length, before + 1);
      const payload = patches.at(-1);
      assert.equal(payload.title, 'Editor page');
      assert.equal(payload.seo_title, 'SEO stays');
      assert.equal(payload.seo_description, 'Description stays');
      assert.equal(Object.hasOwn(payload, 'seo_unchecked'), false);
      return payload;
    }
    for (const page of pages) {
      await tab.goto(`http://fixture.test/${page.fixtureCase}/`, { waitUntil: 'load', timeout: 10000 });
      await bounded(tab.evaluate(() => document.querySelectorAll('details').forEach(details => details.open = true)), 'open editor');
      const box = tab.getByRole('checkbox', { name: "I've checked this page's SEO", exact: true });
      assert.equal(await box.count(), page.seo_unchecked ? 1 : 0, page.fixtureCase);
      assert.equal(await tab.locator('input[name="seo_checked"]').count(), page.seo_unchecked ? 1 : 0);
      const original = await entries();
      assert.equal(original.some(([key]) => key === 'seo_checked'), false);
      assert.equal(Object.hasOwn(await save(original), 'seo_checked'), false);
      if (page.seo_unchecked) {
        assert.equal(await box.isChecked(), false);
        assert.equal(await box.getAttribute('value'), 'true');
        if (page.template === 'content') {
          await tab.locator('[data-section-editor-card] textarea').first().fill('Changed paragraph only');
          const changed = await save(await entries());
          assert.ok(JSON.stringify(changed.content).includes('Changed paragraph only'));
          assert.equal(Object.hasOwn(changed, 'seo_checked'), false);
        }
        await box.check();
        assert.equal((await save(await entries())).seo_checked, true);
        await box.uncheck();
        assert.equal(Object.hasOwn(await save(await entries()), 'seo_checked'), false);
      }
      assert.equal(Object.hasOwn(await save([...await entries(), ['seo_checked', 'false']]), 'seo_checked'), false);
    }
    assert.deepEqual(errors, []);
    await bounded(context.close(), 'context close');
  } finally {
    globalThis.fetch = originalFetch;
    if (oldApi === undefined) delete process.env.API_BASE_URL; else process.env.API_BASE_URL = oldApi;
    if (browser) await bounded(browser.close(), 'browser close');
    if (vite) await bounded(vite.close(), 'Vite close');
    rmSync(tmp, { recursive: true, force: true });
  }
});
