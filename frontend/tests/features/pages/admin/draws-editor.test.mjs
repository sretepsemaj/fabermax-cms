import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { resolve, join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import * as pw from 'playwright';
const chromium = pw.chromium ?? pw.default?.chromium;
import { createServer } from 'vite';
import { bounded } from '../../../designs/picture-first/screens/screen-helper.ts';

// Real components, backend metadata and action route. No live network/database.
test('DES-MNU-1 DES-ALL-3: compiled editors offer drawn controls recursively and preserve Classic', {timeout:240000}, async()=>{
 const tmp=mkdtempSync('/tmp/draws-editor-'),root=join(tmp,'frontend');
 cpSync(fileURLToPath(new URL('../../../../',import.meta.url)),root,{recursive:true,filter:p=>!['node_modules','dist','.astro','.git'].includes(p.split('/').at(-1))});
 mkdirSync(join(tmp,'home'));mkdirSync(join(root,'.offer-src/pages'),{recursive:true});
 cpSync(new URL('./draws-editor.astro.txt',import.meta.url),join(root,'.offer-src/pages/[case].astro'));
 const env={...process.env,ASTRO_TELEMETRY_DISABLED:'1',HOME:join(tmp,'home'),XDG_CACHE_HOME:join(tmp,'cache')};
 const backend=join(tmp,'backend');
 cpSync(new URL('../../../../../backend/app',import.meta.url),join(backend,'app'),{recursive:true});
 env.PYTHONPATH=backend;
 const exported=spawnSync('python',['-c',`from dataclasses import asdict\nimport json\nfrom app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS\nfrom app.cms.slot_layouts.html import compile_layout\nprint(json.dumps([{**asdict(l),'slots':compile_layout(l.source).slots} for l in BUILTIN_LAYOUTS.values()]))`],{cwd:backend,env,encoding:'utf8',timeout:15000});
 assert.equal(exported.status,0,exported.stderr);const layouts=JSON.parse(exported.stdout);writeFileSync(join(root,'.offer-src/layouts.json'),exported.stdout);
 writeFileSync(join(root,'.offer-src/settings.ts'),`const seen=new Set();export async function loadAdminSiteConfig(Astro){if(!(Astro.request instanceof Request))throw Error('Real request required');const p=Astro.url.pathname;if(seen.has(p))throw Error('Loaded twice');seen.add(p);return {identity:{site_name:'Offline',page_design:p.startsWith('/pf-')?'picture_first':'classic'},seo_defaults:{}};}`);
 writeFileSync(join(root,'.offer.config.mjs'),`import {resolve,dirname} from 'node:path';const target=resolve('src/features/siteConfig/admin/ssr');export default {output:'static',srcDir:'.offer-src',publicDir:'.empty',outDir:'.offer-dist',vite:{cacheDir:${JSON.stringify(join(tmp,'cache'))},plugins:[{name:'offline-settings',enforce:'pre',resolveId(id,importer){if(importer&&(id.startsWith('.')||id.startsWith('/'))&&resolve(dirname(importer.split('?')[0]),id).replace(/\\.ts$/,'')===target)return resolve('.offer-src/settings.ts');}}]}};`);
 const state={};globalThis.__drawEditor=state;let browser,vite;
 try{
  const persisted={};
  const buildEditor=()=>{writeFileSync(join(root,'.offer-src/dropdown.json'),JSON.stringify(persisted));const build=spawnSync(process.execPath,[join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))),'astro.js'),'build','--config','.offer.config.mjs'],{cwd:root,env,timeout:120000,encoding:'utf8',maxBuffer:16*1024*1024});assert.ifError(build.error);assert.equal(build.status,0,build.stdout+build.stderr);};
  buildEditor();
  const api=join(root,'src/features/pages/admin/api');
  vite=await bounded(createServer({root,configFile:false,envFile:false,cacheDir:join(tmp,'vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false},plugins:[{name:'offline-api',enforce:'pre',resolveId(id,importer){if(importer&&id.startsWith('.')&&resolve(dirname(importer),id).replace(/\.ts$/,'')===api)return '\0page-api';},load(id){if(id==='\0page-api')return 'export async function getAdminPage(){return globalThis.__drawEditor.current}export async function updateAdminPage(id,payload){globalThis.__drawEditor.saved=payload;return payload}';}}]}),'vite');
  const {POST}=await bounded(vite.ssrLoadModule('/src/pages/admin/action/pages/update.ts'),'action');
  browser=await chromium.launch({headless:true,timeout:10000,args:['--no-sandbox']});const context=await bounded(browser.newContext(),'context');context.setDefaultTimeout(5000);context.setDefaultNavigationTimeout(10000);
  const dist=join(root,'.offer-dist');
  await bounded(context.route('**/*',async route=>{const u=new URL(route.request().url());let path=u.pathname;if(path.endsWith('/'))path+='index.html';const file=resolve(dist,'.'+path);let body;try{assert.equal(u.origin,'http://fixture.test');assert.ok(file.startsWith(dist+'/'));body=readFileSync(file);}catch{await route.fulfill({status:404,body:''});return;}await route.fulfill({status:200,contentType:extname(file)==='.js'?'text/javascript':extname(file)==='.css'?'text/css':'text/html',body});}),'offline routes');
  const page=await bounded(context.newPage(),'page'),errors=[];page.on('pageerror',e=>errors.push(e.message));
  const click=selector=>bounded(page.locator(selector).first().evaluate(e=>e.click()),selector);
  const options=()=>bounded(page.locator('[data-template-select]').evaluate(e=>[...e.options].map(o=>o.value)),'options');
  const choose=value=>bounded(page.locator('[data-template-select]').evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));},value),'choice');
  async function submit(template){const entries=await bounded(page.evaluate(()=>{const f=document.querySelector('form[action="/admin/action/pages/update"]');f.addEventListener('submit',e=>e.preventDefault(),{once:true});f.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));return [...new FormData(f).entries()];}),'submit');const body=new FormData();for(const[k,v]of entries)body.append(k,v);state.current={id:18,template};state.saved=null;await bounded(POST({request:new Request('http://fixture.test',{method:'POST',body}),url:new URL('http://fixture.test'),redirect:(p,s)=>new Response(null,{status:s,headers:{location:p}})}),'action');assert.ok(state.saved);assert.equal(state.saved.title,'Editor');assert.equal(state.saved.seo_title,'SEO');return state.saved.content;}
  const storyCard = page.locator('[data-section-editor-card][data-section-id="feature"]');
  const size = storyCard.getByRole('combobox', {name: 'Picture size', exact: true, includeHidden:true});
  const side = storyCard.getByRole('combobox', {name: 'Picture side', exact: true, includeHidden:true});
  const look = content => content.sections.find(s => s.id === 'feature').settings;
  const kept = {anchor:'portrait', variant:'photo_right'};
  for(const design of ['pf','classic'])for(const template of ['home','content','contact','media']){
   const pf=design==='pf';await page.goto(`http://fixture.test/${design}-${template}/`,{waitUntil:'load'});
   if(template!=='media')await page.waitForFunction(()=>document.querySelector('[data-page-sections-editor]')?.dataset.initialized==='true');
   await bounded(page.evaluate(()=>{document.querySelectorAll('details').forEach(e=>e.open=true);document.querySelectorAll('[data-section-editor-card]').forEach(e=>e.classList.remove('hidden'));}),'open');
   if(template!=='media'){
    assert.equal(await page.locator('[data-template-all]').count(),pf?0:1);
    const initial=await options();
    if(pf){
     const expected=template==='home'?['gallery_strip','call_to_action','doorways']:['feature_split','text','link_list','contact_visit','picture_scenes','faq','call_to_action'];
     assert.deepEqual(initial.filter(x=>x.startsWith('slot:')).sort(),expected.map(x=>'slot:slot_section.'+x).sort());
     assert.equal(await page.locator('optgroup[label="Older kinds of section"], [data-slot-source], [data-slot-css], [data-slot-variant], [data-look-select], [data-orion-builder]').count(),0);
     assert.equal(await page.locator('[data-section-image-link], [data-section-image-field="shape"]').count(),0);
     const badSwitches=await page.locator('[data-section-layout-select]').evaluateAll(es=>es.flatMap(e=>[...e.options].map(o=>o.value)));
     assert.ok(badSwitches.every(x=>!x.endsWith('.custom')&&!x.endsWith('.hero')));
    }else{
     const fits={home:['home'],content:['content','about'],contact:['contact']}[template];
     assert.deepEqual(initial.sort(),layouts.filter(l=>l.page_kinds.some(k=>fits.includes(k))).map(l=>'slot:'+l.key).sort());
     await page.locator('[data-template-all]').evaluate(e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}));});
     assert.ok((await options()).includes('slot:slot_section.custom'));
     assert.ok(await page.locator('optgroup[label="Older kinds of section"]').count());
    }
   }
   // DES-LNK-1: help belongs to each paragraph control, never Classic controls.
   const help = await page.evaluate(() => {
    const fields = ['body','story','intro','text','answer','name','address','hours','location'];
    return [...document.querySelectorAll('[data-slot-input], [data-section-field], [data-image-header-field="intro"]')].filter(e => fields.includes(e.dataset.sectionField || e.closest('[data-slot-value]')?.dataset.slotValue || e.dataset.imageHeaderField)).map(e => {
     for (let p=e.parentElement,n=0;p&&n<6;p=p.parentElement,n++) {
      if(p.querySelectorAll('textarea,input:not([type="hidden"])').length>1)break;
      if(p.textContent.includes('To add a link, write [words](address)'))return true;
     }
     return false;
    });
   });
   if(template!=='home'){assert.ok(help.length);assert.ok(help.every(present=>present===pf));}
   if(['content','contact'].includes(template)) {
    // Picture First supports both legacy types. Classic's server-rendered
    // template-specific controls intentionally remain as before.
    assert.equal(await page.locator('[data-section-id="legacy-intro"] textarea[data-section-field="body"]').count(),pf||template==='contact'?1:0);
    assert.equal(await page.locator('[data-section-id="legacy-rich"] textarea[data-section-field="body"]').count(),pf||template==='content'?1:0);
   }
   let content=await submit(template);
   assert.ok(!('picture_split' in content));
   const story = template === 'content' || template === 'contact';
   assert.equal(await page.locator('select[name="picture_split"]').count(), 0);
   for (const name of ['Picture size', 'Picture side']) assert.equal(await page.getByRole('combobox',{name,exact:true,includeHidden:true}).count(),pf && story ? 1 : 0);
   const dropdown=page.getByRole('checkbox',{name:'Show the pages under it as a dropdown',exact:true});
   if(template==='content'){
    assert.ok(await dropdown.isChecked());
    for(const value of [false,true]){await dropdown.setChecked(value);await submit(template);assert.equal(state.saved.show_children_as_dropdown,value);}
   }else{assert.equal(await dropdown.count(),0);assert.ok(!('show_children_as_dropdown' in state.saved));}
   if(template==='home'){
    const toggle=page.getByRole('checkbox',{name:'Show in navigation',exact:true});
    for(const on of [true,false]){await toggle.setChecked(on);await submit(template);assert.equal(state.saved.show_in_nav,on);assert.equal(state.saved.path,'/');}
    const values=content.sections[0].content.values;
    assert.equal(values.photos[0].photo.alt,'Saved alt');assert.equal(values.photos[0].title,'Drawn title');
    if(pf){assert.deepEqual(Object.keys(values),['photos']);assert.deepEqual(Object.keys(values.photos[0]).sort(),['label','photo','title']);assert.deepEqual(Object.keys(content.sections[1].content.values),['action']);assert.equal(await page.getByText("Picture First doesn't show this section; remove it or replace it.",{exact:true}).count(),1);assert.deepEqual(await page.locator('[data-section-id="cta"] [data-slot-link-kind]').evaluate(e=>[...e.options].map(o=>o.value)),['','page']);}
    else assert.equal(values.photos[0].caption,'Ignored caption');
    await click('[data-page-section][data-section-id="legacy"] [data-section-delete]');assert.ok(!(await submit(template)).sections.some(s=>s.id==='legacy'));
    await click('[data-section-undo]');assert.equal((await submit(template)).sections.find(s=>s.id==='legacy').content.values.story,'Opaque legacy words');
    if(pf){
     await choose('slot:slot_section.gallery_strip');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),true);
     await choose('slot:slot_section.call_to_action');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),true);
     await click('[data-section-id="photos"] [data-slot-list-action="add"]');const item=page.locator('[data-section-id="photos"] [data-slot-item]').last();assert.deepEqual(await item.locator(':scope > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['label','photo','title']);await item.locator('[data-slot-list-action="up"]').evaluate(e=>e.click());await item.locator('[data-slot-list-action="remove"]').evaluate(e=>e.click());await submit(template);
     for(const id of ['photos','cta','legacy'])await click(`[data-page-section][data-section-id="${id}"] [data-section-delete]`);
     await choose('slot:slot_section.gallery_strip');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),false);await click('[data-add-page-section]');
     await click('[data-section-editor-card][data-active="true"] [data-slot-list-action="add"]');
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-item] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['label','photo','title']);
     assert.equal((await submit(template)).sections.length,1);
    }
   }else if(template==='media'){
    assert.equal(content.page_header.heading,'Drawn gallery');assert.equal(content.page_header.intro,'Drawn intro');assert.equal(content.show_page_header,false);
    if(pf){assert.deepEqual(Object.keys(content).sort(),['page_header','show_page_header']);assert.ok(!('eyebrow'in content.page_header));assert.equal(await page.locator('[data-image-header-field="eyebrow"], [data-add-image-link], [data-image-template-field^="display."]').count(),0);}else assert.equal(content.display.layout_variant,'flow');
   }else{
    assert.equal(content.show_page_header,false);
    if(pf){assert.ok(!('eyebrow'in content.sections[0].content.values));assert.deepEqual(Object.keys(content.sections[1].content.values),['questions']);assert.ok(!content.sections[2].content.values.photo.link);assert.equal(content.sections[2].content.values.eyebrow,'Drawn eyebrow');}
    await page.locator('[data-section-id="text"] [data-slot-value="body"] textarea').evaluate(e=>{e.value='Edited allowed body';e.dispatchEvent(new Event('input',{bubbles:true}));});assert.equal((await submit(template)).sections[0].content.values.body,'Edited allowed body');
    await choose('slot:slot_section.faq');await click('[data-add-page-section]');if(pf){
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-fields] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue)),['questions']);
     await page.locator('[data-section-editor-card][data-active="true"] [data-section-layout-select]').evaluate(e=>{e.value='slot_section.text';e.dispatchEvent(new Event('change',{bubbles:true}));});
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-fields] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['body','title']);
     assert.ok(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-value="body"]').textContent().then(text=>text.includes('To add a link, write [words](address)')));
     await choose(template==='content'?'type:content_hero':'type:contact_intro');await click('[data-add-page-section]');
     if(template==='content'){
      const active='[data-section-editor-card][data-active="true"]';
      for(const [selector,value] of [['[data-section-field="headline"]','Typed heading'],['[data-section-field="body"]','Typed body'],['[data-section-image-field="path"]','/media/typed.webp'],['[data-section-image-field="alt"]','Typed alt'],['[data-section-field="eyebrow"]','Typed label'],['[data-section-action="primary_action"] [data-section-action-field="label"]','Typed action'],['[data-section-action="primary_action"] [data-section-action-field="href"]','/work']])await page.locator(active+' '+selector).evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));},value);
      const typed=(await submit(template)).sections.find(s=>s.type==='content_hero');assert.equal(typed.content.primary_action.label,'Typed action');assert.equal(typed.content.image.alt,'Typed alt');assert.equal(typed.content.eyebrow,'Typed label');assert.ok(!typed.content.image.link);
     }else assert.equal(await page.locator('[data-section-editor-card][data-active="true"] [data-section-field="eyebrow"]').count(),0);
    }
   }
   if (story) {
    assert.ok(!('picture_split' in await submit(template)), 'unrelated edits keep the key absent');
    assert.equal(await storyCard.locator('[data-slot-variant]').count(), pf ? 0 : 1);
    assert.deepEqual(look(await submit(template)), kept);
    if (pf) {
     await click('[data-page-section][data-section-id="feature"]');
     assert.deepEqual(await size.locator('option').allTextContents(), ['Same as site','Half and half','Picture larger']);
     assert.deepEqual(await side.locator('option').allTextContents(), ['Same as site','Left','Right']);
     assert.equal(await size.inputValue(),''); assert.equal(await side.inputValue(),'');
     for (const picture_size of ['half','larger']) for (const picture_side of ['left','right']) {
      await size.selectOption(picture_size); await side.selectOption(picture_side);
      assert.deepEqual(look(await submit(template)), {...kept, picture_size, picture_side});
     }
     await side.selectOption({label:'Same as site'});
     assert.deepEqual(look(await submit(template)), {...kept, picture_size:'larger'});
     await side.selectOption('right');
    }
    await click('[data-section-move="down"]');
    await click('[data-section-delete]');
    await click('[data-section-undo]');
    await choose('slot:slot_section.text');
    await click('[data-add-page-section]');
    const saved = await submit(template);
    assert.ok(!('picture_split' in saved));
    if (pf) assert.deepEqual(look(saved), {...kept, picture_size:'larger', picture_side:'right'});
    // Simulate an existing page; the old page-wide split is now read-only.
    persisted[design+'-'+template] = {content: {...saved, picture_split: template === 'contact' ? 'half' : 'picture_larger'}};
   }
  }
  // Recompile from the actual action's saved value, not the old DOM state.
  const openParent=async()=>{await page.goto('http://fixture.test/pf-content/');await page.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));};
  const switchInput=page.getByRole('checkbox',{name:'Show the pages under it as a dropdown',exact:true});
  await openParent();
  for(const enabled of [false,true]){
   await switchInput.setChecked(enabled);await submit('content');
   persisted['pf-content'].show_children_as_dropdown=state.saved.show_children_as_dropdown;
   buildEditor();await openParent();assert.equal(await switchInput.isChecked(),enabled);
  }
  for (const reset of [false, true]) {
   for (const design of ['classic', 'pf']) for (const template of ['contact', 'content']) {
    const key = design+'-'+template;
    await page.goto('http://fixture.test/'+key+'/');
    await page.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));
    assert.equal((await submit(template)).picture_split, template === 'contact' ? 'half' : 'picture_larger');
    if (design === 'pf') {
     await click('[data-page-section][data-section-id="feature"]');
     assert.equal(await size.inputValue(), reset ? '' : 'larger');
     assert.equal(await side.inputValue(), reset ? '' : 'right');
     if (!reset) {
      await size.selectOption({label:'Same as site'});
      assert.deepEqual(look(await submit(template)), {...kept, picture_side:'right'});
      await side.selectOption({label:'Same as site'});
      persisted[key].content = await submit(template);
     }
     assert.deepEqual(look(await submit(template)), kept);
    }
   }
   if (!reset) buildEditor();
  }
  assert.deepEqual(errors,[]);await bounded(context.close(),'context close');
 }finally{if(browser)await bounded(browser.close(),'browser close');if(vite)await bounded(vite.close(),'vite close');delete globalThis.__drawEditor;rmSync(tmp,{recursive:true,force:true});}
});
