import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, dirname } from 'node:path';
import { createServer } from 'vite';

const root = resolve(import.meta.dirname, '../../../../');
const fixture = JSON.parse(readFileSync(root + '/tests/designs/fixtures/mary/cms.json', 'utf8'));

test('DES-HDR-2 DES-SWT-1/2 production gates, loading, head and strict visitor export results', { timeout: 20000 }, async () => {
  const cacheDir = mkdtempSync(tmpdir() + '/picture-first-');
  const modules = new Map([
    [root + '/src/features/headerNav/public/api', "export const getHeaderNavSettings = async o => {globalThis.__pictureTest.load('header',o); return {sticky:true}}"],
    [root + '/src/features/pages/public/pictureFirstCopies', 'export const pictureFirstCopies = () => ({save() {}, read: async () => null}); export const copyFailure = () => {}'],
    [root + '/src/features/footer/public/api', 'export const getFooterSettings = async () => ({show_site_name:true})'],
    [root + '/src/features/pages/public/api', "export const getCmsPages = o => globalThis.__pictureTest.load('pages', o)"],
    [root + '/src/features/media/public/api', "export const getAllMedia = o => globalThis.__pictureTest.load('media', o)"],
    [root + '/src/designs/picture-first/site', 'export const renderSitePage = i => globalThis.__pictureTest.render(i)'],
    [root + '/src/lib/ssr', "export const getSsrApiBaseUrl = () => 'http://ssr/api'"],
    [root + '/src/lib/publicPath', "export const fromSitePath = p => '/base' + p; export const withBasePath = p => '/base' + p; export const withoutBasePath = p => p.replace(/^\\/base/, '')"],
  ]);
  const server = await createServer({ root, configFile: false, envFile: false, cacheDir, logLevel: 'error', server: { middlewareMode: true, watch: null }, plugins: [{ name: 'boundaries', enforce: 'pre', resolveId(id, importer) { if (importer && id.startsWith('.')) { const p = resolve(dirname(importer), id).replace(/\.ts$/, ''); if (modules.has(p)) return '\0' + p; } }, load(id) { return modules.get(id.slice(1)); } }] });
  const oldError = console.error;
  const oldEnv = [process.env.CMS_LOCAL_DEMO, process.env.CMS_EXPORT_SNAPSHOT_DIR];
  try {
    const { pictureFirstResponse, decodedSitePath } = await server.ssrLoadModule(root + '/src/features/pages/public/pictureFirst.ts');
    assert.equal(decodedSitePath('/bad%'), '/bad%');
    const site = { ...fixture.site, identity: { ...fixture.site.identity, page_design: 'picture_first' } };
    const astro = { locals: {}, url: new URL('https://cms/base/about/'), site: new URL('https://visitor/') };
    let calls: [string, { apiBaseUrl: string; media_role?: string }][] = [], logs: unknown[][] = [];
    let input: any, failure: string | undefined, kind = 'page';
    console.error = (...args) => logs.push(args);
    (globalThis as any).__pictureTest = {
      load(name: string, options: { apiBaseUrl: string; media_role?: string }) { calls.push([name, options]); if (failure === name) throw Error('secret\nstack'); return fixture[name]; },
      render(value: any) { input = value; if (failure === 'render') throw Error('secret'); return { kind, html: '<html>ok</html>' }; },
    };
    delete process.env.CMS_LOCAL_DEMO; delete process.env.CMS_EXPORT_SNAPSHOT_DIR;
    assert.equal((await pictureFirstResponse(astro, null, '/about')).status, 404); assert.equal(calls.length, 0);
    for (const context of ['cms', 'demo', 'preview', 'export', 'local']) {
      process.env.CMS_LOCAL_DEMO = String(context === 'local');
      process.env.CMS_EXPORT_SNAPSHOT_DIR = ['local', 'export'].includes(context) ? '/snapshot' : '';
      const request = { ...astro, locals: context === 'demo' ? {demoSignupUrl: '/signup'} : {},
        url: context === 'preview' ? new URL('https://cms/admin/preview') : astro.url };
      for (const page_design of [undefined, 'classic', 'unknown', 'picture_first']) {
        const response = await pictureFirstResponse(request, { ...site, identity: { ...site.identity, page_design } }, '/about');
        assert.equal(response.status, 200); assert.equal(await response.text(), '<html>ok</html>');
      }
    }
    calls = [];
    for (const [demo, snapshot] of [['true', ''], ['false', '/snapshot'], ['', '/snapshot']]) {
      process.env.CMS_LOCAL_DEMO = demo; process.env.CMS_EXPORT_SNAPSHOT_DIR = snapshot;
      const response = await pictureFirstResponse(astro, site, '/about/');
      assert.equal(response.status, 200); assert.equal(response.headers.get('content-type'), 'text/html; charset=utf-8');
      assert.equal(await response.text(), '<html>ok</html>');
    }
    assert.equal(calls.filter(([name])=>name==='header').length,3); assert.equal(input.header.sticky,true);
    assert.equal(input.path, '/about'); assert.deepEqual(input.media, fixture.media);
    assert.equal(input.page.canonical, 'https://visitor/base/about/');
    assert.equal(input.href('/pastels'), '/base/pastels'); assert.equal(input.imageUrl('/media/a'), '/base/media/a');
    assert.ok(calls.every(([, options]) => options.apiBaseUrl === 'http://ssr/api' && options.media_role === undefined));
    for (kind of ['not_found', 'classic']) await assert.rejects(pictureFirstResponse(astro, site, '/about'), (error: any) => {
      assert.equal(error.issue.location, '/about'); assert.equal(error.issue.code, 'picture_first_page'); return true;
    });
    for (failure of ['pages', 'media', 'header', 'render']) {
      await assert.rejects(pictureFirstResponse(astro, site, '/about'), /PICTURE_FIRST_EXPORT_ISSUE /);
      // Preview must never interpret a drawing/load failure as permission to draw Classic.
      logs = [];
      assert.equal((await pictureFirstResponse({ ...astro, url: new URL('https://cms/base/admin/preview?id=1') }, site, '/about')).status, 404);
      assert.equal(logs.length, 1); assert.ok(!JSON.stringify(logs).includes('secret'));
    }
  } finally {
    console.error = oldError; delete (globalThis as any).__pictureTest;
    for (const [i, name] of ['CMS_LOCAL_DEMO', 'CMS_EXPORT_SNAPSHOT_DIR'].entries()) { if (oldEnv[i] === undefined) delete process.env[name]; else process.env[name] = oldEnv[i]; }
    await server.close(); rmSync(cacheDir, { recursive: true, force: true });
  }
});

test('DES-SWT-1/2 all four branches precede Classic loading/status', () => {
  for (const [route, after] of [['index.astro', 'await loadFeaturedImages'], ['[...path].astro', 'if (!page)'], ['[collection]/[category]/index.astro', '\n---\n'], ['[collection]/[category]/[slug].astro', 'await loadCategoryImages']]) {
    const source = readFileSync(root + '/src/pages/' + route, 'utf8');
    assert.ok(source.indexOf('await pictureFirstResponse') < source.indexOf(after));
    assert.match(source, /if \(pictureFirst\) return pictureFirst/);
  }
});
