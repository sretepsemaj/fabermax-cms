import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { start, astro, root } from '../../../support/picture-first-copies.mjs';

test('DES-LNK-1: real visitor and export responses draw inline links with export prefix', {timeout:60000}, async () => {
 const harness = await start(false);
 const dir = mkdtempSync('/tmp/sentence-export-');
 const site = {id:1,identity:{site_name:'Studio',page_design:'picture_first'},seo_defaults:{}};
 const body = 'Before [the story](/target), [outside](https://outside.example/?a=1&b=2) and [mail](mailto:owner@example.test).';
 const pages = [{id:1,path:'/about',title:'About',template:'content',published:true,show_in_nav:true,content:{schema:'page.sections.v1',sections:[{id:'prose',type:'slot_section',layout:'slot_section.text',content:{values:{body}}}]}}];
 try {
  harness.state.pages = pages; harness.state.media = [];
  const response = await harness.respond(astro(harness.state.host),site,'/about');
  assert.equal(response.status,200);
  const html = await response.text();
  assert.ok(html.includes('Before <a href="/target">the story</a>, <a href="https://outside.example/?a=1&amp;b=2">outside</a> and <a href="mailto:owner@example.test">mail</a>.'));
  for(const [name,value] of Object.entries({site:{site_config:site,footer:{show_site_name:true}},pages:{items:pages},media:{items:[]},manifest:{settings:{base_path:'/folio',public_site_url:'https://static.example'}}}))writeFileSync(join(dir,name+'.json'),JSON.stringify(value));
  const result = spawnSync(process.execPath,[join(root,'src/features/export/checkPictureFirst.mjs'),dir,'--include-html'],{cwd:root,encoding:'utf8',timeout:30000,env:{...process.env,ASTRO_TELEMETRY_DISABLED:'1',CMS_EXPORT_BASE_PATH:'/folio',CMS_EXPORT_SITE_URL:'https://static.example'}});
  assert.ifError(result.error); assert.equal(result.status,0,result.stderr);
  const output = JSON.parse(result.stdout); assert.deepEqual(output.issues,[]);
  assert.ok(output.routes['/about'].includes('Before <a href="/folio/target">the story</a>,'));
  assert.ok(!output.routes['/about'].includes('/folio/folio/'));
 } finally { await harness.close(); rmSync(dir,{recursive:true,force:true}); }
});
