import assert from 'node:assert/strict';
const load=p=>import(new URL('../../'+p,import.meta.url).href);
export const {renderMediaIndex}=await load('src/templates/media/index.ts');
assert.equal(typeof renderMediaIndex,'function','Media index renderer must exist');
export const {mediaIndexScript}=await load('src/motion/media-index.ts');
export const {sampleCurve,PICTURE_FIRST_CURVE}=await load('src/motion/curve.ts');
const support=await load('tests/generator/media-support.mjs');
export const {readFile,writeFile,readdir,join,tree,buildSite,checkOutput,checkStylesheets,forEachScreen,screenFor,pictureFirst}=support;
export {assert};
export async function bounded(promise,label,ms=8000){let timer;try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error(`${label} timed out after ${ms}ms`)),ms);})]);}finally{clearTimeout(timer);}}
export async function setup(){
  const f=await bounded(support.setup(),'Mary import/build setup',60000);
  try{
    assert.equal(f.pages.length,8);assert.equal(f.result.skipped.length,0);assert.ok(f.result.skipped.every(p=>p.template==='Content'));
    const index=f.pages.find(p=>p.template==='Media'&&p.view==='index');assert.equal(index.path,'/pastels');assert.equal(index.content.categories.length,4);
    assert.equal(Object.keys(await tree(f.out)).filter(p=>p.endsWith('.html')).length,8);
    const cover=f.library.images.find(i=>!i.piece);assert.ok(cover,'non-piece cover needed');
    const outer={template:'Media',view:'index',path:'/collections',content:{title:'Collections',categories:[{name:'Pastels',path:'/pastels',image:cover.id}]}};
    await writeFile(join(f.folder,'pages','outer-index.json'),JSON.stringify(outer));
    const result=await buildSite(f.repo,f.slug,f.store,f.out);assert.deepEqual(result.skipped,f.result.skipped);
    return {...f,index,outer,cover};
  }catch(e){await bounded(f.close(),'fixture cleanup',10000);throw e;}
}
