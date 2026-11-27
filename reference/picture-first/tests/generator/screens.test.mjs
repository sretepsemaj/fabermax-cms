import { assert, join, readFile, rm, entry, fixture, siteId } from './support.mjs';
import { createServer } from 'node:http';
const buildSite=await entry();
const { forEachScreen }=await import('../screens/screen-helper.ts');
const { TESTED_SIZES }=await import('../../src/screens/screens.ts');
assert.deepEqual(TESTED_SIZES.map(s=>[s.width,s.height]),[[390,844],[844,390],[820,1180],[1180,820],[1440,900]]);
const f=await fixture(); let server;
try {
  const out=join(f.dir,'built'); await buildSite(f.root,siteId,f.media,out);
  server=createServer(async(req,res)=>{
    try {
      let path=new URL(req.url,'http://localhost').pathname;
      if(path.includes('..')) throw new Error('invalid path');
      if(path.endsWith('/')) path+='index.html';
      const data=await readFile(join(out,path.replace(/^\//,'')));
      res.writeHead(200,{'Content-Type':path.endsWith('.png')?'image/png':path.endsWith('.css')?'text/css':path.endsWith('.js')?'text/javascript':'text/html'}); res.end(data);
    } catch {res.writeHead(404);res.end('missing');}
  });
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);});
  const origin='http://127.0.0.1:'+server.address().port;
  async function visible(page,size) {
    await page.locator('img').first().evaluate(img=>img.decode());
    const state=await page.evaluate(()=>{
      const root=document.documentElement, frame=document.querySelector('.h-page');
      const images=[...document.images].map(i=>({width:i.getAttribute('width'),height:i.getAttribute('height'),loaded:i.complete&&i.naturalWidth>0}));
      const rects=[...document.querySelectorAll('.h-head,.h-foot,.h-head a,.h-foot a,img,.g-words')].map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.right,r.bottom,r.width,r.height];});
      return {scroll:[root.scrollWidth,root.scrollHeight],height:frame?.getBoundingClientRect().height,images,rects,title:document.title};
    });
    assert.equal(state.title,'Studio Test'); assert.equal(state.height,size.height,'Home is exactly one screen tall');
    assert.ok(state.scroll[0]<=size.width && state.scroll[1]<=size.height,'no horizontal or vertical scroll');
    assert.ok(state.images.length>0); for(const i of state.images) {assert.ok(i.loaded);assert.ok(Number(i.width)>0&&Number(i.height)>0);}
    assert.ok(state.rects.length>=5); for(const [x,y,right,bottom,w,h] of state.rects) assert.ok(x>=-1&&y>=-1&&right<=size.width+1&&bottom<=size.height+1&&w>0&&h>0,'visible layout stays inside viewport');
  }
  for(const file of f.pageFiles) {
    const cases=[];
    await forEachScreen('about:blank',async(page,{size,motion})=>{
      cases.push([size.width,size.height,motion]);
      const errors=[],requests=[]; page.on('pageerror',e=>errors.push(e.message)); page.on('request',r=>requests.push(r.url()));
      await page.goto(origin+'/'+file); await visible(page,size);
      assert.deepEqual(errors,[],'no browser script errors');
      assert.ok(requests.every(url=>url.startsWith(origin+'/')),'only the generated static site supplies resources');
      if(motion==='reduce') assert.equal(await page.evaluate(()=>matchMedia('(prefers-reduced-motion: reduce)').matches),true);
      const disabled=await page.context().browser().newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:motion});
      try {const plain=await disabled.newPage();await plain.goto(origin+'/'+file);await visible(plain,size);} finally {await disabled.close();}
    });
    assert.equal(cases.length,10,'SCR-TEST-1 five sizes times two motion preferences');
    assert.equal(new Set(cases.map(x=>x.join(':'))).size,10);
  }
  console.log('SCR-TEST-1 GEN-BLD-1: generated pages fit all ten screen cases and display without JavaScript');
} finally {
  if(server) await new Promise((resolve,reject)=>server.close(e=>e?reject(e):resolve()));
  await rm(f.dir,{recursive:true,force:true});
}
