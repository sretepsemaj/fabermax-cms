import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import * as pw from 'playwright';
import { auditControls, documented } from './settings-inventory.mjs';
const chromium = pw.chromium ?? pw.default?.chromium;
import { bounded } from '../../designs/picture-first/screens/screen-helper.ts';

// Compile the production page callers. Replace settings/data transports and the
// enclosing application shell in the disposable project, not the forms under test.
test('DES-SET-4 compiled admin cards, Home editor and both picture forms', {timeout:120000}, async () => {
  const tmp = mkdtempSync(join(tmpdir(),'stage-controls-'));
  let browser, vite;
  const fetch = globalThis.fetch;
  try {
    cpSync(new URL('../../../src',import.meta.url),join(tmp,'src'),{recursive:true});
    mkdirSync(join(tmp,'fixture/pages'),{recursive:true});
    cpSync(new URL('stage-controls.astro.txt',import.meta.url),join(tmp,'fixture/pages/[variant].astro'));
    const module = (file,source) => writeFileSync(join(tmp,'src',file),source);
    module('layouts/BaseLayout.astro','<slot/>');
    module('lib/admin/context.ts',`export const loadAdminContext=async()=>({t:(_,f)=>f,tf:(_,f)=>f});`);
    module('features/pages/admin/ssr/index.ts',`export const requireAdminOrRedirect=async()=>null,loadAdminPages=async()=>[];`);
    module('features/media/images/admin/ssr.ts',`export const loadAdminImages=async()=>[];`);
    module('features/footer/admin/ssr.ts',`export { getDefaultFooterSettings as loadAdminFooterSettings } from '../public/api';`);
    module('features/headerNav/admin/ssr.ts',`export const loadAdminHeaderNavSettings=()=>({layout_preset:'picture-first',sticky:false});`);
    module('features/siteConfig/admin/api.ts',`export const getAdminReadyPalettes=()=>[],getAdminStyleGuide=()=>null,patchAdminSiteConfig=async()=>({});`);
    module('features/siteConfig/admin/ssr.ts',`export const loadAdminSiteConfig=async({url})=>({id:1,identity:{site_name:'Studio',page_design:url.pathname.includes('classic')?'classic':'picture_first',look:url.pathname.includes('own')?'own':'picture_first'},theme:{},seo_defaults:{}});`);
    writeFileSync(join(tmp,'astro.config.mjs'),`export default {srcDir:'fixture',publicDir:'empty',vite:{cacheDir:'./cache'}};`);
    const astro = join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))),'astro.js');
    const result = spawnSync(process.execPath,[astro,'build'],{cwd:tmp,timeout:80000,encoding:'utf8',env:{...process.env,ASTRO_TELEMETRY_DISABLED:'1',HOME:tmp,XDG_CACHE_HOME:join(tmp,'cache')}});
    assert.equal(result.status,0,result.stdout+result.stderr);
    vite = await createServer({root:tmp,configFile:false,envFile:false,cacheDir:join(tmp,'save-cache'),server:{middlewareMode:true,watch:null,hmr:false,ws:false}});
    const saveImage = (await vite.ssrLoadModule('/src/pages/admin/action/media/save.ts')).POST;
    const {parseFooterSettingsForm} = await vite.ssrLoadModule('/src/features/footer/admin/forms/footerForm.ts');
    browser = await chromium.launch({timeout:10000});
    const tab = await bounded(browser.newPage({javaScriptEnabled:false}));
    tab.setDefaultTimeout(4000);
    await tab.route('https://fixture.test/**', route => route.fulfill({contentType:'text/html',body:'<html></html>'}));
    await tab.goto('https://fixture.test/',{timeout:5000});
    for (const variant of ['pf','own','classic']) {
      await tab.setContent(readFileSync(join(tmp,'dist',variant,'index.html'),'utf8'),{timeout:5000});
      await tab.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));
      const controls = selector => tab.locator(selector).evaluate(f => [...f.elements]
        .filter(e => e.matches('input,select,textarea'))
        .map(e => ({name:e.name,type:e.type,id:e.id,hidden:e.classList.contains('hidden'),hooks:e.getAttributeNames()})));
      for (const [screen,selector] of [['Site,','#site_form'],['Header','#header_nav_form'],['Footer','#footer_form'],['Picture details','#uploadForm'],['Picture details','form[action="/admin/action/media/save"]'],['Page','#home form'],['Page','#content form'],['Page','#media form']]) {
        auditControls(screen,await controls(selector));
      }
      // Exercise the same audit on an actual additional editable control, including
      // one masquerading as a known transport field (not hidden).
      for (const name of ['new_undocumented_colour','palette_ready_key','']) {
        await tab.locator('#site_form').evaluate((f,name)=>{const i=document.createElement('input');i.name=name;i.id='negative';f.append(i);},name);
        const extra = await controls('#site_form');
        assert.throws(()=>auditControls('Site,',extra),/undocumented control/);
        await tab.locator('#negative').evaluate(e=>e.remove());
      }
      for (const field of ['look','heading_font','primary_font','palette_accent']) assert.equal(await tab.locator(`#site_form [name="${field}"]`).count(),1);
      assert.equal(await tab.locator('#site_form [name^="theme_colors_"], #site_form [name^="scale_"], #site_form [name^="theme_layout_"], #site_form [name^="theme_radius_"]').count(),0);
      assert.match(await tab.locator('#site_form').innerText(),/own Look to use this palette/);
      const parent = tab.locator('#content').getByRole('combobox',{name:'Show under (optional)'});
      assert.ok(await parent.isVisible());
      const parentHelp = await parent.locator('..').innerText();
      assert.equal(/dropdown switch reveals this page in the header and in Menu; with the switch off, visitors reach it from the parent/i.test(parentHelp),true);
      assert.equal(/parent chooses whether this page appears in a dropdown and indented in Menu/i.test(parentHelp),false);
      for (const id of ['#uploadForm','form[action="/admin/action/media/save"]']) {
        for (const field of ['detail_display_preset','tags']) {
          const control = tab.locator(`${id} [name="${field}"]`);
          assert.equal(await control.count(),0);
        }
      }
      const entries = selector => tab.locator(selector).evaluate(f=>[...new FormData(f)].filter(([,v])=>typeof v==='string'));
      const form = async selector => {const data=new FormData();for(const [k,v] of await entries(selector)) data.append(k,v);return data;};
      await tab.locator('#footer_form [name="layout_preset"]').selectOption('centered_v2');
      assert.equal(parseFooterSettingsForm(await form('#footer_form')).layout_preset,'centered_v2');
      let saved;
      globalThis.fetch = async (input, init) => {saved=await new Request(input,init).formData();return Response.json({ok:true,data:{media:{}}});};
      const url=new URL('https://offline.test/admin/save');
      await saveImage({url,request:new Request(url,{method:'POST',body:await form('form[action="/admin/action/media/save"]')}),redirect:(path,status)=>new Response(null,{status,headers:{location:path}})});
      for (const key of saved.keys()) assert.ok(documented('Picture details').has(key), `undocumented picture save field ${key}`);
      assert.equal(saved.has('detail_display_preset'),false);assert.equal(saved.has('tags'),false);
      assert.doesNotMatch(await tab.locator('#content').innerText(),/stage 3/i);
      assert.equal(/across the site, including Home/i.test(await tab.locator('#footer_form').innerText()),true);
      assert.equal(/folds links into Menu/.test(await tab.locator('#header_nav_form').innerText()),true);
      assert.equal(/does not add a public heading/.test(await tab.locator('#home').innerText()),true);
      assert.equal(/footer’s own tagline/.test(await tab.locator('#site_form').innerText()),true);
    }
  } finally { globalThis.fetch=fetch; if (vite) await bounded(vite.close()); if (browser) await bounded(browser.close()); rmSync(tmp,{recursive:true,force:true}); }
});
