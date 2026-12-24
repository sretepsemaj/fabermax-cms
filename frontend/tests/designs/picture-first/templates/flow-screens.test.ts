import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { basename } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import type { Page } from 'playwright';
import { renderSitePage } from '../../../../src/designs/picture-first/site.ts';
import { forEachScreen, bounded, type ScreenCase } from '../screens/screen-helper.ts';

declare global { interface Window { __flowStep: (time: number) => void } }

// These functions run in Chromium; opacity includes every ancestor.
function galleryState() {
  const alpha=(e:Element)=>{let v=1;for(let n:Element|null=e;n;n=n.parentElement){const s=getComputedStyle(n);if(s.display==='none'||s.visibility==='hidden')return 0;v*=Number(s.opacity);}return v;};
  const box=(e:Element)=>{const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,width:r.width,height:r.height};};
  const inside=(r:ReturnType<typeof box>)=>r.width>0&&r.height>0&&r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1;
  const layers=[...document.querySelectorAll('[data-gallery-layer]')];
  const stage=document.querySelector('[data-gallery-stage]');if(!stage)throw Error('Missing gallery stage');
  return {y:scrollY,width:document.documentElement.scrollWidth,tracks:document.querySelectorAll('[data-gallery-track]').length,stages:document.querySelectorAll('[data-gallery-stage]').length,layers:layers.length,stage:{position:getComputedStyle(stage).position,height:stage.getBoundingClientRect().height,top:stage.getBoundingClientRect().top},items:layers.map(layer=>{
    const image=layer.querySelector<HTMLImageElement>('.g-photo img'),words=layer.querySelector('.g-words');if(!image||!words)throw Error('Missing painting or words');
    const r=box(image),w=box(words),b=box(layer);
    return {src:image.getAttribute('src')!,alt:image.alt,loaded:image.complete&&image.naturalWidth>0,pic:alpha(image),words:alpha(words),inside:inside(r),imageBox:r,wordsBox:w,fit:getComputedStyle(image).objectFit,wordInView:w.bottom>0&&w.top<innerHeight,top:b.top,bottom:b.bottom,position:getComputedStyle(layer).position,text:words.textContent!,links:[...words.querySelectorAll('a')].map(a=>[a.textContent!,a.getAttribute('href')!])};
  })};
}
function homeState() {
  const alpha=(e:Element)=>{let v=1;for(let n:Element|null=e;n;n=n.parentElement){const s=getComputedStyle(n);if(s.display==='none'||s.visibility==='hidden')return 0;v*=Number(s.opacity);}return v;};
  const stage=document.querySelector('.h-stage');if(!stage)throw Error('Missing Home stage');
  return {width:document.documentElement.scrollWidth,height:document.querySelector('.h-page')!.getBoundingClientRect().height,title:stage.querySelector('h2')?.textContent,category:stage.querySelector('.g-eyebrow')?.textContent,dots:[...stage.querySelectorAll('.h-dots i')].map(i=>i.classList.contains('on')),link:stage.querySelector('.g-ask a')?.getAttribute('href'),words:[...stage.querySelectorAll('.g-words')].filter(e=>alpha(e)>.001).length,images:[...stage.querySelectorAll('img')].map(i=>{const r=i.getBoundingClientRect();return {src:i.getAttribute('src')!,alt:i.alt,loaded:i.complete&&i.naturalWidth>0,opacity:alpha(i),inside:r.width>0&&r.height>0&&r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1};})};
}
async function step(page:Page,y:number) {
  await bounded(page.evaluate(y=>{scrollTo(0,y);return new Promise<number>(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));},y),'scroll driver frame',5000);
}

test('DES-MOT-1 DES-SCR-1: fine-step gallery and complete Home cycle on five screens, reduced and no JavaScript', {timeout:180000}, async () => {
  const folder=fileURLToPath(new URL('../../fixtures/mary/',import.meta.url));
  const fixture=JSON.parse(readFileSync(folder+'cms-live.json','utf8'));
  const paintings: any[]=fixture.media.filter((i:any)=>i.media_type==='image'&&i.media_role==='media_image'&&i.collection==='pastels'&&i.category==='landscapes');
  assert.equal(paintings.length,4);
  const galleryPath='/pastels/landscapes',documents=new Map<string,string>();
  for(const path of [galleryPath,'/']) {
    const r=await bounded(renderSitePage({...fixture,path,imageUrl:(p:string)=>'/images/'+basename(p)}),'render '+path);
    assert.equal(r.kind,'page');if(r.kind!=='page')throw Error('Not a page');documents.set(path,r.html);
  }
  const assets=new Map<string,Buffer>(fixture.media.filter((i:any)=>i.media_type==='image').map((i:any)=>['/images/'+basename(i.file_path),readFileSync(folder+basename(i.file_path))]));
  const server=createServer((req,res)=>{const path=new URL(req.url!,'http://127.0.0.1').pathname;if(documents.has(path)){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(documents.get(path));}else if(assets.has(path)){res.writeHead(200,{'Content-Type':'image/webp'});res.end(assets.get(path));}else{res.writeHead(404);res.end();}});
  server.requestTimeout=5000;server.headersTimeout=5000;
  const content=(state:ReturnType<typeof galleryState>)=>{
    assert.equal(state.items.length,4);assert.deepEqual(state.items.map(i=>basename(i.src)),paintings.map(i=>basename(i.file_path)));
    for(const [n,item]of state.items.entries()) {
      const expected=paintings[n];assert.ok(item.loaded);assert.equal(item.alt,expected.alt_text||expected.title);assert.equal(item.fit,'contain');
      for(const text of [expected.title,expected.materials.join(', '),expected.size,expected.price].filter(Boolean))assert.ok(item.text.includes(text),'Lost detail '+text);
      assert.ok(!item.links.some(([label])=>label.includes('Ask about this piece')));
    }
  };
  const compact=async(page:Page,size:ScreenCase['size'])=>{
    const s=await bounded(page.evaluate(galleryState),'compact gallery state');content(s);assert.ok(s.width<=size.width+1);assert.equal(s.tracks,1);assert.equal(s.stages,1);assert.equal(s.layers,4);assert.ok(['static','relative'].includes(s.stage.position));
    for(const item of s.items){assert.equal(item.pic,1);assert.equal(item.words,1);assert.ok(['static','relative'].includes(item.position));}
    for(let n=1;n<s.items.length;n++){const gap=s.items[n].top-s.items[n-1].bottom;assert.ok(gap>=-1&&gap<size.height*.25,`DES-MOT-1 compact gap ${gap}`);}
  };
  try {
    await bounded(new Promise<void>((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);}),'HTTP startup');
    const origin=`http://127.0.0.1:${(server.address() as {port:number}).port}`,cases=new Set<string>();
    const ready=async(page:Page)=>{await page.goto(origin+galleryPath,{waitUntil:'load',timeout:5000});await page.waitForFunction(()=>{const imgs=[...document.querySelectorAll<HTMLImageElement>('[data-gallery-layer] img')];return imgs.length===4&&imgs.every(i=>i.complete&&i.naturalWidth>0);},null,{timeout:5000});};
    await forEachScreen('about:blank',async(page,{size,motion})=>{
      cases.add(`${size.width}x${size.height}:${motion}`);const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
      await bounded(page.route('**/*',r=>{if(new URL(r.request().url()).origin===origin)return r.continue();errors.push('Nonlocal request');return r.abort();}),'local-only routing');
      await ready(page);content(await bounded(page.evaluate(galleryState),'initial gallery'));
      if(motion==='no-preference') {
        const samples:ReturnType<typeof galleryState>[]=[],increment=Math.max(1,Math.floor(size.height*.05));
        const max=await bounded(page.evaluate(()=>document.documentElement.scrollHeight-innerHeight),'scroll extent');assert.ok(max>size.height);assert.ok(max/increment<2000);
        for(let y=0;y<max+increment;y+=increment){await step(page,Math.min(y,max));const s=await bounded(page.evaluate(galleryState),'gallery frame');assert.ok(s.width<=size.width+1);assert.ok(s.items.every(i=>i.loaded));samples.push(s);}
        const full=paintings.map((_,n)=>samples.findIndex(s=>s.items[n].inside&&s.items[n].pic>=.999));
        for(let n=0;n<4;n++){assert.ok(full[n]>=0,'Each painting reaches full visibility');if(n)assert.ok(full[n]>full[n-1],'Paintings progress in order');}
        const middle=samples.slice(full[0],full[3]+1);
        for(const s of middle) {
          assert.ok(s.items.some(i=>i.inside&&i.pic>=.5),`DES-MOT-1 empty picture area ${size.name} y=${s.y}`);
          assert.ok(s.items.filter(i=>i.words>.001).length<=1,'Overlapping painting words');
          for(const i of s.items)if(i.words>.001){assert.ok(i.pic>=.999);if(size.width<size.height)assert.ok(i.imageBox.bottom<=i.wordsBox.top+2);else assert.ok(i.imageBox.right<=i.wordsBox.left+2);}
          const active=s.items.filter(i=>i.pic>0);if(active.length===2)assert.ok(Math.abs(active[0].pic+active[1].pic-1)<.001);
          assert.equal(s.tracks,1);assert.equal(s.stages,1);assert.equal(s.layers,4);assert.equal(s.stage.position,'sticky');assert.ok(Math.abs(s.stage.height-size.height)<=2);assert.ok(Math.abs(s.stage.top)<=2);for(const item of s.items)assert.equal(item.position,'absolute');
        }
        for(let n=0;n<3;n++)assert.ok(middle.some(s=>s.items[n].inside&&s.items[n+1].inside&&s.items[n].pic>.02&&s.items[n+1].pic>.02),`No cross-fade for pair ${n}`);
        await bounded(page.emulateMedia({reducedMotion:'reduce'}),'live reduce');await step(page,0);await compact(page,size);await bounded(page.emulateMedia({reducedMotion:'no-preference'}),'live motion');
      }else await compact(page,size);

      await bounded(page.addInitScript(()=>{let now=0,serial=0;const jobs=new Map<number,FrameRequestCallback>();Date.now=()=>now;window.requestAnimationFrame=fn=>{jobs.set(++serial,fn);return serial;};window.cancelAnimationFrame=id=>{jobs.delete(id);};window.__flowStep=t=>{now=t;const work=[...jobs.values()];jobs.clear();for(const fn of work)fn(t);};}),'clock harness');
      await page.goto(origin+'/',{waitUntil:'load',timeout:5000});
      const slides:{src:string;alt:string;title:string;category:string}[]=await bounded(page.locator('.h-stage').evaluate(e=>JSON.parse((e as HTMLElement).dataset.slides!)),'Home payload');assert.ok(slides.length>=3);
      const seen=new Set<string>();let cross=false,link:string|null|undefined;
      for(let t=0;t<=slides.length*8000;t+=100) {
        await bounded(page.evaluate(t=>window.__flowStep(t),t),'clock frame');
        await page.waitForFunction(()=>[...document.querySelectorAll<HTMLImageElement>('.h-stage img')].every(i=>i.complete&&i.naturalWidth>0),null,{timeout:5000,polling:20});
        const s=await bounded(page.evaluate(homeState),'Home frame state');assert.ok(s.width<=size.width+1);assert.ok(s.height<=size.height+1);assert.ok(s.words<=1);assert.equal(s.images.length,2);
        const visible=s.images.filter(i=>i.inside&&i.loaded&&i.opacity>=.5);assert.ok(visible.length,`DES-MOT-1 blank Home at ${t} ${size.name}`);for(const i of visible)seen.add(i.src);if(s.images.filter(i=>i.inside&&i.opacity>.02).length>1)cross=true;
        if(link===undefined)link=s.link;assert.equal(s.link,link);assert.ok(link);
        if(motion==='reduce'){assert.ok(visible.some(i=>i.src===slides[0].src&&i.opacity===1));assert.ok(s.images.filter(i=>i.opacity>.001).every(i=>i.src===slides[0].src));assert.equal(s.title,slides[0].title);assert.deepEqual(s.dots,slides.map((_,i)=>i===0));}
        else if(t%8000===4000){const index=Math.floor(t/8000)%slides.length;assert.equal(s.title,slides[index].title);assert.equal(s.category,slides[index].category);assert.deepEqual(s.dots,slides.map((_,i)=>i===index));assert.ok(visible.some(i=>i.src===slides[index].src&&i.alt===slides[index].alt));}
      }
      if(motion==='no-preference'){assert.ok(cross,'Home cross-fade is required');for(const slide of slides)assert.ok(seen.has(slide.src));}
      assert.deepEqual(errors,[]);
      if(motion==='no-preference') {
        const context=await bounded(page.context().browser()!.newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:'no-preference'}),'no-JS context');
        try {
          await bounded(context.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort()),'no-JS routing');const p=await bounded(context.newPage(),'no-JS page');p.setDefaultTimeout(5000);p.setDefaultNavigationTimeout(5000);
          await ready(p);await compact(p,size);await p.goto(origin+'/',{waitUntil:'load',timeout:5000});const s=await bounded(p.evaluate(homeState),'no-JS Home');assert.ok(s.images.some(i=>i.src===slides[0].src&&i.loaded&&i.inside&&i.opacity===1));assert.ok(s.images.filter(i=>i.opacity>.001).every(i=>i.src===slides[0].src));assert.equal(s.title,slides[0].title);
        }finally{await bounded(context.close(),'no-JS cleanup');}
      }
    });
    assert.equal(cases.size,10);for(const [w,h]of [[390,844],[844,390],[820,1180],[1180,820],[1440,900]])for(const motion of ['no-preference','reduce'])assert.ok(cases.has(`${w}x${h}:${motion}`));
  }finally{server.closeAllConnections();if(server.listening)await bounded(new Promise<void>((resolve,reject)=>server.close(e=>e?reject(e):resolve())),'HTTP shutdown');}
});
