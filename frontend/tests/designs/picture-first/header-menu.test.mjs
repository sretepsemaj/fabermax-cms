import test from 'node:test';
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { readingFixture } from './content-reading-fixture.ts';
import { lookFixture } from './look-fixture.mjs';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { HEADER_NAV_LAYOUT_PRESETS } from '../../../src/features/headerNav/core/layoutPresets.ts';
import { headerMenu } from '../../../src/designs/picture-first/parts/menu/header-menu.ts';

const layouts = HEADER_NAV_LAYOUT_PRESETS.map(p=>p.value).filter(v=>v!=='picture-first');
const entry = (p,id,label,order) => ({...p,id,nav_parent_id:p.id,title:'Child',nav_label:label,nav_order:order,path:p.path+'/'+id});

test('DES-MNU-1 DES-MNU-2: enabled public groups, promoted orphans, label and stable ordering',()=>{
  const {pages}=lookFixture();const parent=pages[3];
  pages.push(entry(parent,8,'Second',1),entry(parent,7,'First',1),{...entry(parent,9,'Draft',0),published:false},{...entry(parent,10,'Hidden',0),show_in_nav:false});
  assert.deepEqual(headerMenu(pages).find(g=>g.path===parent.path).children.map(c=>c.label),['First','Second']);
  assert.ok(!headerMenu(pages).some(g=>g.path==='/'));
  pages[0].show_in_nav=true;parent.show_in_nav=false;
  assert.deepEqual(headerMenu(pages).map(g=>g.label),['Home','First','Second','Work','Contact']);
});

test('DES-MNU-2 DES-SUB-1: only the header honours the parent switch', async()=>{
  const data=lookFixture();
  const parent=data.pages.find(p=>p.path==='/about');
  data.pages.push({...entry(parent,8,'<Press & notes>',1),path:'/press'});
  data.pages[2].show_in_nav=true;
  let related;
  for(const enabled of [false,true]){
    for(const p of [parent,data.pages[1]])p.show_children_as_dropdown=enabled;
    for(const path of ['/','/about','/press','/contact','/work','/work/studies','/work/studies/all','/work/studies/study-1']){
      const doc=await renderSitePage({...data,path});assert.equal(doc.kind,'page');
      const head=doc.html.match(/<header\b[^]*?<\/header>/)[0];
      assert.equal(head.includes('href="/press"'),enabled,path);
      assert.equal(head.includes('&lt;Press &amp; notes&gt;'),enabled,path);
      if(path==='/press'){
        assert.equal((head.match(/aria-current="location" href="\/about"/g)??[]).length,2);
        const row=doc.html.match(/<nav class="c-navigation"[^]*?<\/nav>/)[0];
        assert.ok(row.includes('href="/press" aria-current="page"'));
        if(enabled)assert.equal(row,related);else related=row;
      }
      if(path==='/work')assert.ok(doc.html.slice(doc.html.indexOf('</header>')).includes('href="/work/studies"'));
    }
  }
});

test('DES-HDR-1 DES-SUB-1 DES-PCE-3: measured Mary headers leave the whole picture and readable story, switches on or off', {timeout:120000}, async()=>{
  const {data,about}=readingFixture();
  const picture=data.media.find(m=>m.title==='Chaco Series no. 74');
  const path=`/${picture.collection}/${picture.category}/${picture.slug}`;
  const docs=[];
  for(const on of [true,false]) for(const logo of [true,false]) {
    for(const p of [about,data.pages.find(p=>p.path==='/pastels')])p.show_children_as_dropdown=on;
    data.site.identity.logo_path=logo?'/media/logo.svg':null;
    for(const page of [path,'/about/selected-press']){
      const result=await renderSitePage({...data,path:page,header:{layout_preset:'logo-site-inline-split',header_height:'xtall',brand_max_logo_height:'lg'}});
      assert.equal(result.kind,'page');docs.push({page,html:result.html,on,logo});
    }
  }
  const browser=await chromium.launch({timeout:15000,args:['--no-sandbox']});
  try {for(const javaScriptEnabled of [true,false])for(const reducedMotion of ['reduce','no-preference']){
    const ctx=await browser.newContext({javaScriptEnabled,reducedMotion});ctx.setDefaultTimeout(5000);
    try {
      await ctx.route('**/*',route=>route.fulfill(route.request().url().includes('/media/')?{contentType:'image/svg+xml',body:`<svg xmlns="http://www.w3.org/2000/svg" width="${picture.width}" height="${picture.height}"/>`}:{contentType:'text/html',body:'<!doctype html>'}));
      const tab=await ctx.newPage();await tab.goto('https://fixture.test/',{timeout:8000});
      for(const {width,height} of TESTED_SIZES){
        await tab.setViewportSize({width,height});
        for(const d of docs){
          await tab.setContent(d.html,{waitUntil:'load',timeout:8000});
          assert.equal(await tab.locator('header a[href="/about/selected-press"]').count(),d.on?2:0);
          assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
          if(height===390)assert.ok((await tab.locator('header').boundingBox()).height<=height*.18);
          if(d.logo){const box=await tab.locator('header img').boundingBox();assert.ok(await tab.locator('h1').evaluate(e=>parseFloat(getComputedStyle(e).fontSize))<=box.height);}
          if(d.page===path){
            const image=tab.locator('.p-photo img'),box=await image.boundingBox();
            assert.ok(await image.evaluate(e=>e.complete&&e.naturalWidth>0&&getComputedStyle(e).objectFit==='contain'));
            assert.ok(box.height>0&&box.width>0&&box.y>=0&&box.x>=0&&box.y+box.height<=height+1&&box.x+box.width<=width+1);
          }else{
            assert.equal(await tab.locator('.c-navigation [aria-current]').getAttribute('href'),d.page);
            assert.ok(await tab.locator('body').evaluate(e=>parseFloat(getComputedStyle(e).fontSize)>=15));
          }
        }
      }
    }finally{await ctx.close();}
  }}finally{await browser.close();}
});

test('DES-HDR-2 DES-MNU-2: settings, sticky position, native menus and grid on five screens', {timeout:240000},async()=>{
  const browser=await chromium.launch({timeout:15000,args:['--no-sandbox']});
  try {for(const javaScriptEnabled of [true,false]) for(const reducedMotion of ['no-preference','reduce']) {
    const ctx=await browser.newContext({javaScriptEnabled,reducedMotion,hasTouch:true});ctx.setDefaultTimeout(4000);
    try {
      await ctx.route('**/*',r=>r.fulfill(new URL(r.request().url()).pathname.startsWith('/media/') ? {contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"/>'} : {contentType:'text/html',body:'<!doctype html>'}));
      const tab=await ctx.newPage();await tab.goto('https://fixture.test/',{timeout:8000});
      for(const {width,height} of TESTED_SIZES) for(const [i,layout] of layouts.entries()) {
        const data=lookFixture(layout);data.site.theme.fonts={};if(i%2===1)delete data.site.identity.look;
        const hasLogo=i!==0, hasName=i!==1;
        if(hasLogo)data.site.identity.logo_path='/media/logo.svg';
        if(i===5&&width!==1440)data.site.identity.site_name='Long unbroken studio name '.repeat(6);
        Object.assign(data.header,{sticky:i%2===0,header_height:'xtall',brand_max_logo_height:'lg',brand_gap:'wide',show_site_name_with_logo:hasName,content_width:i%2?'wide':'site',text_direction:i%2?'ltr':'rtl',brand_font_size:'xl',brand_font_weight:'bold',brand_letter_spacing:'wide',nav_font_size:'lg',nav_font_weight:'medium',nav_letter_spacing:'narrow',nav_text_transform:'uppercase',link_spacing:'wide',show_bottom_border:true,border_thickness:'thick'});
        data.pages.push(entry(data.pages[1],6,'Subpage',1));
        await tab.setViewportSize({width,height});
        const doc=await renderSitePage({...data,path:'/work/studies'});assert.equal(doc.kind,'page');await tab.setContent(doc.html,{waitUntil:'load',timeout:8000});await tab.evaluate(()=>scrollTo(0,0));
        const head=tab.locator('header'),nav=head.locator('.s-nav'),toggle=head.locator('.menu > summary');
        const h=await head.evaluate(e=>{const s=getComputedStyle(e);return [s.position,s.minHeight,s.direction,s.borderBottomWidth]});
        const short=height===390;
        assert.deepEqual(h,[data.header.sticky?'sticky':'relative',short?'44px':'104px',data.header.text_direction,'3px']);
        if(short)assert.ok((await head.boundingBox()).height<=height*.18);
        assert.equal(await head.locator('[data-site-brand-name]').count(),Number(hasName));
        if(hasName)assert.deepEqual(await head.locator('[data-site-brand-name]').evaluate(e=>{const s=getComputedStyle(e);return [s.fontSize,s.fontWeight,s.letterSpacing,s.textTransform,e.getAttribute('href')]}),[short?'24px':'28px','700',short?'1.92px':'2.24px','none','/']);
        if(hasLogo)assert.equal((await head.locator('img').boundingBox()).height,short?40:layout==='brand_action'?72:48);
        assert.equal(await head.locator('[data-pf-brand]').evaluate(e=>getComputedStyle(e).gap),'16px');
        const symbol=nav.getByRole('link',{name:'View all pictures'});assert.ok((await symbol.boundingBox()).height>=44);assert.equal(await symbol.evaluate(e=>!!e.closest('details')),false);
        const child=nav.locator('a[href="/work/6"]:visible');
        if(await toggle.isVisible()) {await toggle.tap();assert.ok(await child.isVisible());assert.ok(await child.evaluate(e=>!!e.closest('.pf-children')));}
        else {const g=nav.locator('[data-pf-menu-group]'),parent=g.locator('a').first();await parent.hover();await child.waitFor({state:'visible'}).catch(e=>{throw Error(`Hover ${width} ${layout}: ${e}`)});await tab.mouse.move(0,0);await parent.focus();assert.ok(await child.isVisible());await g.locator('summary').tap();assert.ok(await g.locator('details').evaluate(e=>e.open));}
        assert.ok((await child.boundingBox()).height>=44);assert.equal(await nav.locator('[data-pf-nav-links]:visible').first().evaluate(e=>getComputedStyle(e).gap),'32px');
        assert.deepEqual(await child.evaluate(e=>{const s=getComputedStyle(e);return [s.fontSize,s.fontWeight,s.letterSpacing,s.textTransform]}),['18px','500','-0.18px','uppercase']);
        if(width===1440&&hasLogo&&hasName){const name=await head.locator('[data-site-brand-name]').boundingBox(),logo=await head.locator('[data-site-brand-logo]').boundingBox(),link=await nav.locator('.pf-desktop a').first().boundingBox();
          if(layout==='stacked-centered')assert.ok(name.y>=logo.y+logo.height-1 && link.y>=name.y+name.height-1);
          if(layout==='logo-site-center-links-below-center')assert.ok(link.y>=name.y+name.height-1 && Math.abs((Math.max(logo.x+logo.width,name.x+name.width)+Math.min(logo.x,name.x))/2-width/2)<3);
          if(layout==='logo-left-links-below-site-left')assert.ok(link.y>=name.y+name.height-1 && Math.abs(name.x-link.x)<1);
        }
        if(await toggle.isVisible())await toggle.tap();assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
        await tab.evaluate(()=>scrollTo(0,240));const top=await head.evaluate(e=>e.getBoundingClientRect().top);assert.ok(data.header.sticky?Math.abs(top)<1:top<0);
      }
    } finally {await ctx.close();}
  }} finally {await browser.close();}
});
