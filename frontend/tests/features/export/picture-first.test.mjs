import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { createServer } from 'vite';
import { astro, bounded, start } from '../../support/picture-first-copies.mjs';
import { readingFixture } from '../../designs/picture-first/content-reading-fixture.ts';

const root = resolve(import.meta.dirname, '../../..');
const fixtureFile = resolve(root, 'tests/designs/fixtures/mary/cms-live.json');
const original = readFileSync(fixtureFile, 'utf8');
const fixture = JSON.parse(original);
function snapshot(dir, { broken = false, design = 'picture_first' } = {}) {
  const data = structuredClone(fixture);
  data.site.identity.page_design = design;
  if (broken) {
    data.pages.find(p => p.path === '/contact').content.sections = [{ id: 'broken-contact', type: 'slot_section', layout: 'slot_section.hero', content: { values: { title: 'Unsupported' } } }];
    const scene = data.pages.find(p => p.path === '/about').content.sections.find(s => s.layout === 'slot_section.picture_scenes');
    const parts = scene.content.values.sections;
    scene.content.values.sections = Array.from({ length: 5 }, (_, i) => structuredClone(parts[i % parts.length]));
  }
  mkdirSync(dir, { recursive: true });
  writeFileSync(resolve(dir, 'site.json'), JSON.stringify({ site_config: data.site, footer: { show_site_name: true } }));
  writeFileSync(resolve(dir, 'pages.json'), JSON.stringify({ items: data.pages }));
  writeFileSync(resolve(dir, 'media.json'), JSON.stringify({ items: data.media }));
  writeFileSync(resolve(dir, 'manifest.json'), JSON.stringify({ settings: { base_path: '/folio', public_site_url: 'https://static.example' } }));
  return data;
}
function child(dir, env = {}, args = []) {
  return spawnSync(process.execPath, [resolve(root, 'src/features/export/checkPictureFirst.mjs'), dir, ...args], {
    cwd: resolve(root, '..'), encoding: 'utf8', timeout: 30000,
    env: { ...process.env, CMS_EXPORT_BASE_PATH: '/folio', CMS_EXPORT_SITE_URL: 'https://static.example', CMS_LOCAL_DEMO: 'false', ...env },
  });
}
function check(dir, env) {
  const result = child(dir, env); assert.ifError(result.error); assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout).issues;
}

test('DES-MNU-2: exported menu children follow their parent; the grid switch stays independent', {timeout:30000}, async()=>{
  const temp=mkdtempSync(resolve(tmpdir(),'export-menu-'));
  const oldDir=process.env.CMS_EXPORT_SNAPSHOT_DIR;
  let server;
  try {
    process.env.CMS_EXPORT_SNAPSHOT_DIR=temp;
    snapshot(temp);
    const {data,about}=readingFixture();
    const hub=data.pages.find(p=>p.path==='/pastels');
    const gallery=data.pages.find(p=>p.nav_parent_id===hub.id);
    const press=data.pages.find(p=>p.nav_parent_id===about.id);
    server=await createServer({root,base:'/folio/',configFile:false,envFile:false,cacheDir:resolve(temp,'vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false,hmr:false}});
    const {exportDrawingSnapshot,requiredPictureFirstPaths,drawPictureFirstExport}=await server.ssrLoadModule('/src/features/export/pictureFirst.ts');
    for(const on of [true,false]){
      for(const p of [hub,about])p.show_children_as_dropdown=on;
      writeFileSync(resolve(temp,'pages.json'),JSON.stringify({items:data.pages}));
      const saved=exportDrawingSnapshot();
      for(const path of [...requiredPictureFirstPaths(saved),'/missing']){
        const {status,html}=await drawPictureFirstExport(saved,path,'https://fixture.test/folio'+path);
        assert.equal(status,path==='/missing'?404:200);
        const head=html.match(/<header\b[^]*?<\/header>/)[0];
        for(const child of [gallery,press]){
          // Match the labelled page entries, not the grid symbol, which can
          // legitimately point at the same address in the very same header.
          const entry=`href="/folio${child.path}">${child.nav_label||child.title}</a>`;
          assert.equal(head.split(entry).length-1,on?2:0,path+' '+child.path);
        }
        if(path===gallery.path+'/all')assert.ok(head.includes(`class="g-view" href="/folio${gallery.path}" aria-label="Back to the gallery"`));
      }
    }
  }finally{
    if(oldDir===undefined)delete process.env.CMS_EXPORT_SNAPSHOT_DIR;else process.env.CMS_EXPORT_SNAPSHOT_DIR=oldDir;
    if(server)await server.close();rmSync(temp,{recursive:true,force:true});
  }
});

test('DES-ALL-4 real CLI: all pages, broken eligible pictures, drafts, collisions and gates', { timeout: 100000 }, () => {
  const temp = mkdtempSync(resolve(tmpdir(), 'export-check-test-'));
  try {
    const good = resolve(temp, 'good'), broken = resolve(temp, 'broken');
    snapshot(good); const data = snapshot(broken, { broken: true });
    assert.deepEqual(check(good), []);
    const issues = check(broken);
    assert.deepEqual(issues.map(i => i.location).sort(), ['/about', '/contact']);
    for (const issue of issues) {
      assert.equal(issue.code, 'picture_first_page'); assert.equal(issue.severity, 'error');
      assert.match(issue.message, /Remove|different section/); assert.doesNotMatch(issue.message, /slot_section/);
      assert.ok(issue.details.sectionPosition >= 1); assert.ok(issue.details.sectionId); assert.ok(issue.details.technicalMessage);
    }
    assert.equal(issues.find(i => i.location === '/about').details.reasonCode, 'too_many_pictures');
    assert.equal(issues.find(i => i.location === '/contact').details.reasonCode, 'unsupported_section');
    for (const page of data.pages) if (['/about', '/contact'].includes(page.path)) page.published = false;
    writeFileSync(resolve(broken, 'pages.json'), JSON.stringify({ items: data.pages }));
    assert.deepEqual(check(broken), [], 'drafts are not checked');
    const picture = data.media.find(m => m.media_type === 'image' && m.media_role === 'media_image' && m.collection && m.category && m.slug);
    picture.width = 0;
    const path = `/${picture.collection}/${picture.category}/${picture.slug}`;
    writeFileSync(resolve(broken, 'media.json'), JSON.stringify({ items: data.media }));
    assert.ok(check(broken).some(i => i.location === path), 'translator omission is a required-page failure');
    data.pages.push({ ...data.pages.find(p => p.path === '/about'), path, published: false });
    writeFileSync(resolve(broken, 'pages.json'), JSON.stringify({ items: data.pages }));
    assert.ok(!check(broken).some(i => i.location === path), 'draft reservation outranks a picture');
    snapshot(broken, { broken: true, design: 'classic' }); assert.deepEqual(check(broken), issues);
    snapshot(broken, { broken: true }); assert.deepEqual(check(broken, { CMS_LOCAL_DEMO: 'true' }), issues);
    writeFileSync(resolve(good, 'pages.json'), '{}'); assert.notEqual(child(good).status, 0);
    assert.equal(readFileSync(fixtureFile, 'utf8'), original);
  } finally { rmSync(temp, { recursive: true, force: true }); }
});

test('import HTML mode is opt-in; default protocol bytes and drawing issues are unchanged', { timeout: 30000 }, () => {
  const temp = mkdtempSync(resolve(tmpdir(), 'import-html-check-'));
  try {
    const data = snapshot(temp);
    assert.equal(child(temp).stdout, '{"issues":[]}\n');
    const withHtml = child(temp, {}, ['--include-html']);
    assert.ifError(withHtml.error); assert.equal(withHtml.status, 0, withHtml.stderr);
    const result = JSON.parse(withHtml.stdout);
    assert.deepEqual(result.issues, []);
    for (const page of data.pages.filter(p => p.published)) assert.match(result.routes[page.path], /<!doctype html>/i);
    for (const item of data.media.filter(m => m.media_type === 'image' && m.media_role === 'media_image' && m.collection && m.category && m.slug)) {
      const path = `/${item.collection}/${item.category}/${item.slug}`;
      if (!data.pages.some(p => p.path === path)) assert.ok(result.routes[path].includes(item.file_path));
    }
    snapshot(temp, { broken: true });
    const normal = child(temp), html = child(temp, {}, ['--include-html']);
    assert.equal(normal.status, 0); assert.equal(html.status, 0);
    const broken = JSON.parse(html.stdout);
    assert.equal(normal.stdout, JSON.stringify({ issues: broken.issues }) + '\n');
    assert.ok(!('/about' in broken.routes) && !('/contact' in broken.routes));
    assert.ok('/' in broken.routes, 'later/other pages still draw');
  } finally { rmSync(temp, { recursive: true, force: true }); }
});

test('DES-CNT-3: live, Preview and export draw the saved split on both story templates', { timeout: 30000 }, async () => {
  const h = await start(false);
  try {
    const data = structuredClone(fixture);
    data.site.identity.page_design = 'picture_first';
    h.state.pages = data.pages; h.state.media = data.media;
    const { drawPictureFirstExport } = await h.load('src/features/export/pictureFirst.ts');
    for (const p of data.pages.filter(p => p.published && ['content', 'contact'].includes(p.template))) {
      for (const address of [p.path, `/admin/preview?id=${p.id}`]) {
        const ctx = astro(h.state.host, address);
        let baseline;
        for (const value of [undefined, 'picture_larger', 'half']) {
          if (value === undefined) delete p.content.picture_split; else p.content.picture_split = value;
          const response = await h.respond(ctx, data.site, p.path);
          assert.equal(response.status, 200);
          const html = await bounded(response.text());
          const exported = await bounded(drawPictureFirstExport({ ...data, footer: { show_site_name: true } }, p.path, ctx.url.href));
          assert.equal(exported.status, 200); assert.equal(exported.html, html);
          if (!value) baseline = html;
          else if (value === 'picture_larger') assert.equal(html, baseline);
          else assert.notEqual(html, baseline);
        }
        delete p.content.picture_split;
      }
    }
  } finally { await h.close(); }
});

test('DES-ALL-4 rejected footer load names the export page; live and preview retain default footer', { timeout: 30000 }, async () => {
  const h = await start(false);
  try {
    const data = structuredClone(fixture);
    data.site.identity.page_design = 'picture_first';
    h.state.pages = data.pages; h.state.media = data.media;
    const respond = (context = astro(h.state.host)) => h.respond(context, data.site, '/about');
    const expected = await (await respond()).text();
    const previewContext = astro(h.state.host, '/admin/preview?id=123');
    const expectedPreview = await (await respond(previewContext)).text();
    h.state.failLoad = 'footer';
    const live = await respond();
    assert.equal(live.status, 200); assert.equal(await live.text(), expected);
    process.env.CMS_EXPORT_SNAPSHOT_DIR = '/controlled-snapshot';
    const preview = await respond(previewContext);
    assert.equal(preview.status, 200); assert.equal(await preview.text(), expectedPreview);
    const io = [h.state.puts.length, h.state.gets.length];
    await assert.rejects(respond({ ...astro(h.state.host, '/about', { siteMember: true }), isPrerendered: true }), error => {
      assert.deepEqual(error.issue, {
        code: 'picture_first_page', severity: 'error', location: '/about',
        message: "This page can't be shown in Picture First right now.",
        details: { technicalMessage: 'footer unavailable' },
      });
      assert.equal(error.message, 'PICTURE_FIRST_EXPORT_ISSUE ' + JSON.stringify(error.issue));
      return true;
    });
    assert.deepEqual([h.state.puts.length, h.state.gets.length], io, 'export never accesses copies');
  } finally { await h.close(); }
});

test('DES-ALL-4 actual snapshot response: success, structured throwing, absent 404, no CMS/copies/admin', { timeout: 30000 }, async () => {
  const temp = mkdtempSync(resolve(tmpdir(), 'export-response-test-'));
  const keys = ['CMS_EXPORT_SNAPSHOT_DIR', 'CMS_EXPORT_BASE_PATH', 'CMS_EXPORT_SITE_URL', 'CMS_LOCAL_DEMO'];
  const old = keys.map(key => process.env[key]); const oldFetch = globalThis.fetch;
  let server;
  try {
    const dir = resolve(temp, 'snapshot'), data = snapshot(dir);
    Object.assign(process.env, { CMS_EXPORT_SNAPSHOT_DIR: dir, CMS_EXPORT_BASE_PATH: '/folio', CMS_EXPORT_SITE_URL: 'https://static.example', CMS_LOCAL_DEMO: 'false' });
    globalThis.fetch = () => { throw Error('No network permitted'); };
    server = await createServer({ root, base: '/folio/', configFile: false, envFile: false, cacheDir: resolve(temp, 'cache'), logLevel: 'error', server: { middlewareMode: true, watch: null, ws: false, hmr: false } });
    const { pictureFirstResponse } = await server.ssrLoadModule(resolve(root, 'src/features/pages/public/pictureFirst.ts'));
    const astro = path => ({ locals: { siteMember: true }, isPrerendered: true, site: new URL('https://static.example'), url: new URL('https://static.example/folio' + path), request: new Request('https://static.example/folio' + path) });
    let response = await pictureFirstResponse(astro('/about'), data.site, '/about');
    assert.equal(response.status, 200); let html = await response.text();
    assert.match(html, /class="s-head"/); assert.doesNotMatch(html, /fm-admin-bar/); assert.equal(response.headers.get('x-picture-first-copy'), null);
    snapshot(dir, { broken: true });
    const issues = check(dir);
    for (const path of ['/about', '/contact']) await assert.rejects(pictureFirstResponse(astro(path), data.site, path), error => {
      assert.deepEqual(error.issue, issues.find(i => i.location === path));
      assert.ok(error.message.startsWith('PICTURE_FIRST_EXPORT_ISSUE ')); return true;
    });
    response = await pictureFirstResponse(astro('/missing'), data.site, '/missing');
    assert.equal(response.status, 404); html = await response.text();
    assert.match(html, /Page not found/); assert.match(html, /class="s-head"/); assert.match(html, /href="\/folio\/"/); assert.doesNotMatch(html, /fm-admin-bar/);
    for (const local of ['false', 'true']) for (const design of ['classic', undefined, 'picture_first']) {
      process.env.CMS_LOCAL_DEMO = local;
      await assert.rejects(pictureFirstResponse(astro('/about'), { ...data.site, identity: { ...data.site.identity, page_design: design } }, '/about'),
        error => { assert.deepEqual(error.issue, issues.find(i => i.location === '/about')); return true; });
    }
  } finally {
    if (server) await server.close(); globalThis.fetch = oldFetch;
    keys.forEach((key, i) => { if (old[i] === undefined) delete process.env[key]; else process.env[key] = old[i]; });
    rmSync(temp, { recursive: true, force: true });
  }
});
