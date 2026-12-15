import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,extname} from 'node:path';
import {chromium} from 'playwright';
import {lookPaths} from '../../designs/picture-first/look-fixture.mjs';
const root=resolve(process.argv[2]);
const browser=await chromium.launch({headless:true,args:['--no-sandbox'],timeout:15000});
try{
 const context=await browser.newContext({viewport:{width:1440,height:900},colorScheme:'dark',javaScriptEnabled:false});context.setDefaultTimeout(5000);context.setDefaultNavigationTimeout(10000);const denied=[],fonts=new Set();
 await context.route('**/*',async route=>{
  const url=new URL(route.request().url());if(url.origin!=='https://look.test'||!url.pathname.startsWith('/folio/')){denied.push(url.href);return route.fulfill({status:404,body:''});}
  let path=url.pathname.slice('/folio'.length);if(!extname(path))path=path.replace(/\/$/,'')+'/index.html';
  const file=resolve(root,'.'+path);let body;try{assert.ok(file.startsWith(root+'/'));body=readFileSync(file);}catch{return route.fulfill({status:404,body:''});}
  if(/\.(woff2|ttf)$/.test(file))fonts.add(file);
  return route.fulfill({contentType:({'.html':'text/html','.svg':'image/svg+xml','.woff2':'font/woff2','.ttf':'font/ttf','.css':'text/css','.js':'text/javascript'})[extname(file)]||'application/octet-stream',body});
 });
 const page=await context.newPage();for(const path of [...lookPaths,'/404.html']){
  await page.goto('https://look.test/folio'+path,{waitUntil:'load'});await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.locator('style[data-site-look="own"]').count(),1);
  const values=await page.evaluate(()=>{const name=document.querySelector('header .s-name'),nav=document.querySelector('header .s-nav');return {bg:getComputedStyle(document.body).backgroundColor,font:getComputedStyle(document.body).fontFamily,name:name.textContent,case:getComputedStyle(name).textTransform,below:nav.getBoundingClientRect().top>=name.getBoundingClientRect().bottom-.5};});
  assert.equal(values.bg,'rgb(255, 249, 239)');assert.match(values.font,/Ubuntu/);assert.equal(values.name,'quiet studio');assert.equal(values.case,'none');assert.ok(values.below);assert.doesNotMatch(await page.content(),/fonts\.(googleapis|gstatic)\.com|\/folio\/folio/);
 }
 assert.deepEqual(denied,[]);assert.ok(fonts.size>=4);await context.close();
}finally{await browser.close();}
