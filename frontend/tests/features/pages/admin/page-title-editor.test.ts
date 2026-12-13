import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { resolve, join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { createServer } from 'node:http';
import { chromium } from 'playwright';
import { createServer as createViteServer } from 'vite';
import { bounded } from '../../../designs/picture-first/screens/screen-helper.ts';

// Build the actual feature boundary, with settings and public diagnostic I/O kept offline.
// All generated routes/configuration, assets, caches and API mocks live under /tmp.
test('DES-TTL-1: real editor events and action normalization preserve the title choice', { timeout: 240000 }, async () => {
  const tmp = mkdtempSync('/tmp/page-title-editor-'), root = join(tmp, 'frontend');
  const source = fileURLToPath(new URL('../../../../', import.meta.url));
  cpSync(source, root, { recursive: true, filter: p => !['node_modules', 'dist', '.astro', '.git'].includes(p.split('/').at(-1)!) });
  mkdirSync(join(tmp, 'home'));
  mkdirSync(join(root, '.title-src/pages'), { recursive: true });
  cpSync(new URL('./title-editor.astro.txt', import.meta.url), join(root, '.title-src/pages/[case].astro'));
  writeFileSync(join(root, '.title-src/config.ts'), `
import { editorDrawingBackend } from '../tests/support/editor-drawing.mjs';
const seen = new Set();
export async function loadAdminSiteConfig(Astro) {
  if (!(Astro.request instanceof Request)) throw Error('Real Astro request required');
  const p = Astro.url.pathname;
  if (seen.has(p)) throw Error('Configuration loaded twice');
  seen.add(p);
  const site = editorDrawingBackend();
  return {...site, identity: {...site.identity, page_design: p.includes('/pf-') ? 'picture_first' : p.includes('/classic-') ? 'classic' : p.includes('/unknown-') ? 'unknown' : undefined}};
}`);
  writeFileSync(join(root, '.title.config.mjs'), `
import {resolve, dirname} from 'node:path';
const target = resolve('src/features/siteConfig/admin/ssr');
export default {output:'static',srcDir:'.title-src',publicDir:'.empty',outDir:'.title-dist',vite:{cacheDir:${JSON.stringify(join(tmp, 'cache'))},plugins:[{name:'offline-settings',enforce:'pre',resolveId(id,importer){if(importer && (id.startsWith('.') || id.startsWith('/')) && resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'') === target) return resolve('.title-src/config.ts');}}]}};
`);
  const env: NodeJS.ProcessEnv = { ...process.env, ASTRO_TELEMETRY_DISABLED: '1', HOME: join(tmp, 'home'), XDG_CACHE_HOME: join(tmp, 'cache') };
  for (const key of ['CMS_EXPORT_SNAPSHOT_DIR', 'CMS_EXPORT_SRC_DIR', 'CMS_EXPORT_OUT_DIR', 'CMS_EXPORT_PUBLIC_DIR', 'CMS_LOCAL_DEMO']) delete env[key];
  let browser: Awaited<ReturnType<typeof chromium.launch>> | undefined;
  let vite: Awaited<ReturnType<typeof createViteServer>> | undefined;
  const dist = join(root, '.title-dist');
  const server = createServer((req, res) => {
    try {
      let path = new URL(req.url!, 'http://localhost').pathname;
      if (path.endsWith('/')) path += 'index.html';
      const file = resolve(dist, '.' + path);
      assert.ok(file.startsWith(dist + '/'));
      const body = readFileSync(file);
      res.writeHead(200, { 'Content-Type': extname(file) === '.js' ? 'text/javascript' : extname(file) === '.css' ? 'text/css' : 'text/html' });
      res.end(body);
    } catch { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  const state: { current?: unknown; saved?: any } = {};
  (globalThis as any).__titleEditor = state;
  try {
    const build = spawnSync(process.execPath, [join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))), 'astro.js'), 'build', '--config', '.title.config.mjs'], { cwd: root, env, timeout: 120000, encoding: 'utf8', maxBuffer: 10 * 1024 * 1024 });
    assert.ifError(build.error); assert.equal(build.status, 0, build.stdout + build.stderr);
    const api = join(root, 'src/features/pages/admin/api');
    vite = await bounded(createViteServer({ root, configFile: false, envFile: false, cacheDir: join(tmp, 'vite'), logLevel: 'error', server: { middlewareMode: true, watch: null }, plugins: [{ name: 'mock-page-api', enforce: 'pre', resolveId(id, importer) { if (importer && id.startsWith('.') && resolve(dirname(importer), id).replace(/\.ts$/, '') === api) return '\0page-api'; }, load(id) { if (id === '\0page-api') return 'export async function getAdminPage(){return globalThis.__titleEditor.current} export async function updateAdminPage(id,payload){globalThis.__titleEditor.saved=payload;return payload}'; } }] }), 'action vite');
    const { POST } = await bounded(vite.ssrLoadModule('/src/pages/admin/action/pages/update.ts'), 'actual action');
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'listen');
    const origin = 'http://127.0.0.1:' + (server.address() as { port: number }).port;
    browser = await chromium.launch({ timeout: 10000 });
    const context = await bounded(browser.newContext(), 'context');
    context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(10000);
    const page = await bounded(context.newPage(), 'page');
    await bounded(page.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort()), 'offline');
    const errors: string[] = []; page.on('pageerror', e => errors.push(e.message));
    const collect = () => bounded(page.evaluate(() => {
      const form = document.querySelector<HTMLFormElement>('form[action="/admin/action/pages/update"]')!;
      form.addEventListener('submit', e => e.preventDefault(), { once: true });
      form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
      return [...new FormData(form).entries()] as [string, string][];
    }), 'form submission');
    async function save(entries: [string, string][], template: string) {
      const body = new FormData(); for (const [k, v] of entries) body.append(k, v);
      state.current = { id: 18, template }; state.saved = undefined;
      const response = await bounded(POST({ request: new Request(origin, { method: 'POST', body }), url: new URL(origin), redirect: (location: string, status: number) => new Response(null, { status, headers: { location } }) }), 'save') as Response;
      assert.equal(response.status, 303); assert.ok(state.saved);
      return state.saved;
    }
    const content = (entries: [string, string][]) => JSON.parse(entries.find(([k]) => k === 'content_json')![1]);
    const withoutFlag = (value: any) => { const copy = structuredClone(value); delete copy.show_page_header; return copy; };
    for (const design of ['pf', 'classic', 'missing', 'unknown']) for (const template of ['content', 'contact', 'media', 'home']) for (const initial of ['absent', 'on', 'off']) {
      await page.goto(`${origin}/${design}-${template}-${initial}/`, { waitUntil: 'load', timeout: 10000 });
      await bounded(page.evaluate(() => { document.querySelectorAll('details').forEach(d => d.open = true); }), 'open settings');
      const toggle = page.getByRole('checkbox', { name: /^Show the title on the page/ });
      const eligible = design === 'pf' && template !== 'home';
      assert.equal(await bounded(toggle.count(), 'checkbox count'), eligible ? 1 : 0, `${design}/${template}/${initial}`);
      const entries = await collect(), before = content(entries);
      if (template === 'home') assert.ok(!('show_page_header' in before));
      else assert.equal(before.show_page_header ?? true, initial !== 'off');
      if (!eligible) {
        if (template === 'media') assert.equal(await bounded(page.getByRole('checkbox', { name: /^Show page header/ }).count(), 'Classic header'), 1);
        if (template !== 'home' && initial === 'off') assert.equal((await save(entries, template)).content.show_page_header, false);
        continue;
      }
      assert.equal(await bounded(toggle.isChecked(), 'initial check'), initial !== 'off');
      for (const value of [false, true, false]) {
        await toggle.setChecked(value, { timeout: 5000 });
        const submitted = await collect();
        assert.equal(content(submitted).show_page_header, value);
        assert.deepEqual(withoutFlag(content(submitted)), withoutFlag(before));
        const output = await save(submitted, template);
        assert.equal(output.content.show_page_header, value);
        assert.equal(output.title, 'Editor page'); assert.equal(output.nav_label, 'Menu stays'); assert.equal(output.seo_title, 'SEO stays');
      }
      if (template === 'media') {
        // DES-GAL-2: exercise the actual repeatable form and unchanged action.
        const labels = page.getByLabel('Link label', { exact: true });
        const addresses = page.getByLabel('Link address', { exact: true });
        await page.getByRole('button', { name: 'Add link', exact: true }).click();
        await labels.first().fill('First resource');
        await addresses.first().fill('https://outside.example/old');
        await page.getByRole('button', { name: 'Add link', exact: true }).click();
        await labels.nth(1).fill('Studio notes');
        await addresses.nth(1).fill('/notes');
        await labels.first().fill('Edited resource');
        await addresses.first().fill('https://outside.example/new?a=1&b=2');
        await page.getByRole('button', { name: 'Add link', exact: true }).click();
        assert.equal(await labels.count(), 3);
        await page.getByRole('button', { name: 'Remove link', exact: true }).last().click();
        await page.locator('[data-image-header-field="intro"]').fill('Collection introduction.');
        const output = await save(await collect(), template);
        assert.deepEqual(output.content.page_header.links, [{ label: 'Edited resource', href: 'https://outside.example/new?a=1&b=2' }, { label: 'Studio notes', href: '/notes' }]);
        assert.equal(output.content.page_header.intro, 'Collection introduction.');
        assert.equal(output.content.page_header.heading, before.page_header.heading);
        assert.equal(output.content.show_page_header, false);
        assert.equal(output.seo_title, 'SEO stays');
        continue;
      }
      const field = page.locator('[data-section-editor-card] textarea').first();
      await bounded(field.evaluate((e: HTMLTextAreaElement) => { e.value += ' edited'; e.dispatchEvent(new Event('input', { bubbles: true })); }), 'edit section');
      assert.ok(JSON.stringify((await save(await collect(), template)).content.sections).includes(' edited'));
      const click = async (selector: string) => bounded(page.locator(selector).first().evaluate((e: HTMLElement) => e.click()), selector);
      await click('[data-section-move="down"]');
      let output = await save(await collect(), template);
      assert.equal(output.content.sections[0].id, 'second'); assert.equal(output.content.show_page_header, false);
      await click('[data-section-delete]');
      output = await save(await collect(), template);
      assert.equal(output.content.sections.length, 1); assert.equal(output.content.show_page_header, false);
      await click('[data-section-undo]');
      output = await save(await collect(), template);
      assert.equal(output.content.sections.length, 2); assert.equal(output.content.show_page_header, false);
      await click('[data-add-page-section]');
      output = await save(await collect(), template);
      assert.equal(output.content.sections.length, 3); assert.equal(output.content.show_page_header, false);
    }
    assert.deepEqual(errors, []);
    await bounded(context.close(), 'context cleanup');
  } finally {
    if (browser) await bounded(browser.close(), 'browser cleanup');
    if (vite) await bounded(vite.close(), 'vite cleanup');
    server.closeAllConnections();
    if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(e => e ? reject(e) : resolve())), 'server cleanup');
    delete (globalThis as any).__titleEditor;
    rmSync(tmp, { recursive: true, force: true });
  }
});
