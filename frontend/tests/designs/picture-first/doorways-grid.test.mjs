import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,cpSync,mkdirSync,rmSync,readFileSync} from 'node:fs';
import {join,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createServer} from 'vite';
import {chromium} from 'playwright';
import {legacyDefaultHome} from './legacy-home.ts';
import {bounded} from './screens/screen-helper.ts';

function fixture(){
 const page=(id,path,template,title,parent=null)=>({id,path,template,title,published:true,show_in_nav:path==='/work',nav_parent_id:parent,nav_order:id,seo_title:'Saved SEO',seo_description:'Description',content:{schema:'page.sections.v1',page_header:{heading:title,intro:'Introduction'},sections:[]}});
 return {site:{identity:{site_name:'Studio',page_design:'picture_first'},seo_defaults:{}},pages:[page(1,'/','home','Home'),page(2,'/work','media','Work'),page(3,'/work/studies','media','Studies',2)],media:Array.from({length:6},(_,i)=>({id:i+1,media_type:'image',media_role:'media_image',status:'published',file_path:`/media/photo-${i}.svg`,file_key:`photo-${i}`,width:80,height:100,alt_text:'Picture '+i,title:'Title '+i,collection:'work',category:'studies',slug:'photo-'+i,materials:[],is_featured:true}))};
}
function door(i){return {photo:{source:'path',path:`/media/photo-${i}.svg`,alt:'Door alt '+i},title:'Door '+i,action:{label:'Enter '+i,href:i%2?'https://outside.example/work':'/work/studies',target_type:'external_url',page_id:null}};}
function select(data,entries){data.pages[0].content.sections=[{id:'doors',type:'slot_section',layout:'slot_section.doorways',content:{values:entries===undefined?{}:{doors:entries}}}];return data;}
const prefix=p=>'/folio'+p;

test('DES-HOM-3 DES-HOM-2 DES-GAL-5: strict mapping, one/three doors, header/title grids, exported drawing and complete frozen bytes', {timeout:180000}, async()=>{
 const tmp=mkdtempSync('/tmp/doors-public-'),root=join(tmp,'frontend');
 cpSync(fileURLToPath(new URL('../../../',import.meta.url)),root,{recursive:true,filter:p=>!['node_modules','dist','.astro','.git'].includes(basename(p))});
 mkdirSync(join(tmp,'home'));let vite,browser;
 try{
  vite=await bounded(createServer({root,base:'/folio/',configFile:false,envFile:false,cacheDir:join(tmp,'vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false,hmr:false}}),'Vite startup');
  const load=p=>bounded(vite.ssrLoadModule(join(root,p)),'load '+p);
  const {renderSitePage}=await load('src/designs/picture-first/site.ts');
  const base=(await load('tests/fixtures/fmcms38-base/picture-first/site.ts')).renderSitePage;
  const {drawPictureFirstExport}=await load('src/features/export/pictureFirst.ts');
  const {publicPageHead}=await load('src/designs/picture-first/public-head.ts');
  const render=async(data,path='/',fn=renderSitePage)=>{const result=await bounded(fn({...data,path,href:prefix,imageUrl:prefix}),'render');assert.equal(result.kind,'page',result.reason);return result.html;};
  for(const own of [false,true])for(const setting of [undefined,'gallery']){
   const d=fixture();if(setting)d.pages[2].content.opens_as=setting;
   if(own)d.pages[0].content.sections=[{id:'empty',type:'slot_section',layout:'slot_section.gallery_strip',content:{values:{photos:[]}}},{id:'own',type:'slot_section',layout:'slot_section.gallery_strip',content:{values:{photos:[{photo:door(0).photo},{photo:door(1).photo,title:'Own',label:'Independent'}]}}}];
   for(const path of ['/','/work','/work/studies','/work/studies/all','/work/studies/photo-0']) {
    const html=await render(d,path);
    assert.equal(path==='/' ? legacyDefaultHome(html) : html,await render(d,path,base),'full Vite document '+path);
   }
  }
  const none=await render(fixture());for(const entries of [undefined,[]])assert.equal(await render(select(fixture(),entries)),none);
  const invalid=[null,{},[null],Array.from({length:5},(_,i)=>door(i))];
  for(const key of ['title','photo','action'])invalid.push([{...door(0),[key]:null}]);
  for(const href of ['//evil.example','http://evil.example','javascript:alert(1)','data:text/html,x','mailto:x@example.test','/a/../b','https://user:pass@example.test'])invalid.push([{...door(0),action:{...door(0).action,href}}]);
  for(const where of ['photo','action']){const d=door(0);d[where].unknown=null;invalid.push([d]);}
  invalid.push([{...door(0),unknown:''}]);
  for(const entries of invalid){const d=select(fixture(),entries);const result=await renderSitePage({...d,path:'/'});assert.equal(result.kind,'classic');await assert.rejects(()=>drawPictureFirstExport(d,'/','https://static.test/folio/'));}
  const broken=select(fixture(),[door(0)]);broken.media[0].width=0;assert.equal((await renderSitePage({...broken,path:'/'})).kind,'classic');
  browser=await chromium.launch({headless:true,timeout:15000,args:['--no-sandbox']});
  const context=await bounded(browser.newContext({javaScriptEnabled:false}),'context');context.setDefaultTimeout(7000);
  await bounded(context.route('**/*',route=>route.fulfill(new URL(route.request().url()).pathname.startsWith('/folio/media/') ? {status:200,contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="100"><rect width="80" height="100" fill="teal"/></svg>'} : {status:200,contentType:'text/html',body:'<!doctype html><title>Offline</title>'})),'offline images');
  const page=await bounded(context.newPage(),'page');
  // A real deployment URL is essential for root-relative exported image paths.
  await page.goto('https://static.test/folio/', {waitUntil:'load',timeout:10000});
  for(const [width,height]of [[390,844],[844,390],[820,1180],[1180,820],[1440,900]]){
   await page.setViewportSize({width,height});
   for(const count of [1,3]){
    const d=select(fixture(),Array.from({length:count},(_,i)=>door(i)));
    d.pages=d.pages.slice(0,1);d.media.forEach(m=>{m.media_role='site_image';m.collection=null;m.category=null;m.slug=null;});
    const imageCalls=[],linkCalls=[];
    const canonical='https://static.test/folio/',head=publicPageHead({site:d.site,page:d.pages[0],canonical});
    const live=await renderSitePage({...d,path:'/',page:head,href:p=>{linkCalls.push(p);return prefix(p);},imageUrl:p=>{imageCalls.push(p);return prefix(p);}});
    assert.equal(live.kind,'page');assert.equal(imageCalls.length,count);assert.ok(linkCalls.every(p=>!p.startsWith('/folio')&&!p.startsWith('https:')));
    const out=await drawPictureFirstExport(d,'/',canonical);assert.equal(out.html,live.html);assert.doesNotMatch(out.html,/<script\b/);
    await page.setContent(out.html,{waitUntil:'load',timeout:10000});await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0),null,{timeout:7000});
    const boxes=await page.locator('.h-door img').evaluateAll(es=>es.map(e=>{const r=e.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,fit:getComputedStyle(e).objectFit};}));assert.equal(boxes.length,count);
    for(let i=0;i<count;i++){assert.equal(boxes[i].fit,'contain');assert.ok(Math.abs(boxes[i].h-boxes[0].h)<1);if(i){assert.ok(width===390?boxes[i].y>boxes[i-1].y:boxes[i].x>boxes[i-1].x);}}
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
  }
  const grid=fixture();grid.pages[2].content.opens_as='grid';grid.pages[2].content.show_page_header=false;grid.pages[2].content.page_header.links=[{label:'Related',href:'https://outside.example'}];
  const doc=await render(grid,'/work/studies');assert.match(doc,/<h1 class="s-hidden">Studies<\/h1>/);assert.match(doc,/Introduction/);assert.match(doc,/Related/);assert.doesNotMatch(doc,/<script\b|data-gallery-track|View all pictures/);
  const tiles=s=>s.match(/<main class="g-all">(.*?)<\/main>/s)?.[1];assert.equal(tiles(doc),tiles(await render(grid,'/work/studies/all')));
  grid.media=[];const empty=await render(grid,'/work/studies');assert.match(empty,/Introduction/);assert.doesNotMatch(empty,/class="g-all"|<script\b/);
  await bounded(context.close(),'context close');
  // Full independent matrix uses an actual deployment origin, including local fonts.
  for(const own of [false,true])for(const javaScriptEnabled of [false,true])for(const reducedMotion of ['reduce','no-preference']){
   const ctx=await bounded(browser.newContext({javaScriptEnabled,reducedMotion,colorScheme:'dark'}),'matrix context');ctx.setDefaultTimeout(7000);
   await bounded(ctx.route('**/*',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path.startsWith('/folio/media/')){await route.fulfill({status:200,contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="100"><rect width="80" height="100" fill="teal"/></svg>'});return;}
    if(path.startsWith('/folio/fonts/')){let body;try{body=readFileSync(join(root,'public',path.slice('/folio/'.length)));}catch{await route.fulfill({status:404,body:''});return;}await route.fulfill({status:200,body});return;}
    await route.fulfill({status:200,contentType:'text/html',body:'<!doctype html><title>Offline</title>'});
   }),'matrix routes');
   const tab=await bounded(ctx.newPage(),'matrix page');await tab.goto('https://static.test/folio/',{waitUntil:'load',timeout:10000});
   const data=fixture();if(own){data.site.identity.look='own';data.site.theme={colors:{palette:{background:'#f6ecd9',text:'#29343f',soft_text:'#52616f',surface:'#ddccaa',accent:'#673399',dark:'#111827',light:'#ffffff'}},fonts:{primary:'Ubuntu',heading:'Georgia',brand:'Ubuntu',nav:'Ubuntu'}};data.header={layout_preset:'stacked-centered'};}
   async function exported(path){const canonical='https://static.test/folio'+path,head=publicPageHead({site:data.site,page:data.pages.find(p=>p.path===path),canonical});const live=await renderSitePage({...data,path,page:head,href:prefix,imageUrl:prefix});assert.equal(live.kind,'page');const out=await drawPictureFirstExport(data,path,canonical);assert.equal(out.html,live.html);return out.html;}
   async function show(doc){assert.doesNotMatch(doc,/<script\b/);await tab.setContent(doc,{waitUntil:'load',timeout:10000});await tab.locator('img').evaluateAll(es=>es.forEach(e=>e.loading='eager'));await tab.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0),null,{timeout:7000});assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));}
   for(const [width,height,columns]of [[390,844,1],[844,390,2],[820,1180,2],[1180,820,3],[1440,900,4]]){
    await tab.setViewportSize({width,height});
    for(const count of [2,4]){
     select(data,Array.from({length:count},(_,i)=>door(i)));await show(await exported('/'));
     const boxes=await tab.locator('.h-door img').evaluateAll(es=>es.map(e=>{const r=e.getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height,fit:getComputedStyle(e).objectFit,href:e.closest('a').getAttribute('href')};}));assert.equal(boxes.length,count);
     for(let i=0;i<count;i++){const b=boxes[i];assert.ok(b.w>0&&b.h>0);assert.equal(b.fit,'contain');assert.equal(b.href,i%2?'https://outside.example/work':'/folio/work/studies');assert.ok(Math.abs(b.h-boxes[0].h)<1);if(i)assert.ok(width===390?b.y>=boxes[i-1].y+boxes[i-1].h:Math.abs(b.y-boxes[0].y)<1&&b.x>=boxes[i-1].x+boxes[i-1].w);for(const words of ['Door '+i,'Enter '+i])assert.equal(await tab.getByText(words,{exact:true}).evaluate(e=>e.closest('a')?.getAttribute('href')??e.querySelector('a')?.getAttribute('href')),b.href);}
     const alignment=await tab.locator('.h-door').evaluateAll(es=>es.map(e=>{const mid=s=>{const r=e.querySelector(s).getBoundingClientRect();return r.left+r.width/2};return {picture:mid('img'),title:mid('h2 a'),button:mid('.g-ask a'),ink:getComputedStyle(document.body).color,titleColor:getComputedStyle(e.querySelector('h2 a')).color,buttonColor:getComputedStyle(e.querySelector('.g-ask a')).color};}));
     for(const m of alignment){assert.ok(Math.abs(m.picture-m.title)<1 && Math.abs(m.picture-m.button)<1);assert.equal(m.titleColor,m.ink);if(own)assert.notEqual(m.buttonColor,m.ink);}
     if(own){await tab.waitForFunction(()=>document.fonts.check('16px Ubuntu'),null,{timeout:7000});assert.equal(await tab.locator('body').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(246, 236, 217)');assert.equal(await tab.locator('.s-name').first().evaluate(e=>getComputedStyle(e).textTransform),'none');}
    }
    data.pages[2].content.opens_as='grid';await show(await exported('/work/studies'));
    assert.equal(await tab.locator('h1').textContent(),'Studies');assert.equal(await tab.locator('[data-gallery-track],a[aria-label="View all pictures"]').count(),0);
    const gridMarkup=await tab.locator('.g-all').innerHTML();const tiles=await tab.locator('.g-all > a').evaluateAll(es=>es.map(e=>{const i=e.querySelector('img'),r=i.getBoundingClientRect(),s=e.querySelector('span');return{x:r.x,y:r.y,w:r.width,h:r.height,fit:getComputedStyle(i).objectFit,title:s.textContent,top:s.getBoundingClientRect().top,href:e.getAttribute('href')};}));
    assert.equal(tiles.length,6);assert.equal(tiles.filter(t=>Math.abs(t.y-tiles[0].y)<1).length,columns);for(const [i,t]of tiles.entries()){assert.equal(t.fit,'contain');assert.equal(t.title,data.media[i].title);assert.equal(t.href,'/folio/work/studies/photo-'+i);assert.ok(t.top>=t.y+t.h-1);assert.ok(Math.abs(t.w/t.h-.8)<.01);}
    await show(await exported('/work/studies/all'));assert.equal(await tab.locator('.g-all').innerHTML(),gridMarkup);
    // The picture address and Back remain the gallery's existing address.
    await show(await render(data,'/work/studies/photo-0'));assert.equal(await tab.getByRole('link',{name:'Back to Studies',exact:true}).getAttribute('href'),'/folio/work/studies');
   }
   await bounded(ctx.close(),'matrix context close');
  }
  const provenance=JSON.parse(readFileSync(join(root,'tests/fixtures/fmcms38-base/provenance.json')));assert.equal(provenance.loader,'vite.ssrLoadModule');
 }finally{if(browser)await bounded(browser.close(),'browser close');if(vite)await bounded(vite.close(),'vite close');rmSync(tmp,{recursive:true,force:true});}
});
