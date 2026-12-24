import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { astro, root, start } from '../../support/picture-first-copies.mjs';
import { footerFixture } from './footer-fixture.mjs';
import { forEachScreen } from './screens/screen-helper.ts';

// Verbatim c1c3eea sources, transformed by Vite at their original IDs, not by
// Node's TS loader (the document contains serialized function source).
const sources = new Map(['parts/footer/index.ts','parts/footer/styles.ts','parts/footer/configured-styles.ts',
  'skin/Home.css.ts','templates/home/index.ts','templates/home/own.ts','templates/home/doors.ts'].map(file =>
  [join(root,'src/designs/picture-first',file), readFileSync(join(root,'tests/fixtures/fmcms52-base',file+'.txt'),'utf8')]));
const reference = {name:'base-home-footer', enforce:'pre', load:id => sources.get(id)};
const footer = html => html.match(/<footer\b[^]*?<\/footer>/)?.[0] ?? '';
function fixture(kind, look, mode) {
  const d = kind === 'Mary' ? JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json',import.meta.url))) : footerFixture();
  Object.assign(d.site.identity, {look,page_design:'picture_first'});
  d.site.theme = {...d.site.theme,fonts:{}};
  d.header = {layout_preset:'picture-first',sticky:false};
  const full = footerFixture().footer;
  full.layout_preset = 'centered_v2';
  d.footer = {full, absent:undefined, partial:{show_site_name:false, enabled:false},
    disabled:{...full, enabled:false}, name:{...full,show_logo:false}, logo:{...full,show_site_name:false}}[mode];
  if (kind === 'own' || kind === 'doors') {
    const photos = d.media.slice(0,2).map(m => ({source:'path',path:m.file_path,alt:m.alt_text}));
    const doors = kind === 'doors';
    d.pages[0].content.sections = [{type:'slot_section',layout:doors?'slot_section.doorways':'slot_section.gallery_strip',content:{values:doors ?
      {doors:photos.map((photo,i)=>({photo,title:'Door '+i,action:{label:'Enter',href:'/work'}}))} :
      {photos:photos.map(photo=>({photo,title:photo.alt}))}}}];
  }
  return d;
}

async function collect(base) {
  const h = await start(false,false,base?[reference]:[]), drawings = new Map();
  try {
    const {drawPictureFirstExport,requiredPictureFirstPaths} = await h.load('src/features/export/pictureFirst.ts');
    for (const look of ['own','picture_first']) for (const kind of ['Mary','featured','own','doors']) {
      for (const mode of kind === 'Mary' ? ['absent','full'] : ['absent','partial','full','disabled','name','logo']) {
        const d = fixture(kind,look,mode), docs = new Map();
        Object.assign(h.state,{pages:d.pages,media:d.media,footer:d.footer,header:d.header});
        const paths = kind === 'Mary' || kind === 'featured' && ['absent','full'].includes(mode) ? [...requiredPictureFirstPaths(d),'/missing'] : ['/','/about'];
        for (const path of paths) {
          const ctx = astro(h.state.host,path), live = await h.respond(ctx,d.site,path);
          const saved = await drawPictureFirstExport(d,path,ctx.url.href);
          assert.equal(saved.status,path==='/missing'?404:200);
          assert.equal(live.status,saved.status); assert.equal(await live.text(),saved.html);
          docs.set(path,saved.html);
        }
        drawings.set(`${kind}/${look}/${mode}`,docs);
      }
    }
    return drawings;
  } finally { await h.close(); }
}

function boxes() {
  const elements = document.querySelectorAll('header,.h-stage,.h-door-list,.h-picture,.h-door img,.h-picture img,.g-words,.h-dots,.h-door h2,.h-door .g-ask');
  return [...elements].map(e => {const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height];});
}

test('DES-FTR-3: shared footer, c1c3eea document bytes and five-screen presentation', {timeout:180000}, async () => {
  const base = await collect(true), now = await collect(false);
  for (const [key,docs] of now) {
    const old = base.get(key), home = docs.get('/'), f = footer(home);
    assert.equal(f,footer(docs.get('/about')),key);
    assert.equal(Boolean(f),!key.endsWith('/disabled'),key);
    if (key.endsWith('/full')) for (const value of ['data-layout="centered_v2"','Footer only','Made by','Studio online','Notes &lt;1&gt;']) assert.ok(f.includes(value),value);
    if (key.endsWith('/name') || key.endsWith('/logo')) {
      assert.equal(f.includes('class="s-name"'),key.endsWith('/name'));
      assert.equal(f.includes('<img'),key.endsWith('/logo'));
    }
    assert.doesNotMatch(home,/<nav class="h-foot"/);
    for (const [path,html] of docs) if (path!=='/') assert.ok(html===old.get(path),key+' '+path+' changed');
    for (const pattern of [/<header\b[^]*?<\/header>/g,/<section class="g-stage h-stage"[^]*?<\/section>|<main class="h-door-list"[^]*?<\/main>/g,/<script\b[^]*?<\/script>/g]) {
      assert.deepEqual(home.match(pattern),old.get('/').match(pattern),key);
    }
  }
  await forEachScreen('about:blank', async (page,{size}) => {
    let doc;
    await page.route('https://gallery.test/**', route => {
      const path = new URL(route.request().url()).pathname;
      if (path==='/') return route.fulfill({contentType:'text/html',body:doc});
      if (/^\/media\/(?:logo|study-[0-5])\.svg$/.test(path)) return route.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"/>'});
      return route.fulfill({status:404,body:''});
    });
    await page.addInitScript(()=>{Date.now=()=>4000;});
    for (const [key,docs] of now) {
      if (key.startsWith('Mary/') || !/\/(?:absent|full)$/.test(key)) continue;
      const visit = async html => {doc=html;await page.goto('https://gallery.test/',{waitUntil:'load',timeout:6000});};
      await visit(base.get(key).get('/')); const before = await page.evaluate(boxes);
      await visit(docs.get('/')); assert.deepEqual(await page.evaluate(boxes),before,key+' '+size.name);
      const geometry = await page.evaluate(()=>({side:document.documentElement.scrollWidth,top:document.querySelector('footer').getBoundingClientRect().top,
        end:document.querySelector('.h-stage,.h-door-list').getBoundingClientRect().bottom}));
      assert.ok(geometry.side<=size.width && geometry.top>=size.height && geometry.top>=geometry.end-1,key);
      await page.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));
      assert.ok(await page.locator('footer').evaluate(e=>scrollY>0 && e.getBoundingClientRect().bottom<=innerHeight+1));
    }
  });
});
