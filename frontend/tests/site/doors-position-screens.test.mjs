import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,cpSync,mkdirSync,rmSync,readFileSync} from 'node:fs';
import {join,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createServer} from 'vite';
import * as pw from 'playwright';
import {bounded} from './screens/screen-helper.ts';
import {TESTED_SIZES} from '../../src/site/screens/screens.ts';

// Joyce's real Home (two doors), as fingerprinted; only the doors section's settings change.
const joyce=JSON.parse(readFileSync(new URL('./fixtures/joycerobins/site.json',import.meta.url),'utf8'));
function withPosition(position){
 const data=structuredClone(joyce);
 const doors=data.pages.find(p=>p.path==='/').content.sections.find(s=>s.layout==='slot_section.doorways');
 if(position!==undefined)doors.settings={...doors.settings,doors_position:position};
 return data;
}

test('DES-CRD-7 DES-SCR-1: Doors position moves the doors on laptop and tablets, not phones; Same as site and export unchanged', {timeout:240000}, async()=>{
 const tmp=mkdtempSync('/tmp/doors-position-'),root=join(tmp,'frontend');
 cpSync(fileURLToPath(new URL('../../',import.meta.url)),root,{recursive:true,filter:p=>!['node_modules','dist','.astro','.git'].includes(basename(p))});
 mkdirSync(join(tmp,'home'));let vite,browser;
 try{
  vite=await bounded(createServer({root,configFile:false,envFile:false,cacheDir:join(tmp,'vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false,hmr:false}}),'Vite startup');
  const load=p=>bounded(vite.ssrLoadModule(join(root,p)),'load '+p);
  const {renderSitePage}=await load('src/site/route.ts');
  const {drawPictureFirstExport}=await load('src/admin/publish/pictureFirst.ts');
  const draw=async data=>{const r=await bounded(renderSitePage({...data,path:'/'}),'render');assert.equal(r.kind,'page',r.reason);return r.html;};
  const same=await draw(withPosition(undefined));
  // Same as site: no class, no extra rules; byte for byte what the fingerprint holds.
  assert.doesNotMatch(same,/h-doors-(centre|low)/);
  const drawn={same,centre:await draw(withPosition('centre')),low:await draw(withPosition('low'))};
  assert.match(drawn.centre,/class="h-page h-doors h-doors-centre"/);assert.match(drawn.low,/class="h-page h-doors h-doors-low"/);
  // A stored value the drawing does not know is Same as site (the backend refuses it on save).
  assert.equal(await draw(withPosition('middle')),same);
  // Published copies carry the choice.
  for(const position of ['centre','low']){
   const exported=await bounded(drawPictureFirstExport(withPosition(position),'/','https://static.test/'),'export');
   assert.equal(exported.status,200);assert.match(exported.html,new RegExp(`h-doors-${position}`));
  }
  assert.doesNotMatch((await bounded(drawPictureFirstExport(withPosition(undefined),'/','https://static.test/'),'export')).html,/h-doors-(centre|low)/);
  browser=await (pw.chromium ?? pw.default?.chromium).launch({headless:true,timeout:15000,args:['--no-sandbox']});
  const picture='<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800"><rect width="800" height="800" fill="teal"/></svg>';
  for(const size of TESTED_SIZES)for(const motion of ['no-preference','reduce']){
   const context=await bounded(browser.newContext({viewport:{width:size.width,height:size.height},reducedMotion:motion,javaScriptEnabled:false}),'context');
   try{
    const gaps={};
    for(const [position,html] of Object.entries(drawn)){
     const page=await bounded(context.newPage(),'page');
     await bounded(page.route('**/*',route=>route.request().isNavigationRequest()?route.fulfill({contentType:'text/html',body:html}):route.fulfill({contentType:'image/svg+xml',body:picture})),'routes');
     await page.goto('https://joyce.test/',{waitUntil:'load',timeout:10000});
     const m=await page.evaluate(()=>{const h=document.querySelector('header').getBoundingClientRect(),imgs=[...document.querySelectorAll('.h-door img')].map(i=>i.getBoundingClientRect());
      return {gap:Math.round(imgs[0].top-h.bottom),overflow:document.documentElement.scrollWidth>innerWidth,sameTop:imgs.every(r=>Math.abs(r.top-imgs[0].top)<1)||imgs.every((r,i)=>!i||r.top>imgs[i-1].top)};});
     assert.ok(!m.overflow,`${size.name} ${position}: wider than the screen`);assert.ok(m.sameTop,`${size.name} ${position}: doors out of line`);
     gaps[position]=m.gap;await page.close();
    }
    const label=`${size.name} ${size.width}x${size.height} ${motion}: ${JSON.stringify(gaps)}`;
    assert.ok(Math.abs(gaps.same-32)<=1,label);
    if(size.name==='phone'||size.name==='phone turned'){assert.equal(gaps.centre,gaps.same,label);assert.equal(gaps.low,gaps.same,label);}
    else{assert.ok(gaps.centre>=gaps.same+60,label);assert.ok(gaps.low>=gaps.centre+60,label);}
   }finally{await bounded(context.close(),'context close');}
  }
 }finally{if(browser)await bounded(browser.close(),'browser close');if(vite)await bounded(vite.close(),'vite close');rmSync(tmp,{recursive:true,force:true});}
});
