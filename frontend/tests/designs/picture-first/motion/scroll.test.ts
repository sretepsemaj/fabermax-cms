import assert from 'node:assert/strict';
import type { Page } from 'playwright';
declare const rafCalls: number;
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { galleryFrame } from '../../../../src/designs/picture-first/motion/handover.ts';
import galleryCss from '../../../../src/designs/picture-first/skin/Gallery.css.ts';
import { scrollScript, galleryScrollScript } from '../../../../src/designs/picture-first/motion/scroll.ts';
import { sampleCurve, PICTURE_FIRST_CURVE } from '../../../../src/designs/picture-first/motion/curve.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';
import { screensCss, screenFor } from '../../../../src/designs/picture-first/screens/screens.ts';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';
import { pictureFirst } from '../../../../src/designs/picture-first/skin/index.ts';
const instrumentation=`window.rafCalls=0;const nativeRAF=requestAnimationFrame;window.requestAnimationFrame=cb=>{window.rafCalls++;return nativeRAF(cb);};`;
test('DES-MOT-1: gallery driver is bounded, event-driven, coalesced and resamples on resize', async()=>{
  assert.ok(Buffer.byteLength(galleryScrollScript())<2000);
  const style=resolveScreenMedia(screensCss()+pictureFirst.styles.base+galleryCss);
  const layers=Array.from({length:3},(_,i)=>`<section data-gallery-layer class="g-stage"><figure class="g-photo"><img width="10" height="10" alt="${i}" src="data:image/gif;base64,R0lGODlhAQABAIAAAAD/AP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"></figure><div class="g-words">${i}</div></section>`).join('');
  await forEachScreen('data:text/html,'+encodeURIComponent(`<style>${style}</style><main data-gallery-track><div data-gallery-stage>${layers}</div></main><script>${instrumentation+galleryScrollScript()}</script>`),async(page,{size,motion})=>{
    const check=async()=>{
      const state=await bounded(page.evaluate(()=>{const t=document.querySelector('[data-gallery-track]')!;return {p:-t.getBoundingClientRect().top/innerHeight,values:[...t.querySelectorAll('[data-gallery-layer]')].map(e=>['--pic','--words'].map(k=>Number((e as HTMLElement).style.getPropertyValue(k))))};}),'gallery state');
      state.values.forEach((v,i)=>{const f=galleryFrame(state.p,i,3,motion==='reduce');assert.ok(Math.abs(v[0]-f.pic)<.0002);assert.ok(Math.abs(v[1]-f.words)<.0002);});
    };
    await bounded(page.evaluate(()=>scrollTo(0,innerHeight*.875)),'scroll');await settle(page);await check();
    await bounded(page.setViewportSize({width:size.width,height:size.height+31}),'resize');await settle(page);await check();
    const burst=await bounded(page.evaluate(()=>{const n=rafCalls;for(let i=0;i<30;i++)dispatchEvent(new Event('scroll'));return rafCalls-n;}),'burst');assert.equal(burst,1);
    await settle(page);const before=await bounded(page.evaluate(()=>rafCalls),'count');await settle(page);assert.equal(await bounded(page.evaluate(()=>rafCalls),'idle count'),before+2);
  });
});
const css=resolveScreenMedia(screensCss()+pictureFirst.styles.base+pictureFirst.styles.Media+pictureFirst.styles.Content);
const body=await bounded(readFile(new URL('./scroll-fixture.html',import.meta.url),'utf8'),'fixture');
const html=(script='',content=body)=>`<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>${css}</style>${script?'<script>'+script+'</script>':''}</head><body class="g-body">${content}</body></html>`;
const url=(s: string)=>'data:text/html;charset=utf-8,'+encodeURIComponent(s);
const settle=(page: Page)=>bounded(page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))), 'animation frames', 5000);
async function still(page: Page,vars=false){
  const state=await bounded(page.locator('.g-track').evaluateAll(es=>es.map(e=>({vars:['--pic','--words'].map(k=>getComputedStyle(e).getPropertyValue(k)),parts:[...e.querySelectorAll('.g-photo,.g-words')].map(x=>({opacity:+getComputedStyle(x).opacity,transform:getComputedStyle(x).transform}))}))),'still state');
  assert.ok(state.length);
  for(const e of state){if(vars)for(const v of e.vars)assert.equal(Number(v),1);for(const p of e.parts){assert.equal(p.opacity,1);assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(p.transform),p.transform);}}
}
async function sample(page: Page,id: string,reduced: boolean){
  const s=await bounded(page.locator('#'+id).evaluate(e=>{const b=e.getBoundingClientRect(),style=getComputedStyle(e);return {content:e.classList.contains('c-track'),p:Math.max(0,Math.min(1,-b.top/(b.height-innerHeight))),values:['--pic','--words'].map(k=>parseFloat(style.getPropertyValue(k))),opacity:[...e.querySelectorAll('.g-photo,.g-words')].map(x=>+getComputedStyle(x).opacity)};}),'sample');
  const expected=reduced?{pic:1,words:1}:sampleCurve(PICTURE_FIRST_CURVE,s.p);
  for(const [i,v] of [expected.pic,expected.words].entries()){assert.ok(Math.abs(s.values[i]-v)<.002,JSON.stringify(s));assert.ok(Math.abs(s.opacity[i]-(s.content ? (i===0 ? 1 : Math.max(.5,v)) : v))<.002,JSON.stringify(s));}
}
async function progress(page: Page,id: string,p: number){await bounded(page.locator('#'+id).evaluate((e,p)=>{const b=e.getBoundingClientRect();scrollTo(0,scrollY+b.top+(b.height-innerHeight)*p);},p),'scroll');await settle(page);}
test('DES-SCR-1 DES-SCR-1 DES-SCR-1: scroll fixtures at every screen and preference', async()=>{
let cases=0;
await forEachScreen(url(html()),async(page,{size,motion})=>{
  cases++;page.setDefaultTimeout(4000);const errors: string[]=[];page.on('pageerror',e=>errors.push(e.message));
  await bounded(page.context().route(/^https?:\/\//,route=>{errors.push('Unexpected network request');return bounded(route.abort(),'abort');}),'routing');
  await still(page); // Script omitted, actual skin defaults.
  const unchanged=await bounded(page.locator('body').innerHTML(),'markup');
  await bounded(page.addScriptTag({content:instrumentation}),'instrumentation');await bounded(page.addScriptTag({content:scrollScript()}),'driver');await settle(page);
  const reduced=motion==='reduce';
  if(reduced)await still(page,true);
  for(const id of ['one','two']){
    for(const p of [0,.14,.24,.32,.5,.72,.9,1]){await progress(page,id,p);await sample(page,id,reduced);}
  }
  await progress(page,'one',.5);
  const geometry=await bounded(page.locator('#one').evaluate(e=>{const img=e.querySelector('img')!.getBoundingClientRect(),words=e.querySelector('.g-words')!.getBoundingClientRect();return {img:{right:img.right,bottom:img.bottom},words:{x:words.x,y:words.y},overflow:document.documentElement.scrollWidth,position:getComputedStyle(e.querySelector('.g-stage')!).position};}),'geometry');
  assert.ok(geometry.overflow<=size.width+1);assert.equal(geometry.position,'sticky');
  if(['phone','tablet'].includes(screenFor(size.width,size.height)))assert.ok(geometry.img.bottom<=geometry.words.y+2);else assert.ok(geometry.img.right<=geometry.words.x+2);
  // Track content is untouched; only track-level style variables may change.
  const content=await bounded(page.locator('.g-track').evaluateAll(es=>es.map(e=>e.innerHTML)),'track content');
  assert.ok(unchanged.includes(content[0]));
  // Resize must resample actual geometry without requiring another scroll.
  await bounded(page.setViewportSize({width:size.width,height:size.height+37}),'resize');await settle(page);await sample(page,'one',reduced);
  await bounded(page.setViewportSize({width:size.width,height:size.height}),'restore size');await settle(page);
  // Observe all tracks, including distant offscreen ones, on live preference changes.
  await bounded(page.emulateMedia({reducedMotion:'no-preference'}),'motion');await progress(page,'one',.14);await sample(page,'one',false);
  await bounded(page.evaluate(()=>{for(let i=0;i<20;i++)dispatchEvent(new Event('scroll'));}),'burst');
  await bounded(page.emulateMedia({reducedMotion:'reduce'}),'reduce');
  await page.waitForFunction(()=>[...document.querySelectorAll('.g-track')].every(e=>['--pic','--words'].every(k=>Number((e as HTMLElement).style.getPropertyValue(k))===1)),undefined,{polling:20});await still(page,true);
  await progress(page,'two',.9);await still(page,true);
  await bounded(page.emulateMedia({reducedMotion:'no-preference'}),'motion');await progress(page,'two',.32);await sample(page,'two',false);
  assert.deepEqual(await bounded(page.locator('.g-track').evaluateAll(es=>es.map(e=>e.innerHTML)),'unchanged content'),content);
  // Passive/event-driven work: a synchronous scroll burst queues at most one frame.
  await settle(page);const burst=await bounded(page.evaluate(()=>{const before=rafCalls;for(let i=0;i<30;i++)dispatchEvent(new Event('scroll'));return rafCalls-before;}),'coalescing');assert.ok(burst<=1,`Uncoalesced scroll work: ${burst}`);
  await settle(page);const count=await bounded(page.evaluate(()=>rafCalls),'count');await settle(page);await settle(page);assert.equal(await bounded(page.evaluate(()=>rafCalls),'idle count'),count+4,'idle rAF loop');
  // Degenerate geometry fails open rather than producing NaN/Infinity or invisibility.
  for(const height of ['100svh','50svh']){await bounded(page.locator('#two').evaluate((e,h)=>{e.style.minHeight='0';e.style.height=h;},height),'short track');await bounded(page.evaluate(()=>dispatchEvent(new Event('resize'))),'resize event');await settle(page);const v=await bounded(page.locator('#two').evaluate(e=>['--pic','--words'].map(k=>Number(e.style.getPropertyValue(k)))),'short state');assert.deepEqual(v,[1,1]);}
  // Loading-document startup path; script in head precedes markup.
  await bounded(page.emulateMedia({reducedMotion:motion}),'preference');await page.goto(url(html(scrollScript())),{timeout:5000});await settle(page);await progress(page,'two',.32);await sample(page,'two',reduced);
  // Source present but JS genuinely disabled: not merely a script-free document.
  const disabled=await bounded(page.context().browser()!.newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:motion}), 'disabled scroll context');
  try{const p=await bounded(disabled.newPage(), 'disabled scroll page');await p.goto(url(html(scrollScript())),{timeout:5000});await still(p);assert.equal(await bounded(p.locator('.g-track').count(),'track count'),2);}finally{await bounded(disabled.close(), 'disabled cleanup');}
  // Empty document has no errors and no self-sustaining work.
  await page.goto(url(html(instrumentation+scrollScript(),'<p>No tracks</p>')),{timeout:5000});const emptyCount=await bounded(page.evaluate(()=>rafCalls),'empty count');await settle(page);assert.equal(await bounded(page.evaluate(()=>rafCalls),'empty idle count'),emptyCount+2);
  assert.deepEqual(errors,[]);
});
assert.equal(cases,10);console.log('Scroll fixture passed all five sizes and both preferences, resize, live safety and no-script checks.');

});
