import {assert,setup,bounded,tree,join,readFile,writeFile,buildSite,renderMediaIndex,mediaIndexScript,checkOutput,checkStylesheets,pictureFirst} from './media-index-support.mjs';
const f=await setup();
try{
  const script=mediaIndexScript();assert.equal(typeof script,'string');assert.equal(script,mediaIndexScript());assert.ok(Buffer.byteLength(script)<2000);new Function(script);
  assert.deepEqual(await checkStylesheets(new URL('../../',import.meta.url).pathname),[]);
  const second=join(f.root,'second');const result=await buildSite(f.repo,f.slug,f.store,second);assert.deepEqual(result.skipped,f.result.skipped);assert.deepEqual(await tree(second),await tree(f.out));
  const files=await tree(f.out);assert.equal(Object.keys(files).filter(p=>p.endsWith('.html')).length,9);
  const escape=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
  for(const p of [f.index,f.outer]){
    const html=await readFile(join(f.out,p.path,'index.html'),'utf8');
    assert.ok(html.includes(pictureFirst.sharedHeader(f.site,p.path)));assert.ok(html.includes(pictureFirst.sharedFooter(f.site)));
    assert.ok(html.includes('<h1>'+escape(p.content.title)+'</h1>'));
    const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)].map(m=>m[1]);assert.deepEqual(scripts,[script]);assert.doesNotMatch(html,/<script\b[^>]*\bsrc=/i);
    await checkOutput(html,p.path,async()=>{throw Error('unexpected linked resource');});
    for(const c of p.content.categories){const image=f.library.images.find(i=>i.id===c.image);assert.ok(html.includes('href="'+c.path+'"'));assert.ok(html.includes('/media/'+image.original));}
  }
  assert.deepEqual(await readFile(join(f.out,'media',f.cover.original)),await readFile(join(f.store,f.slug,'originals',f.cover.original)));
  const selected=new Set();for(const p of [...f.pages,f.outer]){if(p.template==='Content'&&p.view==='contact')continue;const images=p.template==='Content'?p.content.sections.map(s=>f.library.images.find(i=>i.id===s.image)):p.template==='Home'?p.content.featuredPieces.map(id=>f.library.images.find(i=>i.id===id)):p.view==='index'?p.content.categories.map(c=>f.library.images.find(i=>i.id===c.image)):f.library.images.filter(i=>i.piece&&i.category===p.content.category);for(const i of images)selected.add(i.original);}
  assert.deepEqual(Object.keys(files).filter(p=>p.startsWith('media/')).sort(),[...selected].map(n=>'media/'+n).sort());
  const content=structuredClone(f.index.content);content.title='Pictures <script>bad()</script>';content.categories.reverse();content.categories[0].name='Name <one> & two';
  const before=structuredClone({content,library:f.library});const calls=[];
  const html=await renderMediaIndex(f.site,f.library,content,i=>{calls.push(i.id);return '/media/'+i.original;},'/pastels');
  assert.deepEqual(calls,content.categories.map(c=>c.image));assert.deepEqual({content,library:f.library},before);assert.ok(html.includes('Pictures &lt;script&gt;'));assert.ok(html.includes('Name &lt;one&gt; &amp; two'));assert.ok(!html.includes('<script>bad()'));
  const url=i=>'/media/'+i.original;
  for(const path of ['https://other.invalid/x','//other.invalid/x','relative','/a/../b','/a//b','/a\\b']){const bad=structuredClone(content);bad.categories[0].path=path;await assert.rejects(()=>renderMediaIndex(f.site,f.library,bad,url),/path|categor/i);}
  for(const patch of [{name:''},{image:'missing-id'},{image:null}]){const bad=structuredClone(content);Object.assign(bad.categories[0],patch);await assert.rejects(()=>renderMediaIndex(f.site,f.library,bad,url),/categor|image|name/i);}
  for(const bad of [null,[],3])await assert.rejects(()=>renderMediaIndex(f.site,f.library,{title:'Bad',categories:[bad]},url),/categor/i);
  for(const [key,value] of [['width',0],['height',1.5],['alt','']]){const lib=structuredClone(f.library);lib.images.find(i=>i.id===content.categories[0].image)[key]=value;await assert.rejects(()=>renderMediaIndex(f.site,lib,content,url),new RegExp(key+'|image','i'));}
  await assert.rejects(()=>renderMediaIndex(f.site,f.library,content,()=>''),/url|image/i);await assert.rejects(()=>renderMediaIndex(f.site,f.library,content,()=>{throw Error('callback-sentinel');}),/callback-sentinel/);
  await renderMediaIndex(f.site,f.library,{title:'Empty',categories:[]},url);
  const saved=await readFile(f.index.file,'utf8');try{const bad=JSON.parse(saved);bad.content.categories[0].image='missing-id';await writeFile(f.index.file,JSON.stringify(bad));await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad')),e=>e.message.includes(f.index.file)&&/categor|image/.test(e.message));}finally{await writeFile(f.index.file,saved);}
  const spec=await readFile(new URL('../../src/templates/templates.md',import.meta.url),'utf8');for(const id of ['TPL-MED-3','TPL-MED-4','TPL-MED-5']){const b=spec.split(`### ${id}\n`)[1]?.split('\n### ')[0];assert.ok(b,id);assert.match(b,/Status: Current/);assert.match(b,/Gap:/);assert.match(b,/tests\/(templates|generator|motion)\//);}
  console.log('Index rendering, nested output, media copies, validation and determinism passed.');
}finally{await bounded(f.close(),'fixture cleanup',10000);}
