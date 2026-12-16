import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { createServer } from 'vite';
import { astro, start } from '../../support/picture-first-copies.mjs';
import { chromium } from 'playwright';
import { lookFixture } from './look-fixture.mjs';
import { bounded } from './screens/screen-helper.ts';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';

function fixture() {
  const d = lookFixture('picture-first');
  Object.assign(d.site.identity,{logo_path:'/media/logo.svg',logo_alt_text:'Studio logo',look:'picture_first'});
  d.footer = {enabled:true,layout_preset:'compact',content_width:'site',text_direction:'ltr',show_site_name:true,show_logo:true,
    brand_layout:'inline',logo_max_height:'sm',show_page_links:true,show_custom_links:true,link_layout:'inline',
    show_top_border:true,border_thickness:'medium',show_copyright:true,show_tagline:true,show_social_links:true,
    content:{tagline:'Footer only',copyright:{mode:'custom',text:'Made by {site_name}'},
      custom_links:[{id:'a',label:'Notes <1>',href:'/about?q=1#notes',target:'self'},{id:'z',label:'Outside',href:'https://outside.test',target:'blank'}],
      social_links:[{id:'s',platform:'social',label:'Studio online',href:'/contact'}]}};
  return d;
}
const foot = html => html.match(/<footer\b[^]*?<\/footer>|<nav class="h-foot"[^]*?<\/nav>/)?.[0] ?? '';

test('DES-FTR-1 DES-FTR-2: full footer settings survive both public adapter paths', {timeout:20000}, async () => {
  const h = await start(false);
  try {
    const d = fixture();
    Object.assign(h.state,{footer:d.footer,header:d.header,pages:d.pages,media:d.media});
    for (const look of ['picture_first','own']) for (const url of ['/about','/admin/preview/pages/4']) {
      d.site.identity.look = look;
      for (const path of ['/','/about']) {
        const response = await h.respond(astro(h.state.host,url),d.site,path);
        assert.equal(response.status,200);
        const f = foot(await response.text());
        assert.ok(f.includes('Studio online') && f.includes('Notes &lt;1&gt;'));
        assert.equal(f.includes('Footer only'),path !== '/');
      }
    }
  } finally { await h.close(); }
});

test('DES-FTR-1 DES-FTR-2: complete snapshots, prefixes, toggles and edits to the preserved preset', async t => {
  t.mock.timers.enable({apis:['Date'],now:new Date('2030-06-15')});
  const tmp = mkdtempSync(join(tmpdir(),'footer-export-'));
  const vite = await createServer({root:resolve(import.meta.dirname,'../../..'),configFile:false,envFile:false,base:'/folio/',cacheDir:tmp,server:{middlewareMode:true,watch:null,hmr:false,ws:false}});
  try {
    const {requiredPictureFirstPaths,drawPictureFirstExport} = await vite.ssrLoadModule('/src/features/export/pictureFirst.ts');
    const d = fixture();
    d.footer.content.custom_links.push({id:'bad',label:'Unsafe URL',href:'javascript:alert(1)',target:'self'});
    for (const own of [false,true]) {
      d.site.identity.look = own ? 'own' : 'picture_first';
      for (const path of [...requiredPictureFirstPaths(d),'/absent']) {
        const {html,status} = await drawPictureFirstExport(d,path,'https://example.test/folio'+path);
        assert.equal(status,path === '/absent' ? 404 : 200);
        const f = foot(html);
        for (const href of ['/folio/about?q=1#notes','/folio/contact','https://outside.test']) assert.ok(f.includes(`href="${href}"`),path+' '+href);
        assert.ok(!f.includes('Unsafe URL'));
        assert.match(f,/href="https:\/\/outside.test" target="_blank" rel="noopener noreferrer"/);
        assert.ok(f.includes('Notes &lt;1&gt;'));
        assert.equal(f.includes('src="/folio/media/logo.svg"'),path !== '/');
        assert.equal(f.includes('Made by quiet studio'),path !== '/');
        assert.equal(f.includes('Footer only'),path !== '/');
        assert.ok(!f.includes(d.site.identity.tagline));
      }
    }
    for (const layout_preset of ['compact','picture-first']) {
      Object.assign(d.footer,{layout_preset,content_width:'full'});
      for (const [key,marker] of [['show_logo','<img'],['show_site_name','class="s-name"'],['show_page_links','>Work<'],['show_custom_links','Outside'],['show_social_links','Studio online'],['show_tagline','Footer only'],['show_copyright','Made by']]) {
        d.footer[key] = false;
        assert.ok(!foot((await renderSitePage({...d,path:'/about'})).html).includes(marker),key);
        d.footer[key] = true;
        assert.ok(foot((await renderSitePage({...d,path:'/about'})).html).includes(marker),key);
      }
    }
    for (const mode of ['generated','hidden']) {
      d.footer.content.copyright.mode = mode;
      assert.equal(foot((await renderSitePage({...d,path:'/about'})).html).includes('© 2030 quiet studio'), mode === 'generated');
    }
    d.footer.enabled = false;
    for (const path of ['/about','/']) assert.equal(foot((await renderSitePage({...d,path})).html),'',path);
    const photo={source:'path',path:d.media[0].file_path,alt:'Slide'};
    for (const [layout,values] of [['gallery_strip',{photos:[{photo}]}],['doorways',{doors:[{title:'Work',photo,action:{label:'Enter',target_type:'cms_page',href:'/work',page_id:2}}]}]]) {
      d.pages[0].content.sections=[{type:'slot_section',layout:'slot_section.'+layout,content:{values}}];
      for (const enabled of [false,true]) {
        d.footer.enabled=enabled;
        const f=foot((await renderSitePage({...d,path:'/'})).html);
        assert.equal(f.includes('Studio online'),enabled);assert.equal(Boolean(f),enabled);assert.doesNotMatch(f,/<img|Footer only|quiet studio/);
      }
    }
  } finally { await vite.close(); rmSync(tmp,{recursive:true,force:true}); }
});

test('DES-FTR-1 DES-FTR-2: visible geometry at five screens and both motion preferences without JavaScript', {timeout:180000}, async () => {
  const browser = await chromium.launch({timeout:10000});
  try {
    const d = fixture();
    for (const size of TESTED_SIZES) for (const reducedMotion of ['reduce','no-preference']) {
      const ctx = await bounded(browser.newContext({viewport:size,reducedMotion,javaScriptEnabled:false}));
      try {
        await ctx.route('**/*', route=>route.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80"/>'}));
        const page = await bounded(ctx.newPage());page.setDefaultTimeout(3000);
        const layouts = ['minimal','brand-links-copyright','columns','centered','compact','columns_v2','centered_v2','brand_navigation'];
        for (const [i,layout_preset] of layouts.entries()) for (const home of [false,true]) {
          const stacked = Boolean(i%2), height = [28,36,48][i%3], border=i%4;
          Object.assign(d.footer,{layout_preset,brand_layout:stacked?'stacked':'inline',logo_max_height:['sm','md','lg'][i%3],
            text_direction:stacked?'rtl':'ltr',link_layout:['inline','columns','stacked'][i%3],content_width:['site','wide','full'][i%3],border_thickness:['none','thin','medium','thick'][border],show_top_border:i!==4});
          const {html} = await renderSitePage({...d,path:home?'/':'/about',imageUrl:path=>'https://images.test'+path});
          await page.setContent(html,{timeout:5000});
          const root=page.locator(home?'.h-foot':'.s-foot');
          const box=selector=>root.locator(selector).boundingBox();
          assert.ok(await root.isVisible());
          assert.equal(await root.getByRole('link',{name:'Outside',exact:true}).count(),1);
          const inner=await box('[data-pf-footer-inner]');
          assert.equal(inner.width,Math.min(size.width,[1152,1440,Infinity][i%3]));
          const computed=await root.evaluate(e=>[getComputedStyle(e).direction,parseFloat(getComputedStyle(e).borderTopWidth),document.documentElement.scrollWidth]);
          assert.deepEqual(computed,[d.footer.text_direction,i===4?0:border,size.width]);
          const group=await box('[data-pf-footer-page-links]'), custom=await box('[data-pf-footer-custom-links]');
          if (i%3===1 && size.width>=820) assert.ok(Math.abs(group.y-custom.y)<1);
          if (i%3===2) {const a=await box('[data-pf-footer-page-links] a:first-child'),b=await box('[data-pf-footer-page-links] a:nth-child(2)');assert.ok(b.y>=a.y+a.height);}
          if (home) {assert.equal(await root.locator('img,.s-name,p').count(),0);continue;}
          const logo=await box('img'), name=await box('.s-name');
          assert.equal(logo.height,height*(layout_preset==='brand_navigation'?2:1));
          assert.ok(stacked ? name.y>=logo.y+logo.height : Math.abs(logo.y+logo.height/2-name.y-name.height/2)<1);
          if (layout_preset==='centered_v2') assert.ok(Math.abs((await box('[data-pf-footer-identity]')).x + (await box('[data-pf-footer-identity]')).width/2-inner.x-inner.width/2)<1);
        }
        if (size.name === 'laptop') {
          // With only page links, the last link meets the same inline-end gutter
          // on Home and inside the full brand/navigation layout.
          const aligned = fixture();
          for (const text_direction of ['ltr','rtl']) {
            Object.assign(aligned.footer,{layout_preset:'brand_navigation',text_direction,content_width:'site',
              show_custom_links:false,show_social_links:false,link_layout:'inline'});
            for (const path of ['/about','/']) {
              const {html} = await renderSitePage({...aligned,path});
              await page.setContent(html,{timeout:5000});
              const gutterEdge = await page.locator('[data-pf-footer-inner]').evaluate(el => {
                const rect = el.getBoundingClientRect(), style = getComputedStyle(el);
                return style.direction === 'ltr' ? rect.right - parseFloat(style.paddingRight) : rect.left + parseFloat(style.paddingLeft);
              });
              const last = await page.locator('[data-pf-footer-page-links] a').last().boundingBox();
              const end = text_direction === 'ltr' ? last.x + last.width : last.x;
              assert.ok(Math.abs(end - gutterEdge) < 1, `${path} ${text_direction}: last link ends at ${end}, gutter at ${gutterEdge}`);
            }
          }
        }
      } finally { await bounded(ctx.close()); }
    }
  } finally { await bounded(browser.close()); }
});
