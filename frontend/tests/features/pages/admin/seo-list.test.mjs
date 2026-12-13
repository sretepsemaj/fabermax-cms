import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { chromium } from 'playwright';
import { bounded } from '../../../support/picture-first-copies.mjs';

test('actual Pages list shows review labels on marked published pages and drafts only', {timeout:180000}, async () => {
  const tmp=mkdtempSync('/tmp/seo-list-'), root=join(tmp,'frontend');
  cpSync(fileURLToPath(new URL('../../../../',import.meta.url)),root,{recursive:true,filter:path=>!['node_modules','dist','.astro','.git'].includes(path.split('/').at(-1))});
  mkdirSync(join(root,'.seo-src/pages'),{recursive:true}); mkdirSync(join(tmp,'home'));
  const pages=[{id:1,title:'Marked',path:'/marked',published:true,seo_unchecked:true}, {id:2,title:'Reviewed',path:'/reviewed',published:true,seo_unchecked:false}, {id:3,title:'Draft page',path:'/draft',published:false,seo_unchecked:true}, {id:4,title:'Legacy',path:'/legacy',published:true}];
  writeFileSync(join(root,'.seo-src/pages/index.astro'),`---\nimport PageListSection from '../../src/features/pages/admin/components/createPage/PageListSection.astro';\nconst pages:any=${JSON.stringify(pages)};\n---\n<html><body><PageListSection pages={pages} drawingFailures={new Map([[1,'Drawing failed']])} t={(_key,fallback)=>fallback}/></body></html>`);
  writeFileSync(join(root,'.seo.config.mjs'),`export default {output:'static',srcDir:'.seo-src',outDir:'.seo-dist',publicDir:'.empty',cacheDir:${JSON.stringify(join(tmp,'astro'))},vite:{cacheDir:${JSON.stringify(join(tmp,'vite'))}}};`);
  let browser;
  try {
    const build=spawnSync(process.execPath,[join(dirname(fileURLToPath(import.meta.resolve('astro/package.json'))),'astro.js'),'build','--config','./.seo.config.mjs'],{cwd:root,env:{...process.env,HOME:join(tmp,'home'),ASTRO_TELEMETRY_DISABLED:'1'},timeout:120000,encoding:'utf8',maxBuffer:20*1024*1024});
    assert.ifError(build.error);assert.equal(build.status,0,build.stdout+build.stderr);
    browser=await chromium.launch({timeout:10000});const context=await bounded(browser.newContext());context.setDefaultTimeout(5000);
    await context.route('**/*',route=>route.abort());const tab=await bounded(context.newPage());
    await tab.setContent(readFileSync(join(root,'.seo-dist/index.html'),'utf8'),{waitUntil:'domcontentloaded',timeout:10000});
    assert.equal(await tab.getByText('SEO not checked yet',{exact:true}).count(),2);
    for(const id of [1,3]) assert.equal(await tab.locator(`a[href="/admin/pages/${id}"]`).getByText('SEO not checked yet',{exact:true}).count(),1);
    for(const id of [2,4]) assert.equal(await tab.locator(`a[href="/admin/pages/${id}"]`).getByText('SEO not checked yet',{exact:true}).count(),0);
    assert.equal(await tab.locator('a[href="/admin/pages/3"]').getByText('Draft',{exact:true}).count(),1);
    assert.equal(await tab.getByText("Can't be shown",{exact:true}).count(),1);
    assert.equal(await tab.getByText('4 pages · 1 draft',{exact:true}).count(),1);
    await bounded(context.close());
  } finally {if(browser) await bounded(browser.close());rmSync(tmp,{recursive:true,force:true});}
});
