import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { resolve, join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { chromium } from 'playwright';
import { bounded } from '../../../support/picture-first-copies.mjs';
import { cases, sentence, stamp, generic } from '../../../support/drawing-admin.mjs';

test('DES-ALL-2: real editor and Pages list diagnose once per published page with shared server inputs', { timeout: 240000 }, async () => {
  const tmp = mkdtempSync('/tmp/drawing-notices-'), root = join(tmp, 'frontend'), dist = join(root, '.drawing-dist');
  cpSync(fileURLToPath(new URL('../../../../', import.meta.url)), root, { recursive: true, filter: path => !['node_modules', 'dist', '.astro', '.git'].includes(path.split('/').at(-1)) });
  mkdirSync(join(tmp, 'home')); mkdirSync(join(root, '.drawing-src/pages'), { recursive: true });
  cpSync(new URL('./drawing-editor.astro.txt', import.meta.url), join(root, '.drawing-src/pages/[case].astro'));
  const journal = join(tmp, 'journal'); writeFileSync(journal, '');
  const real = join(root, 'src/designs/picture-first/site.ts'), wrapper = join(root, '.drawing-src/site.ts');
  writeFileSync(wrapper, `import {renderSitePage as actual} from ${JSON.stringify(real)}; export * from ${JSON.stringify(real)}; import {record} from '../tests/support/drawing-admin.mjs'; export async function renderSitePage(input){record({type:'draw',path:input.path});return actual(input);}`);
  writeFileSync(join(root, '.drawing.config.mjs'), `import {resolve,dirname} from 'node:path'; const target=${JSON.stringify(real.replace(/\.ts$/, ''))},wrapper=${JSON.stringify(wrapper)};export default {output:'static',site:'http://fixture.test',srcDir:'.drawing-src',publicDir:'.empty',outDir:'.drawing-dist',build:{concurrency:1},vite:{cacheDir:${JSON.stringify(join(tmp, 'cache'))},plugins:[{name:'observe-real-draws',enforce:'pre',resolveId(id,importer){if(!importer||importer.split('?')[0]===wrapper)return;if((id.startsWith('.')||id.startsWith('/'))&&resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'')===target)return wrapper;}}]}};`);
  const env = { ...process.env, API_BASE_URL: 'http://backend.invalid:4200/api/', DRAWING_JOURNAL: journal, ASTRO_TELEMETRY_DISABLED: '1', HOME: join(tmp, 'home'), XDG_CACHE_HOME: join(tmp, 'cache') };
  for (const key of ['CMS_EXPORT_SNAPSHOT_DIR', 'CMS_LOCAL_DEMO', 'CMS_EXPORT_SRC_DIR', 'CMS_EXPORT_OUT_DIR', 'CMS_EXPORT_PUBLIC_DIR']) delete env[key];
  let browser;
  try {
    const build = spawnSync(process.execPath, [join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js'), 'build', '--config', './.drawing.config.mjs'], { cwd: root, env, timeout: 120000, encoding: 'utf8', maxBuffer: 20 * 1024 * 1024 });
    assert.ifError(build.error); assert.equal(build.status, 0, build.stdout + build.stderr);
    const events = readFileSync(journal, 'utf8').trim().split('\n').map(line => JSON.parse(line));
    browser = await chromium.launch({ timeout: 10000 });
    const context = await bounded(browser.newContext(), 'context'); context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
    const browserApi = [];
    await context.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (/\/(api|internal)\//.test(url.pathname)) browserApi.push(url.pathname);
      let body, file;
      try {
        assert.equal(url.origin, 'http://fixture.test');
        file = resolve(dist, '.' + decodeURIComponent(url.pathname) + (url.pathname.endsWith('/') ? 'index.html' : ''));
        assert.ok(file.startsWith(dist + '/')); body = readFileSync(file);
      } catch { await route.fulfill({ status: 404, body: '' }); return; }
      await route.fulfill({ status: 200, contentType: extname(file) === '.js' ? 'text/javascript' : extname(file) === '.css' ? 'text/css' : 'text/html', body });
    });
    const page = await context.newPage();
    for (const key of cases) {
      await page.goto('http://fixture.test/' + key + '/', { waitUntil: 'load', timeout: 10000 });
      const rows = events.filter(event => event.key === key), requests = rows.filter(event => event.type === 'request'), draws = rows.filter(event => event.type === 'draw');
      assert.equal(rows.filter(event => event.type === 'unexpected').length, 0);
      assert.ok(requests.every(event => event.method === 'GET'), 'no diagnostic writes');
      assert.equal(requests.filter(event => event.path.endsWith('/site-config')).length, 1, key + ' settings once');
      for (const suffix of ['/media', '/footer', '/slot-layouts']) assert.ok(requests.filter(event => event.path.endsWith(suffix)).length <= 1, key + suffix + ' shared');
      const excluded = /draft/.test(key);
      if (excluded) { assert.equal(draws.length, 0); assert.equal(requests.length, 1); }
      const copyReads = requests.filter(event => event.path === '/internal/picture-first/copies');
      if (key.startsWith('editor-')) {
        assert.equal(await page.locator('form[action="/admin/action/pages/update"]').count(), 1);
        assert.equal(await page.locator('input[name="id"]').inputValue(), key === 'editor-good' ? '231' : key === 'editor-draft' ? '233' : '232');
        assert.equal(await page.locator('[data-page-sections-editor]').count(), 1);
        assert.equal(await page.getByText('Existing success notice', { exact: true }).count(), 1);
        const failed = ['editor-classic', 'editor-unknown', 'editor-copy', 'editor-empty', 'editor-copy-fails', 'editor-backend', 'editor-escaped'].includes(key);
        assert.equal(await page.getByText(key === 'editor-backend' ? generic : sentence, { exact: true }).count(), failed ? 1 : 0, key);
        assert.equal(copyReads.length, failed ? 1 : 0, key + ' copy only on failure');
        if (!excluded) assert.equal(draws.length, key === 'editor-backend' ? 0 : 1);
        assert.ok(requests.filter(event => event.path.endsWith('/pages')).length <= 1);
        if (failed) {
          const notice = page.getByText(key === 'editor-backend' ? generic : sentence, { exact: true });
          assert.ok(await notice.evaluate(element => !!(element.compareDocumentPosition(document.querySelector('form[action="/admin/action/pages/update"]')) & Node.DOCUMENT_POSITION_FOLLOWING)));
          const details = page.locator('details').filter({ hasText: key === 'editor-backend' ? 'private backend failure' : 'unsupported type/layout' });
          assert.equal(await details.count(), 1); await details.locator('summary').focus(); await page.keyboard.press('Enter');
          assert.equal(await details.evaluate(element => element.open), true);
          assert.equal(copyReads[0].host, 'fixture.test'); assert.equal(copyReads[0].cookie, false); assert.equal(copyReads[0].authorization, false);
          const time = page.locator('time[datetime="' + stamp + '"]');
          assert.equal(await time.count(), key === 'editor-copy' ? 1 : 0);
          if (key === 'editor-copy') { assert.match(await time.innerText(), /2026/); assert.match(await time.innerText(), /06:07:08/); }
          assert.equal(await page.getByText("Visitors get 'Page not found' until this is fixed", { exact: true }).count(), key === 'editor-copy' ? 0 : 1);
        }
      } else {
        assert.equal(copyReads.length, 0); assert.equal(requests.filter(event => event.path.endsWith('/pages')).length, 0);
        if (!excluded) assert.deepEqual(draws.map(event => event.path).sort(), key.endsWith('backend') ? [] : ['/broken', '/good']);
        const marks = page.getByText("Can't be shown", { exact: true });
        assert.equal(await marks.count(), key === 'list-fixed' ? 0 : key === 'list-backend' ? 2 : 1);
        if (key === 'list-pf') assert.equal(await marks.getAttribute('title'), sentence);
        for (const [id, title] of [[231, 'Good page'], [232, 'Broken page'], [233, 'Draft page']]) assert.equal(await page.locator(`a[href="/admin/pages/${id}"]`).filter({ hasText: title }).count(), 1);
        assert.equal(await page.locator('a[href="/admin/pages/233"]').getByText('Draft', { exact: true }).count(), 1);
        assert.equal(await page.getByText('Existing Menu card', { exact: true }).count(), 1);
        assert.equal(await page.getByText('3 pages · 1 draft', { exact: true }).count(), 1);
        assert.equal(await page.locator('form[action="/admin/action/pages/add"]').count(), 1);
        assert.equal(await page.getByRole('button', { name: 'Create and continue', includeHidden: true }).count(), 1);
      }
      assert.doesNotMatch(await page.locator('body').innerText(), /PRIVATE_KEPT_HTML/);
      assert.deepEqual(await page.evaluate(() => [window.__copyLeak, window.__technicalLeak]), [undefined, undefined]);
    }
    assert.deepEqual(browserApi, []);
    await bounded(context.close(), 'context close');
  } finally { if (browser) await bounded(browser.close(), 'browser close'); rmSync(tmp, { recursive: true, force: true }); }
});
