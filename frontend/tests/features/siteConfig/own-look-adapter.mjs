import assert from 'node:assert/strict';
import {resolve,dirname} from 'node:path';
import {createServer} from 'vite';
import {front,temp,paths,bounded} from './own-look-support.mjs';
export async function adapterDocuments(data){
 globalThis.__fasLook37=data;let headerLoads=0;globalThis.__fasHeader37=()=>{headerLoads++;return data.header;};
 const modules=new Map([
 [resolve(front,'src/features/pages/public/api'),'export const getCmsPages=async()=>globalThis.__fasLook37.pages;'],
 [resolve(front,'src/features/media/public/api'),'export const getAllMedia=async()=>globalThis.__fasLook37.media;'],
 [resolve(front,'src/features/footer/public/api'),'export const getFooterSettings=async()=>globalThis.__fasLook37.footer;'],
 [resolve(front,'src/features/headerNav/public/api'),'export const getHeaderNavSettings=async()=>globalThis.__fasHeader37(); export const getDefaultHeaderNavSettings=()=>globalThis.__fasLook37.header;'],
 [resolve(front,'src/lib/ssr'),"export const getSsrApiBaseUrl=()=> 'https://api.invalid/api'; export const forwardCookieHeaders=()=>({});"],
 [resolve(front,'src/lib/publicPath'),'export const fromSitePath=p=>p;export const withBasePath=p=>p;export const withoutBasePath=p=>p;'],
 [resolve(front,'src/features/pages/public/pictureFirstCopies'),'export const pictureFirstCopies=()=>({save(){},async read(){return null}});export function copyFailure(...args){throw Error("Unexpected drawing recovery: "+args.map(String).join(" "))}'],
 ]);
 const vite=await bounded(createServer({root:front,configFile:false,envFile:false,cacheDir:resolve(temp,'public-vite'),logLevel:'error',server:{middlewareMode:true,watch:null,hmr:false,ws:false},plugins:[{name:'look-offline-boundaries',enforce:'pre',resolveId(id,importer){if(importer&&id.startsWith('.')){const p=resolve(dirname(importer.split('?')[0]),id).replace(/\.ts$/,'');if(modules.has(p))return '\0look:'+p;}},load(id){if(id.startsWith('\0look:'))return modules.get(id.slice(6));}}]}),'public Vite');
 try{const {pictureFirstResponse}=await bounded(vite.ssrLoadModule(resolve(front,'src/features/pages/public/pictureFirst.ts')),'public adapter');const docs=new Map();for(const path of paths){const url=new URL('https://look.test'+path);const Astro={locals:{},isPrerendered:false,url,request:new Request(url),site:undefined};const result=await bounded(pictureFirstResponse(Astro,data.site,path),'live response');assert.ok(result);assert.equal(result.status,200,path);docs.set(path,await bounded(result.text(),'response body'));}
 const url=new URL('https://look.test/admin/preview/pages/3');const preview=await bounded(pictureFirstResponse({locals:{},isPrerendered:false,url,request:new Request(url)},data.site,'/work/studies'),'preview');assert.ok(preview);const html=await bounded(preview.text(),'preview body');assert.match(html,/data-site-look="own"/);assert.equal(html.match(/<style[^>]*data-site-look="own"[^>]*>[^]*?<\/style>/)?.[0],docs.get('/work/studies').match(/<style[^>]*data-site-look="own"[^>]*>[^]*?<\/style>/)?.[0]);assert.ok(headerLoads>0,'actual public adapter loads header settings');return docs;
 }finally{await bounded(vite.close(),'public Vite close');delete globalThis.__fasLook37;delete globalThis.__fasHeader37;}
}
