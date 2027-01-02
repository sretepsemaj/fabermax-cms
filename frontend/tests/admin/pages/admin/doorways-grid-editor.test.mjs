import test from 'node:test';
import assert from 'node:assert/strict';
import {cpSync,mkdtempSync,mkdirSync,readFileSync,writeFileSync,rmSync} from 'node:fs';
import {resolve,join,dirname,extname,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import * as pw from 'playwright';
const chromium = pw.chromium ?? pw.default?.chromium;
import {createServer} from 'vite';
import {bounded} from '../../../site/screens/screen-helper.ts';

test('DES-HOM-2 DES-GAL-5 DES-CRD-6 DES-CRD-7: real editor, picture chooser, action, persisted reload and strict backend', {timeout:300000}, async()=>{
 const tmp=mkdtempSync('/tmp/doors-editor-'),repo=join(tmp,'repo'),root=join(repo,'frontend');
 cpSync(fileURLToPath(new URL('../../../../../',import.meta.url)),repo,{recursive:true,filter:p=>!['node_modules','dist','.astro','.git','__pycache__','data'].includes(basename(p))});
 for(const d of ['home','cache','tmp'])mkdirSync(join(tmp,d));
 mkdirSync(join(root,'.offer-src/pages'),{recursive:true});
 cpSync(new URL('./doorways-grid-editor.astro.txt',import.meta.url),join(root,'.offer-src/pages/[case].astro'));
 const env={...process.env,ASTRO_TELEMETRY_DISABLED:'1',HOME:join(tmp,'home'),XDG_CACHE_HOME:join(tmp,'cache'),TMPDIR:join(tmp,'tmp'),PYTHONPATH:join(repo,'backend'),PYTHONDONTWRITEBYTECODE:'1'};
 const run=(args,cwd,timeout=120000)=>{const r=spawnSync(args[0],args.slice(1),{cwd,env,encoding:'utf8',timeout,maxBuffer:16*1024*1024});assert.ifError(r.error);assert.equal(r.status,0,r.stdout+r.stderr);return r.stdout;};
 const layouts=run(['python','-c','from dataclasses import asdict\nimport json\nfrom app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS\nfrom app.cms.slot_layouts.html import compile_layout\nprint(json.dumps([{**asdict(l),"slots":compile_layout(l.source).slots} for l in BUILTIN_LAYOUTS.values()]))'],join(repo,'backend'),15000);
 writeFileSync(join(root,'.offer-src/layouts.json'),layouts);
 writeFileSync(join(root,'.offer-src/settings.ts'),`export async function loadAdminSiteConfig(Astro){if(!(Astro.request instanceof Request))throw Error('Real request required');return {identity:{site_name:'Offline',page_design:Astro.url.pathname.startsWith('/pf-')?'picture_first':'classic'},seo_defaults:{}};}`);
 writeFileSync(join(root,'.offer.config.mjs'),`import {resolve,dirname} from 'node:path';const target=resolve('src/admin/site-settings/admin/ssr');export default {output:'static',srcDir:'.offer-src',publicDir:'.empty',outDir:'.offer-dist',vite:{cacheDir:${JSON.stringify(join(tmp,'cache/astro'))},plugins:[{name:'offline-settings',enforce:'pre',resolveId(id,importer){if(importer&&(id.startsWith('.')||id.startsWith('/'))&&resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'')===target)return resolve('.offer-src/settings.ts');}}]}};`);
 const saved={},state={};globalThis.__doorEditor=state;
 const build=()=>{writeFileSync(join(root,'.offer-src/state.json'),JSON.stringify(saved));run([process.execPath,join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))),'astro.js'),'build','--config','.offer.config.mjs'],root);};
 let browser,vite;
 try{
  build();
  const api=join(root,'src/admin/pages/admin/api');
  vite=await bounded(createServer({root,configFile:false,envFile:false,cacheDir:join(tmp,'cache/vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false,hmr:false},plugins:[{name:'offline-api',enforce:'pre',resolveId(id,importer){if(importer&&id.startsWith('.')&&resolve(dirname(importer),id).replace(/\.ts$/,'')===api)return '\0page-api';},load(id){if(id==='\0page-api')return 'export async function getAdminPage(){return globalThis.__doorEditor.current}export async function updateAdminPage(id,payload){globalThis.__doorEditor.saved=payload;return payload}';}}]}),'vite');
  const {POST}=await bounded(vite.ssrLoadModule('/src/pages/admin/action/pages/update.ts'),'update action');
  browser=await chromium.launch({headless:true,timeout:15000,args:['--no-sandbox']});
  const context=await bounded(browser.newContext(),'context');context.setDefaultTimeout(7000);context.setDefaultNavigationTimeout(15000);
  const images=Array.from({length:4},(_,i)=>({id:i+1,file_key:'synthetic-'+i,file_path:'/media/synthetic-'+i+'.svg',thumb_path:'/media/synthetic-'+i+'.svg',title:'Picture '+(i+1),alt_text:'Media alt '+(i+1),media_type:'image',media_role:'home_image',status:'published',width:80,height:100}));
  const dist=join(root,'.offer-dist');
  await bounded(context.route('**/*',async route=>{
   const u=new URL(route.request().url());
   if(u.pathname==='/api/admin/v1/media'){await route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({ok:true,data:{items:images}})});return;}
   if(u.pathname.startsWith('/media/')){await route.fulfill({status:200,contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="100"><rect width="80" height="100" fill="teal"/></svg>'});return;}
   const path=u.pathname.endsWith('/')?u.pathname+'index.html':u.pathname,file=resolve(dist,'.'+path);let body;
   try{assert.equal(u.origin,'http://fixture.test');assert.ok(file.startsWith(dist+'/'));body=readFileSync(file);}catch{await route.fulfill({status:404,body:''});return;}
   await route.fulfill({status:200,contentType:extname(file)==='.js'?'text/javascript':extname(file)==='.css'?'text/css':'text/html',body});
  }),'routes');
  const page=await bounded(context.newPage(),'page'),errors=[];page.on('pageerror',e=>errors.push(e.message));
  async function go(key){await page.goto('http://fixture.test/'+key+'/',{waitUntil:'load'});if(key.endsWith('home')){await page.waitForFunction(()=>document.querySelector('[data-page-sections-editor]')?.dataset.initialized==='true');
   // The doors card opens from its bar, like the story card.
   const bar=page.locator('[data-page-section] [data-story-toggle]');if(await bar.count()&&(await bar.getAttribute('aria-expanded'))!=='true')await bar.click();}}
  async function submit(key){
   const entries=await bounded(page.evaluate(()=>{const f=document.querySelector('form[action="/admin/action/pages/update"]');f.addEventListener('submit',e=>e.preventDefault(),{once:true});f.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));return [...new FormData(f).entries()];}),'form submit');
   const body=new FormData();for(const[k,v]of entries)body.append(k,v);
   state.current={id:Number(body.get('id')),template:key.endsWith('home')?'home':'media',content:saved[key]};state.saved=null;
   await bounded(POST({request:new Request('http://fixture.test',{method:'POST',body}),url:new URL('http://fixture.test'),redirect:(p,s)=>new Response(null,{status:s,headers:{location:p}})}),'real action');
   assert.ok(state.saved);assert.equal(state.saved.title,'Editor');assert.equal(state.saved.seo_title,'SEO');assert.equal(state.saved.seo_description,'Description');
   saved[key]=state.saved.content;return saved[key];
  }
  const doors=()=>page.locator('[data-section-editor-card] [data-slot-value="doors"] > [data-slot-items] > [data-slot-item]');
  const add=()=>page.locator('[data-section-editor-card] [data-slot-value="doors"] > [data-slot-list-action="add"]').click();
  async function fill(i){
   const item=doors().nth(i);
   await item.locator('[data-image-choose]').click();await item.locator('[data-image-library-grid] button').nth(i).click();
   assert.equal(await item.locator('[data-section-image-field="alt"]').inputValue(),images[i].alt_text);
   await item.locator('[data-section-image-field="alt"]').fill('Edited alt '+i);
   await item.locator('[data-slot-value="title"] input').fill('Door '+i);
   await item.locator('[data-slot-link="label"]').fill('Enter '+i);
   assert.deepEqual(await item.locator('[data-slot-link-kind] option').evaluateAll(es=>es.map(e=>e.value)),['','page','web']);
   await item.locator('[data-slot-link-kind]').selectOption(i%2?'web':'page');
   if(i%2)await item.locator('[data-slot-link-text]').fill('https://outside.example/door-'+i);
   else await item.locator('[data-slot-link-page]').selectOption('/work/studies');
  }
  const values=c=>c.sections.find(s=>s.layout==='slot_section.doorways').content.values.doors;
  await go('pf-home');await page.locator('[data-template-select]').selectOption('slot:slot_section.doorways');await page.locator('[data-add-page-section]').click();
  for(let i=0;i<2;i++){await add();await fill(i);}
  assert.equal(await page.locator('[data-section-image-link], [data-section-image-field="shape"]').count(),0);
  let content=await submit('pf-home');assert.equal(values(content).length,2);
  for(let i=0;i<2;i++){const d=values(content)[i];assert.equal(d.photo.path,images[i].file_path);assert.equal(d.photo.alt,'Edited alt '+i);assert.equal(d.title,'Door '+i);assert.equal(d.action.label,'Enter '+i);assert.equal(d.action.href,i%2?'https://outside.example/door-'+i:'/work/studies');}
  build();await go('pf-home');assert.deepEqual(values(await submit('pf-home')),values(content));
  // DES-CRD-6: the doors card reads like the story card: a bar, Doors, then Look; no technical names.
  const card=page.locator('[data-page-section]').filter({has:page.locator('[data-slot-value="doors"]')});
  assert.deepEqual(await card.getByRole('heading').allTextContents(),['Doors','Look']);
  assert.match(await card.locator('[data-story-toggle]').innerText(),/1\. Doors/);
  assert.doesNotMatch(await card.innerText(),/Section ID|doorways|slot_section|Ready-made layout|Custom layout|Template/);
  for(const name of ['Move up','Move down','Delete'])assert.ok(await card.getByRole('button',{name,exact:true}).isVisible(),name);
  for(const name of ['Choose','Change','Remove'])assert.ok(await doors().nth(0).getByRole('button',{name,exact:true}).isVisible(),name);
  // DES-CRD-7: Doors position, Same as site first, saved only when chosen, kept on reload with every door.
  const position=card.locator('[data-story-choice="doors_position"]');
  assert.deepEqual(await position.locator('option').allTextContents(),['Same as site','Centre','Low']);
  assert.equal(await position.inputValue(),'');
  const settings=c=>c.sections.find(s=>s.layout==='slot_section.doorways').settings;
  assert.ok(!('doors_position' in settings(await submit('pf-home'))));
  for(const choice of ['centre','low']){
   await position.selectOption(choice);const chosen=await submit('pf-home');
   assert.equal(settings(chosen).doors_position,choice);assert.deepEqual(values(chosen),values(content));
   build();await go('pf-home');
   assert.equal(await page.locator('[data-story-choice="doors_position"]').inputValue(),choice);
   assert.deepEqual(values(await submit('pf-home')),values(content));
  }
  await page.locator('[data-story-choice="doors_position"]').selectOption('');content=await submit('pf-home');
  assert.ok(!('doors_position' in settings(content)));
  build();await go('pf-home');assert.deepEqual(values(await submit('pf-home')),values(content));
  assert.equal(await page.locator('[data-template-select] option[value="slot:slot_section.doorways"]').isDisabled(),true);
  for(let i=2;i<4;i++){await add();await fill(i);}
  assert.equal(await page.locator('[data-slot-value="doors"] > [data-slot-list-action="add"]').isDisabled(),true);
  await doors().nth(3).getByRole('button',{name:'Move up this door',exact:true}).click();
  content=await submit('pf-home');assert.deepEqual(values(content).map(d=>d.title),['Door 0','Door 1','Door 3','Door 2']);
  await go('pf-media');assert.equal(await page.getByLabel('Opens as',{exact:true}).inputValue(),'gallery');
  assert.equal(await page.locator('[data-image-template-field^="display."], [data-image-template-field^="source."]').count(),0);
  assert.ok(!('opens_as' in await submit('pf-media')));
  await page.getByLabel('Opens as',{exact:true}).selectOption('grid');const grid=await submit('pf-media');assert.equal(grid.opens_as,'grid');assert.equal(grid.show_page_header,false);assert.equal(grid.page_header.intro,'Saved introduction');
  build();await go('pf-home');assert.deepEqual(values(await submit('pf-home')),values(content));
  await doors().nth(1).getByRole('button',{name:'Remove this door',exact:true}).click();assert.equal(values(await submit('pf-home')).length,3);
  await doors().nth(0).getByRole('button',{name:'Move down this door',exact:true}).click();content=await submit('pf-home');assert.deepEqual(values(content).map(d=>d.title),['Door 3','Door 0','Door 2']);
  await go('pf-media');assert.equal(await page.getByLabel('Opens as',{exact:true}).inputValue(),'grid');await page.getByLabel('Opens as',{exact:true}).selectOption('gallery');assert.equal((await submit('pf-media')).opens_as,'gallery');
  build();await go('pf-media');assert.equal(await page.getByLabel('Opens as',{exact:true}).inputValue(),'gallery');assert.equal((await submit('pf-media')).opens_as,'gallery');
  await go('pf-home');assert.deepEqual(values(await submit('pf-home')),values(content));
  await go('classic-media');assert.equal(await page.getByLabel('Opens as',{exact:true}).inputValue(),'gallery');const classic=await submit('classic-media');assert.equal(classic.display.layout_variant,'flow');assert.ok(!('opens_as'in classic));
  assert.deepEqual(errors,[]);await bounded(context.close(),'context close');
  // Real HTTP and service refusal, not an editor-only safety assertion.
  run(['python','-m','pytest','tests/services/cms_pages/test_doorways_grid.py','tests/services/cms_pages/test_doors_position.py','-q'],join(repo,'backend'),90000);
 }finally{if(browser)await bounded(browser.close(),'browser close');if(vite)await bounded(vite.close(),'vite close');delete globalThis.__doorEditor;rmSync(tmp,{recursive:true,force:true});}
});
