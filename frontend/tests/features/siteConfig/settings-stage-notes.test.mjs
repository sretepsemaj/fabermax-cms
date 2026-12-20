import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { chromium } from 'playwright';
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
    await tab.route('**/*', route => route.abort());
    for (const variant of ['pf','own','classic']) {
      const pf = variant !== 'classic';
      await tab.setContent(readFileSync(join(tmp,'dist',variant,'index.html'),'utf8'),{timeout:5000});
      await tab.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));
      for (const [card,field] of [['name-logo','look'],['fonts','heading_font'],['shapes','scale_spacing'],['motion','scale_motion'],['pictures','scale_pictures']]) {
        const group = tab.locator(`#site_form details[data-fold-key="${card}"]`).first();
        assert.equal(await group.locator(`[name="${field}"]`).count(),1,field);
        assert.equal(/stage 2/i.test(await group.innerText()),pf,card);
      }
      const colors = tab.locator('#site_form details[data-fold-key="colors"]');
      assert.equal(await colors.locator('[name="palette_accent"]').count(),1);
      // Read this card's description, not a stage note from a nested component card.
      const paletteHelp = colors.locator(':scope > div > p');
      assert.ok(await paletteHelp.isVisible(),`${variant} palette help is visible`);
      assert.equal(await paletteHelp.innerText(),pf
        ? 'Your own look uses the palette today, except Brand. Picture First uses the full palette and component colours from stage 2.'
        : 'One palette of seven colors for the whole site, then the header and footer.',`${variant} palette help`);
      for (const component of ['header','footer']) {
        const group = tab.locator(`#site_form details[data-fold-key="colors-${component}"]`);
        assert.ok(await group.locator(`[name="theme_colors_${component}_bg"]`).isVisible());
        const help = await group.innerText();
        assert.equal(/Picture First uses these component colours from stage 2/i.test(help),pf,`${variant} ${component} colours`);
        assert.equal(help.includes(`Controls the ${component} surface, text, and border defaults`),!pf);
      }
      const parent = tab.locator('#content').getByRole('combobox',{name:'Show under (optional)'});
      assert.ok(await parent.isVisible());
      const parentHelp = await parent.locator('..').innerText();
      assert.equal(/dropdown switch reveals this page in the header and in Menu; with the switch off, visitors reach it from the parent/i.test(parentHelp),pf);
      assert.equal(/parent chooses whether this page appears in a dropdown and indented in Menu/i.test(parentHelp),!pf);
      for (const id of ['#uploadForm','form[action="/admin/action/media/save"]']) {
        for (const field of ['detail_display_preset','tags']) {
          const control = tab.locator(`${id} [name="${field}"]`);
          assert.equal(await control.count(),1);
          assert.equal(/Picture First.*stage 3/i.test(await control.locator('..').innerText()),pf,`${id} ${field}`);
          assert.ok(await control.evaluate(e=>new FormData(e.form).has(e.name)));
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
      assert.equal(saved.get('detail_display_preset'),'vertical');assert.equal(saved.get('tags'),'Studio');
      assert.equal(/stage 3/i.test(await tab.locator('#content').innerText()),pf);
      assert.equal(/compact, links-only/i.test(await tab.locator('#footer_form').innerText()),pf);
      assert.equal(/folds links into Menu/.test(await tab.locator('#header_nav_form').innerText()),pf);
      assert.equal(/does not add a public heading/.test(await tab.locator('#home').innerText()),pf);
      assert.equal(/footer’s own tagline/.test(await tab.locator('#site_form').innerText()),pf);
    }
  } finally { globalThis.fetch=fetch; if (vite) await bounded(vite.close()); if (browser) await bounded(browser.close()); rmSync(tmp,{recursive:true,force:true}); }
});
