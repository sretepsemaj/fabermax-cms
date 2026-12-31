import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { buildApp, front } from '../../../support/admin-boundary-app.mjs';
import { bounded } from '../../../support/picture-first-copies.mjs';
import { previewDocument } from '../../../support/preview-document.mjs';
import { backend, cookie, pages, siteFor } from '../../../support/admin-boundary-backend.mjs';

test('DES-ONE-1: private saved and unsaved Preview; stale settings form saves and reloads', {timeout:120000}, async () => {
  const root = mkdtempSync(join(tmpdir(), 'one-design-')), previous = globalThis.fetch, base = process.env.API_BASE_URL;
  try {
    const app = await buildApp(root, (_, routes) => {
      const path = 'admin/action/site/save.ts'; mkdirSync(dirname(join(routes, path)), {recursive:true});
      cpSync(join(front, 'src/pages', path), join(routes, path));
    });
    process.env.API_BASE_URL = 'http://api.invalid/api/';
    const original = structuredClone(pages), calls = [], read = backend(calls);
    let site;
    globalThis.fetch = async (input, init) => {
      const req = new Request(input, init);
      if (new URL(req.url).pathname.endsWith('/site-config') && req.headers.get('cookie') === cookie) {
        if (req.method === 'PUT') site = await req.json();
        return Response.json(site);
      }
      return read(req);
    };
    const render = (path, body) => bounded(app.render(new Request('https://a.fixture.test'+path, {
      method:body ? 'POST':'GET', headers:{cookie,origin:'https://a.fixture.test'}, body:body && new URLSearchParams(body),
    })), path);
    for (const design of [undefined, 'classic', 'picture_first']) {
      site = siteFor('a'); site.identity.page_design = design;
      for (const [path, body, words] of [
        ['/admin/preview?id=3', undefined, 'Private saved page'],
        ['/admin/preview', {id:'3', content_json:JSON.stringify({schema:'page.sections.v1',sections:[{id:'edit',type:'slot_section',layout:'slot_section.text',content:{values:{body:'Unsaved words'}}}]})}, 'Unsaved words'],
      ]) {
        const response = await render(path, body); assert.equal(response.status,200);
        assert.equal(response.headers.get('x-robots-tag'),'noindex'); assert.equal(response.headers.get('cache-control'),'private, no-store');
        const html = await response.text(); assert.ok(html.includes(words)); assert.match(html,/data-site-surface="admin"/); assert.match(previewDocument(html),/class="s-head/);
      }
      assert.deepEqual(pages,original);
      const settings = await (await render('/admin/site')).text(); assert.doesNotMatch(settings,/name="page_design"/);
      const save = await render('/admin/action/site/save', {page_design:'classic',site_name:'Reopened studio',tagline:'Tag',look:'own',logo_alt_text:'Logo',default_seo_title:'Search',theme_colors_page_text:'#765432',primary_font:'arial'});
      assert.equal(save.status,303); assert.ok(!Object.hasOwn(site.identity,'page_design'), 'DES-ONE-5: no page design is sent'); assert.equal(site.identity.tagline,'Tag');
      assert.equal(site.identity.look,'own'); assert.equal(site.identity.logo_alt_text,'Logo'); assert.equal(site.seo_defaults.title,'Search');
      assert.ok(!Object.hasOwn(site.theme,'colors')); assert.equal(site.theme.fonts.primary,'arial');
      assert.match(await (await render('/admin/site')).text(),/Reopened studio/);
    }
    assert.deepEqual(calls.filter(c=>c.method!=='GET').map(c=>c.path),Array(3).fill('pages/3/preview'));
  } finally { globalThis.fetch=previous; if(base===undefined) delete process.env.API_BASE_URL; else process.env.API_BASE_URL=base; rmSync(root,{recursive:true,force:true}); }
});
