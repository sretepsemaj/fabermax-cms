import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, extname, join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import * as pw from 'playwright';
const chromium = pw.chromium ?? pw.default?.chromium;
import { bounded } from '../../../designs/picture-first/screens/screen-helper.ts';
import { buildApp, front, hash } from '../../../support/admin-boundary-app.mjs';
import { backend, cookie, footer, pages, siteFor } from '../../../support/admin-boundary-backend.mjs';
import { ordered, profileFixture, proposal } from '../../../support/profile-pages-fixture.mjs';
import { previewDocument } from '../../../support/preview-document.mjs';
import { allPageRows } from '../../../../src/features/pages/admin/allPageRows.ts';

function prepareRoutes(root, routes) {
  const frozen = join(front, 'tests/fixtures/fmcms47-base');
  const { sources } = JSON.parse(readFileSync(join(frozen, 'provenance.json')));
  function source(file) {
    const bytes = readFileSync(join(frozen, file));
    assert.equal(hash(bytes), sources[file]);
    return bytes.toString();
  }
  writeFileSync(join(root, 'src/layouts/BeforeLayout.astro'), source('BaseLayout.astro.txt'));
  writeFileSync(join(routes, 'admin/before.astro'), source('preview.astro.txt').replace('components/CmsPageRenderer.astro', 'components/BeforeRenderer.astro'));
  const action = 'admin/action/site-profile/save.ts';
  mkdirSync(dirname(join(routes, action)), { recursive: true });
  cpSync(join(front, 'src/pages', action), join(routes, action));
}

test('missing and cyclic parents still expose every editor once', () => {
  const rows = allPageRows([ [1, 4], [2, 99], [3, 1], [4, 3], [5, 5] ].map(([id, nav_parent_id]) => ({ id, path: `/${id}`, nav_parent_id })));
  assert.deepEqual(rows.map(({ page, depth }) => [page.id, depth]), [[2, 0], [1, 0], [3, 1], [4, 2], [5, 0]]);
});

// @clause DES-ADM-3, DES-ADM-4
test('Site Profile pages, save boundary and unchanged non-admin documents', { timeout: 150000 }, async t => {
  const root = mkdtempSync(join(tmpdir(), 'profile-pages-'));
  const originalFetch = globalThis.fetch, originalApi = process.env.API_BASE_URL;
  let browser;
  try {
    const app = await buildApp(root, prepareRoutes);
    process.env.API_BASE_URL = 'http://api.invalid/api/';
    const render = (path, init = {}, before) => {
      const url = new URL(path, 'https://a.fixture.test');
      const req = new Request(url, { headers: { cookie, origin: url.origin }, ...init });
      return bounded(app.render(req, before ? { routeData: app.match(new Request(new URL(before, url))) } : {}), path);
    };
    await t.test('complete base visitor documents and fixed frames for Preview GET/POST and pre-login', async () => {
      globalThis.fetch = backend([]);
      async function compare(path, init, before, contains) {
        const current = await render(path, init), base = await render(path, init, before);
        assert.equal(current.status, 200); assert.equal(base.status, 200);
        const doc = await current.text();
        assert.ok(doc.includes(contains));
        assert.ok(doc === await base.text(), path);
      }
      for (const name of ['auth', 'signup']) {
        const html = await (await render('/admin/'+name)).text();
        assert.match(html,/data-site-surface="admin"/); assert.match(html,/href="\/admin"[^>]*>FaberMax</);
        assert.match(html,/name="password"/);
      }
      for (const [path, init] of [['/admin/preview?id=3', {}], ['/admin/preview', { method: 'POST', body: new URLSearchParams({ id:'3', content_json: JSON.stringify(pages[2].content) }) }]]) {
        const response = await render(path, init); assert.equal(response.status,200);
        const html = await response.text(); assert.ok(html.includes(pages[2].title)); assert.match(previewDocument(html),/class="s-head/); assert.doesNotMatch(previewDocument(html),/fm-admin-bar/);
      }
      await compare(pages[1].path, { headers: {} }, '/before', 'class="s-head');
      for (const [file, data] of Object.entries({ 'site.json': { site_config: siteFor('a'), header_nav: {}, footer }, 'pages.json': { items: pages.filter(p => p.published) }, 'media.json': { items: [] } })) writeFileSync(join(root, file), JSON.stringify(data));
      process.env.CMS_EXPORT_SNAPSHOT_DIR = root;
      try { await compare(pages[1].path, { headers: {} }, '/before', 'class="s-head'); }
      finally { delete process.env.CMS_EXPORT_SNAPSHOT_DIR; }
    });

    const state = profileFixture();
    globalThis.fetch = state.fetch;
    browser = await chromium.launch({ timeout: 10000 });
    const page = await bounded(browser.newPage({ viewport: { width: 1440, height: 900 } }));
    page.setDefaultTimeout(5000);
    let html;
    const client = join(root, 'dist/client'), browserWrites = [];
    await bounded(page.route('**/*', async route => {
      const req = route.request(), url = new URL(req.url());
      if (req.method() !== 'GET') browserWrites.push(req.url());
      if (url.origin !== 'https://a.fixture.test') return route.abort();
      if (req.isNavigationRequest()) return route.fulfill({ contentType: 'text/html', body: html });
      const file = resolve(client, '.' + decodeURIComponent(url.pathname));
      try {
        assert.ok(file.startsWith(client+'/'));
        return route.fulfill({ body: readFileSync(file), contentType: { '.js': 'text/javascript', '.css': 'text/css' }[extname(file)] });
      } catch { return route.fulfill({ status: 404 }); }
    }));
    const profile = '/admin/site-profile';
    async function show(path) {
      const res = await render(path);
      assert.equal(res.status, 200);
      html = await res.text();
      await page.goto('https://a.fixture.test'+path, { timeout: 10000 });
      if (path === profile) await page.locator('[data-site-profile-display-initialized=true]').waitFor({ state: 'attached' });
      await bounded(page.evaluate(() => { for (const section of document.querySelectorAll('details')) section.open = true; }));
    }
    const select = page.locator('#site_profile_type_key');
    const links = page.locator('main a[href^="/admin/pages/"]');
    const rows = () => bounded(links.evaluateAll(as => as.map(a => ({ href: a.getAttribute('href'),
      title: a.firstElementChild.textContent, text: a.innerText, indent: getComputedStyle(a).paddingInlineStart }))));
    const staged = page.locator('[data-site-profile-draft-proposal]');
    async function stage(event) {
      await bounded(page.evaluate(({ event, proposal }) => {
        localStorage.setItem('orion.assistant.v1', JSON.stringify({ workflowsByPath: { '/admin/site-profile': { domain: 'site_profile', step: 'review', draftProposal: proposal } } }));
        window.dispatchEvent(new Event(event));
      }, { event, proposal }));
      assert.deepEqual(JSON.parse(await staged.inputValue()), proposal, event);
    }
    async function save(expectedType, expectedDescription) {
      const original = structuredClone(state.pages), count = state.writes.length;
      const entries = await bounded(page.locator('#site_profile_form').evaluate(f => [...new FormData(f)]));
      const res = await render('/admin/action/site-profile/save', { method: 'POST', body: new URLSearchParams(entries) });
      assert.equal(res.status, 303); assert.match(res.headers.get('location'), /orion_site_profile_saved=1/);
      assert.deepEqual(state.writes.slice(count), ['PUT /api/admin/v1/site-profile']);
      assert.equal(state.profile.metadata.site_profile_type_key, expectedType);
      assert.equal(state.profile.description, expectedDescription);
      assert.deepEqual(state.pages, original);
      assert.deepEqual(state.profile.media_vocabulary, { roles: ['hero'], collections: ['prints'] });
      assert.deepEqual(state.profile.template_defaults, { example: 'kept' });
      assert.equal(state.profile.metadata.unrelated, 123); assert.equal(state.profile.agent_notes, 'Owner notes');
      assert.ok(!Object.hasOwn(state.profile, 'default_pages'));
    }
    await show('/admin/pages');
    const expected = await rows();
    assert.deepEqual(expected.map(r => r.href), ordered.map(p => '/admin/pages/'+p.id));
    assert.deepEqual(expected.map(r => r.title), ordered.map(p => p.title));
    assert.deepEqual(expected.map(r => parseFloat(r.indent) > parseFloat(expected[0].indent)), ordered.map(p => !!p.nav_parent_id));
    assert.match(expected.find(r => r.href.endsWith('/8')).text, /Draft/);
    assert.match(expected.find(r => r.href.endsWith('/10')).text, /SEO not checked/);
    await show(profile);
    assert.deepEqual(await rows(), expected);
    await select.selectOption('legal_service');
    assert.deepEqual(await rows(), expected);
    assert.equal(await staged.inputValue(), '');
    await save('legal_service', 'A studio');
    for (const event of ['storage', 'focus', 'orion:state-changed']) {
      await stage(event); assert.deepEqual(await rows(), expected);
    }
    await show(profile); // Initial render with staged state already in storage.
    assert.deepEqual(await rows(), expected);
    await save('food_service', proposal.description);
    await show('/admin/pages'); assert.deepEqual(await rows(), expected);
    await bounded(page.evaluate(() => localStorage.clear()));
    state.pages = [];
    state.profile.metadata.site_profile_type_key = 'home_service';
    state.translation = 'present';
    await show(profile);
    const bar = page.locator('body > header a[href="/admin"]');
    assert.equal(await bar.innerText(), 'Translated mark');
    const suggestions = page.locator('[data-site-profile-starter-pages-list]');
    assert.match(await suggestions.innerText(), /Our services\s+\/our-services/);
    await select.selectOption('food_service');
    assert.match(await suggestions.innerText(), /Menu\s+\/menu/);
    assert.equal(await staged.inputValue(), '');
    await save('food_service', proposal.description);
    await stage('storage'); assert.match(await suggestions.innerText(), /Proposed <i>page<\/i>/);
    assert.equal(await links.count(), 0); await save('food_service', proposal.description);
    state.failPages = true; state.translation = 'failed';
    await show(profile);
    assert.equal(await bar.innerText(), 'FaberMax');
    assert.ok(await page.getByText('Could not load pages.').isVisible());
    assert.equal(await suggestions.count(), 0);
    assert.deepEqual(browserWrites, []); assert.deepEqual(state.refused, []);
    assert.deepEqual(state.writes, Array(4).fill('PUT /api/admin/v1/site-profile'));
  } finally {
    globalThis.fetch = originalFetch;
    if (originalApi === undefined) delete process.env.API_BASE_URL; else process.env.API_BASE_URL = originalApi;
    if (browser) await bounded(browser.close());
    rmSync(root, { recursive: true, force: true });
  }
});
