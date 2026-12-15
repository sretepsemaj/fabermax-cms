import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
import {lookFixture,lookPaths} from '../../designs/picture-first/look-fixture.mjs';
export const front=resolve(process.env.LOOK_TEST_ROOT,'frontend'),temp=process.env.LOOK_TEST_ROOT;
export const paths=lookPaths;
export function fixture(){const input=lookFixture();input.site.seo_defaults={title:'quiet studio',description:'Synthetic studies.'};input.footer={show_site_name:true};return input;}
export const palette=fixture().site.theme.colors.palette,fonts=fixture().site.theme.fonts;
export function catalogue(){return JSON.parse(readFileSync(resolve(front,'src/designs/picture-first/fonts.json'),'utf8'));}
export function run(argv,cwd=front,timeout=120000){const result=spawnSync(argv[0],argv.slice(1),{cwd,env:process.env,encoding:'utf8',timeout,maxBuffer:16*1024*1024});process.stdout.write(result.stdout||'');process.stderr.write(result.stderr||'');assert.ifError(result.error);assert.equal(result.status,0);}
export async function bounded(promise,label='operation',ms=15000){let timer;try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error(label+' timed out')),ms);})]);}finally{clearTimeout(timer);}}
