import assert from 'node:assert/strict';
import { cp, mkdtemp, mkdir, writeFile, readFile, readdir, rm } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { createHash } from 'node:crypto';
import { deflateSync } from 'node:zlib';
export { assert, join, readFile, writeFile, mkdir, rm };
export const project = new URL('../../', import.meta.url).pathname;
export const siteId = 'demo-site';
export async function entry(root = project) {
  const mod = await import(join(root, 'src/generator/index.ts'));
  assert.equal(typeof mod.buildSite, 'function', 'generator exports buildSite');
  return mod.buildSite;
}
export async function json(file, value) { await mkdir(dirname(file), {recursive:true}); await writeFile(file, JSON.stringify(value, null, 2)); }
function crc32(bytes) { let c = 0xffffffff; for (const b of bytes) { c ^= b; for (let n=0;n<8;n++) c = (c>>>1) ^ ((c&1) ? 0xedb88320 : 0); } return (c ^ 0xffffffff) >>> 0; }
function chunk(type, data) { const tag = Buffer.from(type); const head = Buffer.alloc(4); head.writeUInt32BE(data.length); const tail = Buffer.alloc(4); tail.writeUInt32BE(crc32(Buffer.concat([tag,data]))); return Buffer.concat([head,tag,data,tail]); }
function png(seed) {
  const width=32, height=24; const header=Buffer.alloc(13); header.writeUInt32BE(width); header.writeUInt32BE(height,4); header[8]=8; header[9]=2;
  const pixels=Buffer.alloc(height*(1+width*3)); for(let y=0;y<height;y++) for(let x=0;x<width;x++) {const at=y*(1+width*3)+1+x*3; pixels[at]=(x*7+seed*30)%256; pixels[at+1]=(y*9+seed*20)%256; pixels[at+2]=80+seed*20;}
  return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',header),chunk('IDAT',deflateSync(pixels)),chunk('IEND',Buffer.alloc(0))]);
}
export async function fixture(parent) {
  const dir=await mkdtemp(join(parent ?? tmpdir(),'cms17-'));
  const root=join(dir,'repo'), media=join(dir,'store'), folder=join(root,'sites',siteId);
  const site={name:'Studio Test',tagline:'Pictures and places',nav:[{label:'Home',path:'/'},{label:'Gallery',path:'/gallery/home'},{label:'Studio',path:'/gallery/home'}]};
  const bytes=Array.from({length:4},(_,i)=>png(i));
  const images=bytes.map((b,i)=>({id:`piece-${i}`,original:createHash('sha256').update(b).digest('hex')+'.png',width:32,height:24,title:`Study ${i+1}`,category:'studies',alt:`Invented landscape ${i+1}`,piece:{medium:'Paint',size:'Small'}}));
  const library={schema:'fabermax_library/1',site:siteId,images};
  const content={featuredPieces:images.slice(0,3).map(i=>i.id),homeLinkLabel:'See the pictures',homeLinkPath:'/gallery/home'};
  const pages=[{template:'Home',path:'/',content},{template:'Home',path:'/gallery/home/',content:{...content,featuredPieces:[images[2].id,images[0].id,images[1].id]}}];
  await cp(new URL('./fixtures/repo', import.meta.url), root, {recursive:true});
  await cp(new URL('./fixtures/store', import.meta.url), media, {recursive:true});
  return {dir,root,media,folder,site,library,content,pages,bytes,images,pageFiles:['index.html','gallery/home/index.html']};
}
export async function tree(folder, prefix='') {
  const result=[];
  for(const d of (await readdir(join(folder,prefix),{withFileTypes:true})).sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0)) {
    const name=prefix ? prefix+'/'+d.name : d.name;
    assert.ok(!d.isSymbolicLink(),'output must contain actual static files, not symlinks');
    if(d.isDirectory()) result.push(...await tree(folder,name)); else result.push(name);
  }
  return result;
}
export async function rejection(fn, patterns) {
  let error; try {await fn();} catch(e) {error=e;}
  assert.ok(error instanceof Error,'build must reject rather than report success');
  for(const pattern of patterns) assert.match(error.message,pattern);
}
