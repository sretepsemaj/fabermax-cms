import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { renderHome } from '../../../../src/designs/picture-first/templates/home/index.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';
import { site, library, content, imageUrl } from './fixture.ts';

test('DES-TPL-1: counts, extra slots and selected metadata', async () => {
  for (const n of [1,2,3,4,5,6]) assert.match(await renderHome(site,library,content(n),imageUrl), /<!doctype html>/);
  for (const ids of [[], Array(7).fill('study-0')]) await assert.rejects(renderHome(site,library,{...content(),featuredPieces:ids},imageUrl), /featuredPieces/);
  await assert.rejects(renderHome(site,library,{...content(),grid:[]} as any,imageUrl), /grid/);
  await assert.rejects(renderHome(site,library,{...content(),homeLinkPath:'/a/../b'},imageUrl), /homeLinkPath/);
});

test('DES-SCR-1 DES-TPL-1: actual documents at ten screen/motion cases and no JavaScript', async () => {
  await forEachScreen('about:blank', async (page,{size,motion}) => {
    const context = page.context();
    const route = async (ctx: typeof context, html: string) => {
      await bounded(ctx.route('**/*', async r => {
        const path = new URL(r.request().url()).pathname;
        if (path === '/') return bounded(r.fulfill({contentType:'text/html',body:html}), 'document delivery');
        const body = await bounded(readFile(new URL('.'+path,import.meta.url)), 'image read').catch(() => null);
        return bounded(r.fulfill(body ? {contentType:'image/svg+xml',body} : {status:404,body:''}), 'image delivery');
      }), 'routing');
    };
    await bounded(page.addInitScript(() => {
      let now = 4000; let callback: FrameRequestCallback;
      Date.now = () => now;
      window.requestAnimationFrame = fn => { callback=fn; return 1; };
      window.cancelAnimationFrame = () => {};
      (window as any).step = (t:number) => {now=t; callback?.(0);};
    }), 'clock harness');
    const check = async (p: typeof page, index:number, count:number) => {
      await bounded(p.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(img=>(img as HTMLImageElement).decode()))), 'image decode', 5000);
      const expected=library.images.find(i=>i.id===content(count).featuredPieces[index])!;
      const state=await bounded(p.evaluate(()=>{
        const visible=(e:Element)=>{for(let n:Element|null=e;n;n=n.parentElement){const s=getComputedStyle(n);if(s.display==='none'||+s.opacity===0)return false;}return true;};
        const img=[...document.querySelectorAll('img')].find(visible)!;
        const rects=[...document.querySelectorAll('.h-head,.h-head a,.h-head p,.h-stage img,.g-words')].filter(visible).map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.right,r.bottom,r.width,r.height];});
        return {width:Number(img.getAttribute('width')),height:Number(img.getAttribute('height')),alt:img.alt,title:document.querySelector('h2')!.textContent,rects,scroll:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],heightPage:document.querySelector('.h-page')!.getBoundingClientRect().height,footer:document.querySelector('footer.s-foot')!.getBoundingClientRect().toJSON()};
      }), 'Home geometry');
      assert.equal(state.width,expected.width);assert.equal(state.height,expected.height);assert.equal(state.alt,expected.alt);assert.equal(state.title,expected.title);
      assert.equal(state.heightPage,size.height);assert.ok(state.scroll[0]<=size.width && state.footer.top===size.height && state.footer.height>0 && state.scroll[1]>=state.footer.bottom-1);
      for(const [x,y,right,bottom,w,h] of state.rects) assert.ok(x>=0&&y>=0&&right<=size.width+1&&bottom<=size.height+1&&w>0&&h>0);
    };
    for(const count of [1,2,3,6]) {
      const html=await renderHome(site,library,content(count),imageUrl);
      await bounded(context.unrouteAll(), 'clear routes');await route(context,html);await page.goto('http://127.0.0.1/', {timeout:5000});
      for(let i=0;i<count;i++){await bounded(page.evaluate(t=>(window as any).step(t),i*8000+4000), 'clock step');await check(page,motion==='reduce'?0:i,count);}
      const disabled=await bounded(context.browser()!.newContext({javaScriptEnabled:false,viewport:size,reducedMotion:motion}), 'disabled context');
      try {await route(disabled,html);const p=await bounded(disabled.newPage(), 'disabled page');await p.goto('http://127.0.0.1/', {timeout:5000});await check(p,0,count);} finally {await bounded(disabled.close(), 'disabled cleanup');}
    }
  });
});
