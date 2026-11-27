import assert from 'node:assert/strict';
import { readFile, writeFile, readdir, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { createServer } from 'node:http';
import { createHash } from 'node:crypto';
export { assert, readFile, writeFile, readdir, rm, join };
const root = new URL('../../', import.meta.url);
const load=p=>import(new URL(p, root).href);
export const {renderMediaCategory}=await load('src/templates/media/index.ts');
assert.equal(typeof renderMediaCategory,'function','Media category renderer must exist');
export const {buildSite}=await load('src/generator/index.ts');
export const {checkOutput}=await load('src/generator/check-output.ts');
export const {checkStylesheets}=await load('src/screens/stylesheet-check.ts');
export const {forEachScreen}=await load('tests/screens/screen-helper.ts');
export const {screenFor}=await load('src/screens/screens.ts');
export const {scrollScript,scrollFrame}=await load('src/motion/scroll.ts');
export const {clockScript}=await load('src/motion/clock.ts');
export const {pictureFirst}=await load('src/skins/picture-first/index.ts');
const {importSnapshot}=await load('src/import/index.ts');
export const json=async p=>JSON.parse(await readFile(p,'utf8'));
export async function tree(root,rel=''){const result={};for(const e of (await readdir(join(root,rel),{withFileTypes:true})).sort((a,b)=>a.name.localeCompare(b.name))){const p=rel?rel+'/'+e.name:e.name;if(e.isDirectory())Object.assign(result,await tree(root,p));else{assert.ok(e.isFile(),p);result[p]=createHash('sha256').update(await readFile(join(root,p))).digest('hex');}}return result;}
export async function setup(){
  const root=await mkdtemp(join(tmpdir(),'cms29-'));let server;
  const close=async()=>{if(server)await new Promise(r=>server.close(r));await rm(root,{recursive:true,force:true});};
  try{
    const repo=join(root,'repo'),store=join(root,'store'),out=join(root,'out'),slug='mary-silverwood';
    await importSnapshot(new URL('../import/fixtures/mary-silverwood', import.meta.url).pathname,repo,store,join(root,'import-report.json'));
    const folder=join(repo,'sites',slug),site=await json(join(folder,'site.json')),library=await json(join(folder,'library.json'));
    const pages=[];for(const n of (await readdir(join(folder,'pages'))).sort()){const file=join(folder,'pages',n);pages.push({...await json(file),file});}
    assert.equal(pages.length,8);
    const result=await buildSite(repo,slug,store,out);assert.ok(result&&Array.isArray(result.skipped),'buildSite must return its skipped-page list');
    assert.deepEqual(result.skipped,[]);
    const categories=pages.filter(p=>p.template==='Media'&&p.view==='category');assert.equal(categories.length,4);
    server=createServer(async(req,res)=>{try{let p=new URL(req.url,'http://localhost').pathname;if(p.includes('..'))throw Error();if(!p.split('/').at(-1).includes('.'))p=p.replace(/\/$/,'')+'/index.html';const b=await readFile(join(out,p.replace(/^\//,'')));res.writeHead(200,{'Content-Type':p.endsWith('.webp')?'image/webp':p.endsWith('.png')?'image/png':p.endsWith('.jpg')?'image/jpeg':'text/html'});res.end(b);}catch{res.writeHead(404);res.end('missing');}});
    await new Promise((r,j)=>{server.once('error',j);server.listen(0,'127.0.0.1',r);});
    return {root,repo,store,out,slug,folder,site,library,pages,categories,result,origin:'http://127.0.0.1:'+server.address().port,close};
  }catch(e){await close();throw e;}
}
// A finite host-side event delivery pause also works when page scripts are disabled.
// Callers assert the resulting state; this pause is not an expected-condition check.
export const settle=page=>new Promise(r=>setTimeout(r,80));
export async function progress(page,n,p){await page.locator('.g-track').nth(n).evaluate((e,p)=>{const b=e.getBoundingClientRect();scrollTo(0,scrollY+b.top+(b.height-innerHeight)*p);},p);await settle(page);}
