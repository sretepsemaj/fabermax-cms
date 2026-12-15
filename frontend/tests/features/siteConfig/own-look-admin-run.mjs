import assert from 'node:assert/strict';
import {mkdirSync,writeFileSync,readFileSync} from 'node:fs';
import {resolve,extname} from 'node:path';
import {chromium} from 'playwright';
import {createServer} from 'vite';
import {fixture,front,temp,palette,fonts,run,bounded,catalogue} from './own-look-support.mjs';
const data=fixture();const src=resolve(front,'.fas-look-admin');mkdirSync(resolve(src,'pages'),{recursive:true});writeFileSync(resolve(src,'input.json'),JSON.stringify(data));
writeFileSync(resolve(src,'pages/index.astro'),`---\nimport SitePage from '../../src/features/siteConfig/admin/components/SitePage.astro';\nimport HeaderPage from '../../src/features/headerNav/admin/components/HeaderNavPage.astro';\nimport input from '../input.json';\nconst t=(_key,fallback)=>fallback;\n---\n<html><head><meta charset="utf-8"/></head><body><SitePage site={input.site} readyPalettes={[]} t={t}/><HeaderPage headerNav={input.header} t={t}/></body></html>\n`);
const historicalFonts = { primary: 'Historical Body', heading: 'Historical Heading', brand: 'Historical Brand', nav: 'Historical Nav' };
const legacy = structuredClone(data);
legacy.site.theme.fonts = historicalFonts;
writeFileSync(resolve(src, 'legacy-input.json'), JSON.stringify(legacy));
writeFileSync(resolve(src, 'pages/legacy.astro'), readFileSync(resolve(src, 'pages/index.astro'), 'utf8').replace("'../input.json'", "'../legacy-input.json'"));
writeFileSync(resolve(front,'fas.admin.config.mjs'),`export default {output:'static',srcDir:'.fas-look-admin',publicDir:'.fas-empty',outDir:'.fas-look-admin-dist',vite:{cacheDir:process.env.VITE_CACHE_DIR}};`);
run([process.execPath,'/node_modules/astro/astro.js','build','--config','./fas.admin.config.mjs']);
let browser,vite;const oldFetch=globalThis.fetch;const captured={};
try{
 browser=await chromium.launch({headless:true,args:['--no-sandbox'],timeout:15000});const context=await bounded(browser.newContext(),'admin context');context.setDefaultTimeout(5000);context.setDefaultNavigationTimeout(10000);
 const dist=resolve(front,'.fas-look-admin-dist');await bounded(context.route('**/*',async route=>{const url=new URL(route.request().url());let path=url.pathname;if(path.endsWith('/'))path+='index.html';const file=resolve(dist,'.'+path);let body;try{assert.equal(url.origin,'https://admin.test');assert.ok(file.startsWith(dist+'/'));body=readFileSync(file);}catch{return route.fulfill({status:404,body:''});}return route.fulfill({status:200,contentType:extname(file)==='.js'?'text/javascript':extname(file)==='.css'?'text/css':'text/html',body});}),'admin routes');
 const page=await bounded(context.newPage(),'admin page');await page.goto('https://admin.test/',{waitUntil:'load'});await bounded(page.evaluate(()=>document.querySelectorAll('details').forEach(e=>e.open=true)),'open cards');
 const look=page.locator('#site_form select[name="look"]');assert.equal(await look.count(),1);assert.ok(await look.isVisible());assert.equal(await look.inputValue(),'own');assert.deepEqual((await look.locator('option').evaluateAll(es=>es.map(e=>e.value))).sort(),['own','picture_first']);
 const keys=new Set(catalogue().map(x=>x.key));for(const [role,value]of Object.entries(fonts)){const select=page.locator(`#site_form select[name="${role}_font"]`);assert.equal(await select.count(),1);assert.ok(await select.isVisible());const choices=await select.locator('option').evaluateAll(es=>es.map(e=>e.value));assert.ok(choices.filter(Boolean).every(k=>keys.has(k)));for(const key of keys)assert.ok(choices.includes(key),role+': '+key);await select.selectOption(value);}
 for(const [key,value]of Object.entries(palette)){const input=page.locator(`#site_form [name="palette_${key}"]`).first();assert.equal(await input.count(),1);await input.evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));},value);}
 await page.locator('#site_form [name="site_name"]').fill('quiet studio');assert.ok(await page.locator('a[href="/admin/headerNav"],#site_form [name="layout_preset"]').count(),'site page offers header settings');
 for(const [name,value]of Object.entries({layout_preset:'logo-site-center-links-below-center',brand_font_size:'sm',brand_font_weight:'bold',brand_letter_spacing:'wide',nav_text_transform:'none',nav_letter_spacing:'wide',link_spacing:'tight'})){const field=page.locator(`#header_nav_form [name="${name}"]`);assert.ok(await field.isVisible(),name);await field.selectOption(value);}
 const entries=async id=>page.locator(id).evaluate(form=>{form.addEventListener('submit',e=>e.preventDefault(),{once:true});form.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));return [...new FormData(form).entries()];});const forms={site:await entries('#site_form'),header:await entries('#header_nav_form')};
 globalThis.fetch=async(input,init={})=>{const request=new Request(input,init);const path=new URL(request.url).pathname;const body=await request.json();if(path.endsWith('/site-config'))captured.site=body;else if(path.endsWith('/header-nav'))captured.header=body;else throw Error('unexpected action fetch '+path);return Response.json({ok:true,data:{id:1,...body},error:null});};
 vite=await bounded(createServer({root:front,configFile:false,envFile:false,cacheDir:resolve(temp,'admin-vite'),logLevel:'error',server:{middlewareMode:true,watch:null,ws:false,hmr:false}}),'admin Vite');
 for(const [kind,file]of [['site','src/pages/admin/action/site/save.ts'],['header','src/pages/admin/action/header-nav/save.ts']]){const {POST}=await bounded(vite.ssrLoadModule(resolve(front,file)),'load action');const body=new FormData();for(const [key,value]of forms[kind])body.append(key,value);const response=await bounded(POST({request:new Request('https://admin.test/save',{method:'POST',body}),url:new URL('https://admin.test/save'),redirect:(path,status)=>new Response(null,{status,headers:{location:path}})}),'save action');assert.equal(response.status,303);assert.ok(captured[kind]);}
 assert.equal(captured.site.identity.look,'own');for(const [key,value]of Object.entries(fonts))assert.equal(captured.site.theme.fonts[key],value);for(const [key,value]of Object.entries(palette))assert.equal(captured.site.theme.colors.palette[key],value);assert.equal(captured.header.layout_preset,'logo-site-center-links-below-center');writeFileSync(resolve(temp,'admin-payloads.json'),JSON.stringify(captured));

 // R3-001: exercise the compiled legacy controls through the actual save action.
 const { POST } = await bounded(vite.ssrLoadModule(resolve(front, 'src/pages/admin/action/site/save.ts')), 'load legacy save action');
 const saveLegacy = async expected => {
  const body = new FormData();
  for (const [key, value] of await entries('#site_form')) body.append(key, value);
  captured.site = null;
  const response = await bounded(POST({
   request: new Request('https://admin.test/save', { method: 'POST', body }),
   url: new URL('https://admin.test/save'),
   redirect: (path, status) => new Response(null, { status, headers: { location: path } }),
  }), 'save legacy fonts');
  assert.equal(response.status, 303);
  assert.deepEqual(captured.site.theme.fonts, expected);
 };
 await page.goto('https://admin.test/legacy/', { waitUntil: 'load' });
 await bounded(page.evaluate(() => document.querySelectorAll('details').forEach(e => e.open = true)), 'open legacy cards');
 for (const role of Object.keys(historicalFonts)) {
  const select = page.locator(`#site_form select[name="${role}_font"]`);
  const keep = select.locator('option', { hasText: 'Keep saved font' });
  assert.equal(await keep.count(), 1);
  const sentinel = await keep.getAttribute('value');
  assert.ok(sentinel && !keys.has(sentinel));
  assert.equal(await select.inputValue(), sentinel, role + ' initially keeps its saved font');
  const choices = await select.locator('option').evaluateAll(es => es.map(e => e.value));
  assert.ok(choices.every(value => !value || value === sentinel || keys.has(value)));
  assert.ok(!choices.includes(historicalFonts[role]), 'historical value is not a new font choice');
  if (role !== 'primary') {
   assert.equal(await select.locator('option[value=""]').textContent().then(s => s.trim()), 'Inherit primary');
  }
 }
 await page.locator('#site_form [name="site_name"]').fill('Unrelated name change');
 await saveLegacy(historicalFonts);
 for (const role of ['heading', 'brand', 'nav']) {
  const select = page.locator(`#site_form select[name="${role}_font"]`);
  await select.selectOption('');
  await saveLegacy({ ...historicalFonts, [role]: null });
  await select.selectOption('ubuntu');
  await saveLegacy({ ...historicalFonts, [role]: 'ubuntu' });
  // A catalogue selection followed by inheritance before saving must not resurrect the hidden value.
  await select.selectOption('montserrat');
  await select.selectOption('');
  await saveLegacy({ ...historicalFonts, [role]: null });
  await select.selectOption({ label: 'Keep saved font' });
  await saveLegacy(historicalFonts);
 }
 await bounded(context.close(),'admin context close');
}finally{globalThis.fetch=oldFetch;if(vite)await bounded(vite.close(),'admin Vite close');if(browser)await bounded(browser.close(),'admin browser close');}
const {adapterDocuments}=await import('./own-look-adapter.mjs');
const docs=await adapterDocuments(fixture());
for(const html of docs.values())assert.match(html,/data-site-look="own"/);
