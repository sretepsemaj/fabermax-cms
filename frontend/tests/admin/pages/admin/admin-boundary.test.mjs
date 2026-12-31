import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, extname } from 'node:path';
import * as pw from 'playwright';
const chromium = pw.chromium ?? pw.default?.chromium;
import { bounded } from '../../../site/screens/screen-helper.ts';
import { buildApp, front } from '../../../support/admin-boundary-app.mjs';
import { backend, cookie, siteFor, pages, footer, viewLabel, appLook } from '../../../support/admin-boundary-backend.mjs';
import { previewDocument } from '../../../support/preview-document.mjs';
import { pictureFirstDocuments } from '../../../support/admin-boundary-documents.mjs';

// @clause DES-ADM-1, DES-ADM-2, DES-APP-1, DES-APP-2, DES-APP-3
const screens = [
  ['/admin', 'auth/logout'], ['/admin/pages', 'pages/add'], ['/admin/pages/1', 'pages/update', '/'],
  ['/admin/pages/2', 'pages/update', pages[1].path], ['/admin/pages/3', 'pages/update', '/admin/preview?id=3'],
  ['/admin/headerNav', 'header-nav/save'], ['/admin/footer', 'footer/save'], ['/admin/site', 'site/save'],
  ['/admin/media/images', 'media/upload'], ['/admin/media/images/edit'], ['/admin/sites'], ['/admin/site-profile'], ['/admin/export'],
];

async function checkSettingsRedraw(page, site, fixedVars) {
  const font = page.locator('#primary_font');
  const width = page.locator('#theme_layout_content_width');
  assert.equal(await font.inputValue(), site.theme.fonts.primary);
  assert.equal(await width.count(), 0);

  // Stage new site values without a save. Focus triggers the real controller's redraw.
  await page.evaluate(() => {
    const draftProposal = { site_name: 'Draft studio', metadata: {}, theme: {
      layout: { content_width: '42rem' }, colors: { page: { bg: '#315274' } },
    } };
    localStorage.setItem('orion.assistant.v1', JSON.stringify({ workflowsByPath: {
      '/admin/site': { domain: 'site_config', draftProposal },
    } }));
    window.dispatchEvent(new Event('focus'));
  });
  assert.equal(await width.count(), 0, 'staging does not expose legacy fields');
  assert.equal(await page.locator('[name="palette_background"]').inputValue(), '#315274');
  assert.equal(await font.inputValue(), site.theme.fonts.primary);
  assert.equal(await page.locator('html').getAttribute('style'), fixedVars, 'redraw did not restyle the shell');
  await page.evaluate(() => localStorage.removeItem('orion.assistant.v1'));
}

test('authenticated screens, Preview and complete visitor documents', { timeout: 180000 }, async t => {
  const root = mkdtempSync(join(tmpdir(), 'admin-boundary-'));
  const originalFetch = globalThis.fetch;
  const originalBase = process.env.API_BASE_URL;
  let browser;
  try {
    const app = await buildApp(root);
    process.env.API_BASE_URL = 'http://api.invalid/api/';
    const calls = [];
    globalThis.fetch = backend(calls);
    const render = (variant, path, init = {}) => {
      const url = `https://${variant}.fixture.test${path}`;
      const request = new Request(url, { headers: { cookie, origin: new URL(url).origin }, ...init });
      return bounded(app.render(request), path);
    };

    await t.test('fixed theme, translated heading, real settings and identical Media pixels', async () => {
      browser = await chromium.launch({ timeout: 10000 });
      const page = await bounded(browser.newPage({ javaScriptEnabled: true, viewport: { width: 1440, height: 900 } }));
      page.setDefaultTimeout(5000);
      let document;
      const dist = join(root, 'dist/client');
      await page.route('**/*', async route => {
        const url = new URL(route.request().url());
        if (url.origin !== 'https://fixture.test') return route.fulfill({ status: 404 });
        if (route.request().isNavigationRequest()) return route.fulfill({ contentType: 'text/html', body: document });
        try {
          const asset = resolve(dist, '.' + decodeURIComponent(url.pathname));
          if (!asset.startsWith(dist+'/')) throw Error('Not an asset');
          const body = readFileSync(asset);
          const contentType = { '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2' }[extname(asset)];
          return route.fulfill({ contentType: contentType ?? 'application/octet-stream', body });
        } catch { return route.fulfill({ status: 404 }); }
      });
      let vars, pixels;
      for (const variant of ['a','b','pf']) {
        const site = siteFor(variant);
        for (const [path, action, href = '/'] of screens) {
          const response = await render(variant, path);
          assert.equal(response.status, 200, path);
          document = await response.text();
          await page.goto('https://fixture.test'+path, { timeout: 10000 });
          if (path === '/admin/site') {
            await page.locator('[data-site-config-display-initialized="true"]').waitFor({ state: 'attached' });
          }
          const current = await page.locator('html').getAttribute('style');
          // DES-APP-2: FaberMax's own site's colours on every site's admin, not the edited site's.
          assert.match(current, /--site-color-bg:\s*#f7f6f0/);
          vars ??= current;
          assert.equal(current, vars);
          assert.equal(await page.locator('link[href*="fonts."], .fm-footer, .header-nav-root').count(), 0);
          const identity = page.locator('body > header a[href="/admin"]');
          assert.equal(await identity.textContent(), 'FaberMax');
          assert.equal(await page.getByRole('link', { name: 'FaberMax', exact: true }).count(), 1);
          assert.ok(!(await page.locator('body > header').innerText()).includes(site.identity.site_name));
          assert.equal(await identity.locator('*').count(), 0);
          assert.equal(await page.locator('h1').count(), 1);
          assert.equal(await page.locator('#orion-assistant').count(), 1);
          assert.equal(await page.locator('body').getAttribute('data-site-motion'), 'subtle');
          assert.equal(await page.locator('body').getAttribute('data-site-pictures'), 'whole');
          assert.equal(await page.getByRole('link', { name: 'View site ↗', exact: true }).count(), 0);
          const link = page.getByRole('link', { name: viewLabel, exact: true });
          assert.equal(await link.count(), 1, path);
          assert.equal(await page.locator('h1 + a').getAttribute('href'), href);
          assert.equal(await link.getAttribute('target'), '_blank');
          assert.match(await link.getAttribute('rel'), /\bnoopener\b/);
          if (action) assert.equal(await page.locator(`form[action="/admin/action/${action}"]`).count(), 1);
          if (path === '/admin') {
            const links = page.locator('ol a.home-tile');
            assert.deepEqual(await links.evaluateAll(as => as.map(a => a.getAttribute('href'))), [
              '/admin/site-profile', '/admin/site', '/admin/media/images', '/admin/pages', '/admin/headerNav', '/admin/footer', '/admin/export',
            ]);
            assert.deepEqual(await links.locator('.home-tile__title').allTextContents(), ['Site profile', 'Site settings', 'Media', 'Pages', 'Header', 'Footer', 'Publish']);
            assert.ok(document.includes('background:'+site.theme.colors.page.bg));
            assert.equal(await page.locator('h1').innerText(), site.identity.site_name);
            assert.equal((await page.locator('body').innerText()).split(site.identity.site_name).length - 1, 1);
          }
          if (path === '/admin/headerNav') assert.equal(await page.locator('#sticky').inputValue(), String(variant !== 'a'));
          if (path === '/admin/footer') assert.equal(await page.locator('#copyright_text').inputValue(), footer.content.copyright.text);
          if (path === '/admin/site') await checkSettingsRedraw(page, site, vars);
          if (path === '/admin/pages/2') assert.ok(await page.getByRole('link',{name:'Back to pages'}).isVisible());
          if (path === '/admin/media/images' && variant !== 'pf') {
            assert.equal(await page.locator('h1').evaluate(h => getComputedStyle(h.parentElement).display), 'flex', 'stylesheet loaded');
            const png = await page.screenshot({ fullPage: true, timeout: 10000 });
            pixels ??= png;
            assert.ok(pixels.equals(png), 'different site IDs/themes, same visible Media document');
          }
        }
      }
      for (const path of ['/admin/auth','/admin/signup']) {
        const html = await (await render('b', path)).text();
        assert.match(html, /data-site-surface="admin"/); assert.doesNotMatch(html, /class="header-nav-root|fonts.googleapis.com|id="orion-assistant"/);
        assert.ok(!html.includes(viewLabel));
      }
      assert.ok(calls.some(c => c.path === 'app-look' && !c.admin));
      assert.ok(calls.every(c => c.method === 'GET'));
    });

    await t.test('login and signup wear the FaberMax site, the admin its look, and both fall back', async () => {
      const errors = [];
      const consoleError = console.error;
      console.error = (...args) => { errors.push(args.join(' ')); };
      const part = (html, tag) => html.match(new RegExp(`<${tag}\\b[\\s\\S]*?</${tag}>`))?.[0] ?? '';
      const style = html => html.match(/<html lang="en" style="([^"]*)"/)?.[1] ?? '';
      const read = async (variant, path) => { const response = await render(variant, path); assert.equal(response.status, 200, path); return response.text(); };
      try {
        // DES-APP-1: FaberMax's header and footer around the unchanged form, the same on every site's address.
        const headers = new Set();
        for (const variant of ['a', 'b', 'pf']) {
          const html = await read(variant, '/admin/auth');
          assert.match(html, /<body class="g-body" data-site-surface="admin" data-app-frame="site"/);
          const header = part(html, 'header');
          assert.match(header, /^<header class="s-head pf-head/);
          assert.match(header, /<a class="s-name" data-site-brand-name href="\/">FaberMax<\/a>/);
          assert.match(header, /<a class="pf-last on" aria-current="page" href="\/login">Log in<\/a>/);
          assert.match(header, /href="\/pricing">Pricing</);
          assert.doesNotMatch(header, /signup|Studio/i);
          assert.match(part(html, 'footer'), /href="\/login"[^>]*>Log in</);
          assert.match(html, /<style data-site-look="own">/);
          assert.match(html, /<form autocomplete="off" method="POST" action="\/admin\/action\/auth\/login">/);
          assert.match(html, /name="email"[\s\S]*name="password"/);
          assert.doesNotMatch(html, /href="\/admin" class="font-semibold"/);
          assert.match(style(html), /--site-color-bg:\s*#f7f6f0/);
          assert.doesNotMatch(html, /#224466|#ffeecc/);
          headers.add(header);
        }
        assert.equal(headers.size, 1, 'one FaberMax header whichever site address');
        const signup = await read('b', '/admin/signup');
        assert.match(signup, /data-app-frame="site"/);
        assert.match(signup, /action="\/admin\/action\/auth\/signup"/);
        assert.doesNotMatch(part(signup, 'header'), /aria-current/);
        assert.deepEqual(errors, []);

        // DES-APP-2: the logo, when FaberMax has one, is the admin's mark; Preview's bar too.
        appLook.mode = 'logo';
        for (const path of ['/admin', '/admin/preview?id=3']) {
          const html = await read('a', path);
          assert.match(html, /<a href="\/admin" class="inline-flex items-center font-semibold"><img src="\/media\/sites\/fabermax\/logo.png" alt="FaberMax"/, path);
        }

        // DES-APP-3: unreadable, slow or undrawable look: a working plain frame, logged, retried next time.
        for (const mode of ['missing', 'slow', 'undrawable']) {
          appLook.mode = mode;
          errors.length = 0;
          for (const [path, action] of [['/admin/auth', 'login'], ['/admin/signup', 'signup']]) {
            const html = await read('b', path);
            assert.match(html, /<body data-site-surface="admin" data-app-frame="plain"/, `${mode} ${path}`);
            assert.match(html, /<header class="border-b[^"]*">\s*<a href="\/admin" class="font-semibold">FaberMax<\/a>\s*<\/header>/);
            assert.match(html, new RegExp(`action="/admin/action/auth/${action}"`));
            assert.match(html, /name="password"/);
            assert.doesNotMatch(html, /class="s-head|data-site-look/);
            // An unreadable look also leaves the theme fixed; an undrawable menu keeps FaberMax's colours.
            assert.match(style(html), mode === 'undrawable' ? /--site-color-bg:\s*#f7f6f0/ : /--site-color-bg:\s*#fafaf7/);
          }
          const admin = await read('b', '/admin');
          assert.match(style(admin), mode === 'undrawable' ? /--site-color-bg:\s*#f7f6f0/ : /--site-color-bg:\s*#fafaf7/);
          assert.ok(errors.length >= 2 && errors.every(line => line.startsWith('[app look] ') && !line.includes('\n')), `${mode}: ${errors}`);
        }
        appLook.mode = 'ok';
        assert.match(await read('b', '/admin/auth'), /data-app-frame="site"/, 'the next request tries the look again');
      } finally {
        appLook.mode = 'ok';
        console.error = consoleError;
      }
    });

    await t.test('Media shortcut and protected screens propagate redirects', async () => {
      const media = await render('pf', '/admin/media');
      assert.equal(media.status, 302);
      assert.equal(media.headers.get('location'), '/admin/media/images');
      const denied = await render('pf', '/admin/pages', { headers: {} });
      assert.equal(denied.status, 302);
      assert.equal(denied.headers.get('location'), '/admin/auth');
    });

    await t.test('the site list posts demo links and Publish shows the connected domain card', async () => {
      const read = globalThis.fetch;
      const email = 'owner@example.test';
      const invite = 'https://demo.example.test/admin/demo?invite_token=example';
      try {
        globalThis.fetch = async (input, init) => {
          const req = new Request(input, init);
          switch (new URL(req.url).pathname) {
            case '/api/admin/v1/sites/demo/demo-link':
              assert.equal(req.method, 'POST');
              assert.equal(req.headers.get('cookie'), cookie);
              assert.deepEqual(await req.json(), { email });
              return Response.json({ url: invite, email, expires_at: '2030-01-01' });
            case '/api/admin/v1/export/status':
              return Response.json({ repo_connection: { owner: 'studio', repo: 'folio' } });
            case '/api/admin/v1/custom-domain':
              return Response.json({ custom_domain: { domain: 'art.example.test', github_pages_host: 'studio.github.io' } });
            default: return read(input, init);
          }
        };
        const post = await render('pf', '/admin/sites', {
          method: 'POST', body: new URLSearchParams({ form: 'demo_link', site_slug: 'demo', email }),
        });
        assert.equal(post.status, 200);
        assert.ok((await post.text()).includes(invite));
        assert.ok(!(await (await render('pf', '/admin/sites')).text()).includes(invite));
        const publish = await render('pf', '/admin/export');
        assert.equal(publish.status, 200);
        assert.match(await publish.text(), /value="art\.example\.test"/);
      } finally { globalThis.fetch = read; }
    });

    await t.test('GET only reads the selected saved page, after auth', async () => {
      for (const query of ['', '?id=0', '?id=-1', '?id=1.5', '?id=3e0', '?id=9007199254740992', '?id=99', '?id=3']) {
        calls.length = 0;
        const response = await render('pf', '/admin/preview'+query);
        assert.match(response.headers.get('x-robots-tag'), /noindex/);
        assert.match(response.headers.get('cache-control'), /no-store/);
        assert.equal(response.status, query === '?id=3' ? 200 : 404);
        const html = await response.text();
        assert.equal(html.includes('Private saved page'), query === '?id=3');
        const reads = calls.filter(c => c.path.startsWith('pages/'));
        assert.deepEqual(reads.map(c => c.path), query === '?id=3' ? ['pages/3'] : query === '?id=99' ? ['pages/99'] : []);
        assert.ok(reads.every(c => c.admin && c.cookie === cookie && c.host === 'pf.fixture.test'));
        assert.ok(calls.every(c => c.method === 'GET'));
      }
      calls.length = 0;
      const denied = await render('a', '/admin/preview?id=3', { headers: {} });
      assert.equal(denied.status, 302);
      assert.equal(denied.headers.get('location'), '/admin/auth');
      assert.ok(!calls.some(c => c.path === 'pages/3'));
    });

    await t.test('POST still validates unsaved edits and returns the complete Preview regardless of stored design', async () => {
      const path = '/admin/preview';
      const edit = { schema: 'page.sections.v1', sections: [{ id: 'words', type: 'slot_section', layout: 'slot_section.text', content: { values: { body: 'Unsaved fixture words' } } }] };
      const post = content => ({ method: 'POST', body: new URLSearchParams({ id: '3', content_json: content }) });
      for (const variant of ['a','pf']) {
        const init = post(JSON.stringify(edit));
        calls.length = 0;
        const html = await (await render(variant, path, init)).text();
        assert.match(html, /Unsaved fixture words/); assert.ok(!html.includes(viewLabel));
        assert.deepEqual(calls.filter(c => c.method !== 'GET').map(c => c.path), ['pages/3/preview']);
        const drawing = previewDocument(html);
        assert.match(drawing, /class="s-head/); assert.doesNotMatch(drawing, /fm-admin-bar/);
      }
      for (const bad of ['{','{}']) assert.match(await (await render('a',path,post(bad))).text(), /preview could not be made/);
    });

    await t.test('complete Picture First public and export documents draw the site rather than the admin shell', async () => {
      const pf = await pictureFirstDocuments(front, join(root, 'pf-cache'));
      for (const html of Object.values(pf)) {
        assert.match(html, /Quiet words and/);
        assert.match(html, /data-site-look="own"/);
        assert.doesNotMatch(html, /fm-admin-bar|data-site-surface="admin"/);
      }
      const site = siteFor('a');
      for (const [file, data] of Object.entries({ 'site.json': { site_config: site, header_nav: {}, footer }, 'pages.json': { items: pages.filter(p => p.published) }, 'media.json': { items: [] } })) writeFileSync(join(root,file),JSON.stringify(data));
      try {
        for (const mode of ['public','export']) {
          if (mode === 'export') process.env.CMS_EXPORT_SNAPSHOT_DIR = root;
          const candidate = await (await render('a', pages[1].path, { headers: {} })).text();
          assert.match(candidate, /class="s-head/); assert.match(candidate, /class="s-foot/); assert.ok(!candidate.includes(viewLabel));
          assert.doesNotMatch(candidate, /data-site-surface="admin"|id="orion-assistant"/, mode);
        }
      } finally { delete process.env.CMS_EXPORT_SNAPSHOT_DIR; }
    });
  } finally {
    globalThis.fetch = originalFetch;
    if (originalBase === undefined) delete process.env.API_BASE_URL; else process.env.API_BASE_URL = originalBase;
    if (browser) await bounded(browser.close());
    rmSync(root, { recursive: true, force: true });
  }
});
