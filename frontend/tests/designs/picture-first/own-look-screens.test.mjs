import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {chromium} from 'playwright';
import {renderSitePage} from '../../../src/designs/picture-first/site.ts';
import {renderNotFound} from '../../../src/designs/picture-first/templates/not-found.ts';
import {lookFixture,lookPaths} from './look-fixture.mjs';

test('DES-LOOK-1..3 eight documents, five screens, motion, script, colour scheme and both headers', {timeout:240000}, async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox'],timeout:15000});
 try{for(const center of [false,true]){
 const input=lookFixture(center?'stacked-centered':'theme_inline_split');const docs=new Map();for(const path of lookPaths)docs.set(path,(await renderSitePage({...input,path})).html);docs.set('/missing',renderNotFound({...input,path:'/missing'}));
 for(const [width,height] of [[390,844],[844,390],[820,1180],[1180,820],[1440,900]])for(const reducedMotion of ['reduce','no-preference'])for(const javaScriptEnabled of [true,false])for(const colorScheme of ['light','dark']){
 const context=await browser.newContext({viewport:{width,height},reducedMotion,javaScriptEnabled,colorScheme});context.setDefaultTimeout(5000);context.setDefaultNavigationTimeout(10000);const outside=[];
 try{await context.route('**/*',async route=>{const u=new URL(route.request().url());if(u.origin!=='https://look.test'){outside.push(u.href);return route.fulfill({status:404,body:''});}if(docs.has(u.pathname))return route.fulfill({contentType:'text/html',body:docs.get(u.pathname)});if(u.pathname.startsWith('/media/'))return route.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><rect width="120" height="80" fill="teal"/></svg>'});let bytes;try{bytes=readFileSync(new URL('../../../public'+u.pathname,import.meta.url));}catch{return route.fulfill({status:404,body:''});}return route.fulfill({contentType:u.pathname.endsWith('.ttf')?'font/ttf':'font/woff2',body:bytes});});
 const page=await context.newPage();for(const path of docs.keys()){
 await page.goto('https://look.test'+path,{waitUntil:'load'});await page.evaluate(()=>document.fonts.ready);
 const measured=await page.evaluate(()=>{const header=document.querySelector('header'),name=header.querySelector('.s-name'),nav=header.querySelector('.s-nav'),a=name.getBoundingClientRect(),b=nav.getBoundingClientRect();return {bg:getComputedStyle(document.body).backgroundColor,font:getComputedStyle(document.body).fontFamily,overflow:document.documentElement.scrollWidth>innerWidth,transform:getComputedStyle(name).textTransform,weight:getComputedStyle(name).fontWeight,size:getComputedStyle(name).fontSize,nameFont:getComputedStyle(name).fontFamily,below:b.top>=a.bottom-.5,left:a.right<=b.left+.5,center:Math.abs(a.x+a.width/2-innerWidth/2)<3,fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family.replace(/["']/g,''))};});
 assert.equal(measured.bg,'rgb(255, 249, 239)',path);assert.match(measured.font,/Ubuntu/);assert.equal(measured.transform,'none');assert.equal(measured.weight,'700');assert.equal(measured.size,'16px');assert.match(measured.nameFont,/Montserrat/);assert.equal(measured.overflow,false,path);assert.ok(center&&width!==390?measured.below&&measured.center:measured.left,path);for(const f of ['Ubuntu','Montserrat','Jost'])assert.ok(measured.fonts.includes(f),f);
 assert.equal(await page.locator('style[data-site-look="own"]').count(),1);if(width===390){const menu=page.locator('header details.menu');await menu.locator('summary').click();assert.ok(await menu.getAttribute('open')!==null);await menu.locator('summary').click();}
 if(['/work/studies','/work/studies/all'].includes(path)){const toggle=page.locator('header .g-view');const box=await toggle.boundingBox();assert.ok(box.width>=44&&box.height>=44);assert.equal(await toggle.evaluate(e=>!!e.closest('details')),false);assert.ok(await toggle.getAttribute('aria-label'));}
 }
 assert.deepEqual(outside,[]);
 }finally{await context.close();}
 }
 }}finally{await browser.close();}
});
