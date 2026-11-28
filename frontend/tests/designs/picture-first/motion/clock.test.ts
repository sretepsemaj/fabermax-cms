import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFile } from 'node:fs/promises';
import { clockFrame, clockScript } from '../../../../src/designs/picture-first/motion/clock.ts';
import { forEachScreen, bounded } from '../screens/screen-helper.ts';
import { pictureFirst } from '../../../../src/designs/picture-first/skin/index.ts';
import { screensCss } from '../../../../src/designs/picture-first/screens/screens.ts';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';

const times = [12000,0,0,800,20000,8000,8800,-16001,-1,0,800,1600,3200,7999,8000,8320,12000,12000,20000,64000,4000];
test('DES-MOT-1: wall-clock boundaries, repeats, skipped slots and backward jumps', () => {
  const mod=(n:number,d:number)=>((n%d)+d)%d;
  for(const now of times) for(const count of [1,3,6]) {
    const f=clockFrame(now,count),p=mod(now,8000)/8000;
    assert.equal(f.index,mod(Math.floor(now/8000),count));assert.equal(f.progress,p);
    assert.equal(f.pic,count===1?1:Math.min(1,p/.2));assert.equal(f.outgoing,1-f.pic);
    assert.deepEqual(f,clockFrame(now,count));
    const r=clockFrame(now,count,true);assert.equal(r.index,0);assert.equal(r.pic,1);assert.equal(r.words,1);
  }
  for(const now of [NaN,Infinity,-Infinity])assert.throws(()=>clockFrame(now,3),RangeError);
  for(const count of [0,-1,1.1,7,NaN,Infinity])assert.throws(()=>clockFrame(0,count),RangeError);
  assert.ok(Buffer.byteLength(clockScript())<4000);assert.equal(clockScript(),clockScript());
});
const harness=`window.now=12000;window.queue=new Map();let serial=0;
Date.now=()=>now;requestAnimationFrame=cb=>{queue.set(++serial,cb);return serial};cancelAnimationFrame=id=>queue.delete(id);
window.step=t=>{now=t;const jobs=[...queue.values()];queue.clear();jobs.forEach(fn=>fn(t));};`;
const snapshot=`(()=>{const s=document.querySelector('.h-stage');return {title:s?.querySelector('h2')?.textContent,category:s?.querySelector('.g-eyebrow')?.textContent,dots:[...s.querySelectorAll('.h-dots i')].map(i=>i.classList.contains('on')),words:+getComputedStyle(s.querySelector('.g-words')).opacity,images:[...s.querySelectorAll('img')].map(i=>({alt:i.alt,loaded:i.complete&&i.naturalWidth>0,opacity:getComputedStyle(i.parentElement).display==='none'?0:+getComputedStyle(i.parentElement).opacity})),pending:window.queue?.size||0};})()`;

test('DES-MOT-1: delayed incoming image never replaces a loaded visible painting', async()=>{
  const { chromium } = await import('playwright');
  const { renderHome } = await import('../../../../src/designs/picture-first/templates/home/index.ts');
  const { site, library, content } = await import('../templates/fixture.ts');
  const html=await bounded(renderHome(site,library,content(2),i=>'/'+i.id+'.svg'),'render');
  const browser=await chromium.launch({timeout:5000});
  let release=()=>{};
  const delivery=new Promise<void>(r=>release=r);
  try {
    const page=await bounded(browser.newPage(),'loading page');
    await bounded(page.addInitScript({content:harness}),'controlled clock');
    await bounded(page.route('**/*',async r=>{
      const path=new URL(r.request().url()).pathname;
      if(path==='/')return r.fulfill({contentType:'text/html',body:html});
      if(path==='/study-0.svg')await bounded(delivery,'held image',10000);
      return r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><rect width="120" height="80" fill="red"/></svg>'});
    }),'loading routes');
    await page.goto('http://127.0.0.1/',{waitUntil:'domcontentloaded',timeout:5000});
    await page.waitForFunction(()=>document.querySelector('img')!.complete,null,{timeout:5000,polling:20});
    for(const t of [12000,8000,8800,9600,16000,24000]) {
      await bounded(page.evaluate(`step(${t})`),'held frame');
      const s:any=await bounded(page.evaluate(snapshot),'held state');
      assert.ok(s.images.some((i:any)=>i.loaded&&i.opacity>=.5));
    }
    release();
    await page.waitForFunction(()=>{(window as any).step(12000);return [...document.querySelectorAll('img')].some(i=>i.alt==='Fabricated study 0'&&+getComputedStyle(i.parentElement!).opacity===1);},null,{timeout:5000,polling:20});
  } finally {release();await bounded(browser.close(),'loading cleanup');}
});

test('DES-MOT-1 DES-SCR-1: overlapping Home layers, preferences, malformed data and fail-open', async () => {
  const original=await bounded(readFile(new URL('./clock-fixture.html',import.meta.url),'utf8'),'fixture');
  const fixture=original.replace(/<figure class="g-photo">([\s\S]*?)<\/figure>/,(_,image)=>`<div class="h-pictures"><figure class="g-photo h-picture">${image}</figure><figure class="g-photo h-picture h-second">${image}</figure></div>`);
  const css=resolveScreenMedia(screensCss()+pictureFirst.styles.base+pictureFirst.styles.Home);
  const html=(script='')=>`<style>${css}</style>${fixture}<script>${script}</script>`;
  const url=(s:string)=>'data:text/html;charset=utf-8,'+encodeURIComponent(s);
  await forEachScreen(url(html()),async(page,{size,motion})=>{
    const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
    await bounded(page.context().route('**/*',r=>{errors.push('External request');return r.abort();}),'routing');
    const rest=(s:any)=>{assert.equal(s.title,'First title');assert.equal(s.words,1);assert.equal(s.images[0].opacity,1);assert.equal(s.images[1].opacity,0);};
    rest(await bounded(page.evaluate(snapshot),'fallback'));
    const install=async()=>{await bounded(page.addScriptTag({content:harness}),'harness');await bounded(page.addScriptTag({content:clockScript()}),'driver');await bounded(page.evaluate(()=>new Promise(r=>setTimeout(r,20))),'data image delivery');};
    const check=async(now:number,reduced:boolean)=>{
      await bounded(page.evaluate(`step(${now})`),'clock step');
      const s:any=await bounded(page.evaluate(snapshot),'clock state'),f=clockFrame(now,3,reduced);
      assert.equal(s.title,['First','Second','Third'][f.index]+' title');
      assert.equal(s.category,['First','Second','Third'][f.index]+' category');assert.deepEqual(s.dots,[0,1,2].map(i=>i===f.index));
      assert.ok(s.images.some((i:any)=>i.loaded&&i.opacity>=.5));assert.ok(Math.abs(s.words-f.words)<.0002);assert.equal(s.pending,reduced?0:1);
      if(reduced)rest(s);else {for(const [index,opacity]of [[f.index,f.pic],[f.previous,f.outgoing]])if(opacity>0)assert.ok(s.images.some((i:any)=>i.alt===['First','Second','Third'][index]&&Math.abs(i.opacity-opacity)<.0002),`first update at ${now}: ${JSON.stringify(s.images)}`);}
      await bounded(page.evaluate(`step(${now})`),'repeated clock step');
      assert.deepEqual(await bounded(page.evaluate(snapshot),'repeated clock state'),s,`identical sample at ${now}`);
    };
    await install();for(const now of times)await check(now,motion==='reduce');
    for(const reduce of [true,false,true,false]){await bounded(page.emulateMedia({reducedMotion:reduce?'reduce':'no-preference'}),'preference');await page.waitForFunction(`queue.size===${reduce?0:1}`,null,{polling:20,timeout:5000});await check(12000,reduce);}
    for(const bad of ['{','[]','null','[{"src":" "}]','[{"src":"x","alt":"x","title":"x","category":"x","width":0,"height":2}]']) {
      await page.goto(url(html()),{timeout:5000});await bounded(page.locator('.h-stage').evaluate((s,b)=>s.setAttribute('data-slides',b),bad),'bad payload');
      const before=await bounded(page.locator('.h-stage').innerHTML(),'before');await install();rest(await bounded(page.evaluate(snapshot),'bad data state'));assert.equal(await bounded(page.evaluate('queue.size'),'queue'),0);assert.equal(await bounded(page.locator('.h-stage').innerHTML(),'after'),before);
    }
    for(const selector of ['.h-stage','img','.g-eyebrow','h2']){await page.goto(url(html()),{timeout:5000});await bounded(page.locator(selector).first().evaluate(e=>e.remove()),'remove');await install();assert.equal(await bounded(page.evaluate('queue.size'),'empty queue'),0);}
    await page.goto(url(html('Date.now=()=>12000;requestAnimationFrame=()=>1;'+clockScript())),{timeout:5000});assert.equal(await bounded(page.locator('h2').textContent(),'startup'),'Second title');
    const context=await bounded(page.context().browser()!.newContext({javaScriptEnabled:false,viewport:size,reducedMotion:motion}),'disabled context');
    try{const p=await bounded(context.newPage(),'disabled page');await p.goto(url(html(clockScript())),{timeout:5000});rest(await bounded(p.evaluate(snapshot),'disabled state'));}finally{await bounded(context.close(),'disabled cleanup');}
    assert.deepEqual(errors,[]);
  });
});
