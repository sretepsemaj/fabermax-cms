import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, resolve } from 'node:path';
import { createServer } from 'vite';

export const root = resolve(import.meta.dirname, '../..');
export const fixture = JSON.parse(readFileSync(resolve(root, 'tests/designs/fixtures/mary/cms.json'), 'utf8'));
export async function bounded(promise, label = 'operation', ms = 10000) {
  let timer;
  try { return await Promise.race([promise, new Promise((_, reject) => { timer = setTimeout(() => reject(Error(label + ' timed out')), ms); })]); }
  finally { clearTimeout(timer); }
}
export async function until(predicate, label, ms = 3000) {
  const end = Date.now() + ms;
  while (!predicate()) { assert.ok(Date.now() < end, label + ' timed out'); await new Promise(resolve => setTimeout(resolve, 5)); }
}
export async function settle() { await new Promise(resolve => setTimeout(resolve, 40)); }
export function astro(host = 'mary.localhost:3000', path = '/about', locals = {}) {
  return { locals, isPrerendered: false, url: new URL('http://' + host + path), request: new Request('http://' + host + path, { headers: { host, 'x-forwarded-host': host } }) };
}
export function notFound(response, html, chrome = true) {
  assert.ok(response instanceof Response, 'Picture First must not return null to Classic');
  assert.equal(response.status, 404);
  assert.match(response.headers.get('content-type') || '', /^text\/html/i);
  assert.match(html, /Page not found/i);
  assert.doesNotMatch(html, /CLASSIC_SENTINEL|class="fm-page|class="fm-section|class="fm-dive|data-page-template=/i);
  if (chrome) { assert.match(html, /<header\b/); assert.match(html, /<footer\b/); assert.match(html, /<header class="s-head(?: |")/); assert.match(html, /class="s-foot"/); assert.match(html, /href="\/"/); }
}
export async function start(stubRenderer = true, realPages = false, sourcePlugins = []) {
  const cacheDir = mkdtempSync(resolve(tmpdir(), 'picture-first-copies-'));
  const previous = { fetch: globalThis.fetch, forwarded: globalThis.__cmsForwardedRequestHeaders, error: console.error };
  const savedEnv = Object.fromEntries(['CMS_EXPORT_SNAPSHOT_DIR', 'CMS_LOCAL_DEMO'].map(key => [key, process.env[key]]));
  delete process.env.CMS_EXPORT_SNAPSHOT_DIR; delete process.env.CMS_LOCAL_DEMO;
  const state = { pages: structuredClone(fixture.pages), media: structuredClone(fixture.media), loads: [], puts: [], gets: [], pageGets: [], commits: [], logs: [], kept: new Map(), kind: 'page', html: '<!doctype html><html><body><main>Fresh controlled page</main></body></html>', failLoad: '', putFailure: false, holdPut: false, pending: [], host: 'mary.localhost:3000', getFailure: false, holdGet: false, notFoundFailure: false, syncPutFailure: false };
  const site = { ...structuredClone(fixture.site), identity: { ...fixture.site.identity, page_design: 'picture_first' } };
  console.error = (...args) => state.logs.push(args.map(value => value instanceof Error ? value.message : typeof value === 'string' ? value : JSON.stringify(value)).join(' '));
  globalThis.__cmsForwardedRequestHeaders = () => ({ 'x-forwarded-host': state.host });
  globalThis.__fasKept22 = {
    load(name) { state.loads.push(name); if (state.failLoad === name) throw Error(name + ' unavailable'); return state[name]; },
    notFound() { if (state.notFoundFailure) throw Error('broken not-found'); },
    render() { if (state.kind === 'throw') throw Error('draw exploded\nsecond line'); if (state.kind === 'classic') return { kind: 'classic', reason: 'unsupported mapped section' }; return { kind: state.kind, status: 200, html: state.html }; },
  };
  globalThis.fetch = async (input, init = {}) => {
    const request = new Request(input, init);
    const url = new URL(request.url);
    assert.equal(url.origin, 'http://backend.invalid:4200', 'Internal API uses the server-side API origin');
    const host = request.headers.get('x-forwarded-host');
    assert.equal(host, state.host, 'The visitor host selects the tenant');
    if (url.pathname === '/internal/picture-first/pages' || url.pathname === '/api/public/v1/pages') {
      state.loads.push('pages');
      if (state.failLoad === 'pages') throw Error('pages unavailable');
      // Match the real backend: public lists never contain unpublished rows.
      const data = { items: state.pages.filter(page => page.published) };
      if (url.pathname === '/internal/picture-first/pages') {
        assert.equal(request.headers.get('cookie'), null);
        assert.equal(request.headers.get('authorization'), null);
        const path = url.searchParams.get('path'); state.pageGets.push({ host, path });
        data.unpublished = state.pages.some(page => page.path === path && !page.published);
      }
      return Response.json(data);
    }
    assert.equal(url.pathname, '/internal/picture-first/copies', 'Internal endpoint is not under /api');
    if (request.method === 'PUT') {
      const body = await request.json();
      assert.equal(typeof body.path, 'string'); assert.equal(typeof body.html, 'string');
      state.puts.push({ host, ...body });
      if (state.putFailure) throw Error('copy store unavailable');
      const commit = () => {
        state.commits.push(body.html);
        state.kept.set(host + '|' + body.path, { html: body.html, drawn_at: new Date().toISOString() });
        return Response.json({});
      };
      if (state.holdPut) return new Promise(resolve => state.pending.push(() => resolve(commit())));
      return commit();
    }
    assert.equal(request.method, 'GET');
    const path = url.searchParams.get('path'); state.gets.push({ host, path });
    if (state.getFailure) throw Error('lookup unavailable');
    if (state.holdGet) return new Promise(() => {});
    const copy = state.kept.get(host + '|' + path);
    return new Response(JSON.stringify(copy || { detail: 'Not Found' }), { status: copy ? 200 : 404, headers: { 'content-type': 'application/json' } });
  };
  const asyncFetch = globalThis.fetch;
  globalThis.fetch = (input, init = {}) => {
    if (state.syncPutFailure && init.method === 'PUT') throw Error('synchronous store failure');
    return asyncFetch(input, init);
  };
  const modules = new Map([
    [root + '/src/features/pages/public/api', "export const getCmsPages = () => globalThis.__fasKept22.load('pages')"],
    [root + '/src/features/media/public/api', "export const getAllMedia = () => globalThis.__fasKept22.load('media')"],
    [root + '/src/features/headerNav/public/api', "export const getHeaderNavSettings = () => globalThis.__fasKept22.load('header')"],
    [root + '/src/features/footer/public/api', "export const getFooterSettings = async () => globalThis.__fasKept22.load('footer') ?? {show_site_name:true}"],
    [root + '/src/lib/ssr', "export const getSsrApiBaseUrl = () => 'http://backend.invalid:4200/api/'; export const forwardCookieHeaders = () => ({cookie:''})"],
    [root + '/src/lib/publicPath', 'export const fromSitePath = p => p; export const withBasePath = p => p; export const withoutBasePath = p => p'],
  ]);
  if (realPages) {
    modules.delete(root + '/src/features/pages/public/api');
    modules.set(root + '/src/features/export/data', `export const isExportSnapshotMode = () => Boolean(process.env.CMS_EXPORT_SNAPSHOT_DIR); export const getExportPages = () => globalThis.__fasKept22.load('pages'); export const getExportPageByPath = () => null;`);
  }
  if (stubRenderer) {
    modules.set(root + '/src/designs/picture-first/site', `import { MappingError } from ${JSON.stringify(root + '/src/designs/picture-first/page-photos.ts')}; export const renderSitePage = input => { const result = globalThis.__fasKept22.render(input); if (result.kind === 'classic') result.error = new MappingError(result.reason, { pagePath: input.path, reasonCode: 'unsupported_section' }); return result; };`);
    modules.set(root + '/src/designs/picture-first/templates/not-found', `import { renderNotFound as real } from ${JSON.stringify(root + '/src/designs/picture-first/templates/not-found.ts')}; export const renderNotFound = input => { globalThis.__fasKept22.notFound(); return real(input); };`);
  }
  // SSR module tests need no sockets; hmr:false alone still binds Vite's shared port.
  const server = await bounded(createServer({ root, configFile: false, envFile: false, cacheDir, logLevel: 'error', server: { middlewareMode: true, watch: null, hmr: false, ws: false }, plugins: [...sourcePlugins, { name: 'fas-copy-boundaries', enforce: 'pre', resolveId(id, importer) { if (importer && id.startsWith('.')) { const p = resolve(dirname(importer), id).replace(/\.ts$/, ''); if (modules.has(p)) return '\0' + p; } }, load(id) { if (id.startsWith('\0')) return modules.get(id.slice(1)); } }] }), 'Vite server');
  const { pictureFirstResponse } = await bounded(server.ssrLoadModule(root + '/src/features/pages/public/pictureFirst.ts'), 'load public adapter');
  return { state, site, load: file => bounded(server.ssrLoadModule(root + '/' + file), 'load reference'), respond: (a = astro(state.host), s = site, path = '/about') => bounded(pictureFirstResponse(a, s, path), 'public response', 3000), async close() { for (const release of state.pending.splice(0)) release(); await settle(); await bounded(server.close(), 'Vite close'); rmSync(cacheDir, { recursive: true, force: true }); globalThis.fetch = previous.fetch; globalThis.__cmsForwardedRequestHeaders = previous.forwarded; console.error = previous.error; delete globalThis.__fasKept22; for (const [key, value] of Object.entries(savedEnv)) { if (value === undefined) delete process.env[key]; else process.env[key] = value; } } };
}
