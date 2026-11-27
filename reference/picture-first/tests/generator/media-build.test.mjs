import {assert,readFile,writeFile,join,rm,setup,tree,buildSite,renderMediaCategory,checkStylesheets,checkOutput,scrollScript,clockScript,pictureFirst} from './media-support.mjs';
import {test} from 'node:test';
import {mediaIndexScript} from '../../src/motion/media-index.ts';
test('Mary full import builds deterministic categories and explicitly skips undrawn views', async () => {
const f=await setup();
try{
  const again=join(f.root,'again');assert.deepEqual(await buildSite(f.repo,f.slug,f.store,again),f.result);assert.deepEqual(await tree(again),await tree(f.out));
  assert.deepEqual(await checkStylesheets(new URL('../../', import.meta.url).pathname),[]);
  const files=await tree(f.out),built=f.pages;
  const route=p=>p.path.replace(/^\//,'').replace(/\/$/,'')+(p.path==='/'?'index.html':'/index.html');
  assert.deepEqual(Object.keys(files).filter(n=>n.endsWith('.html')).sort(),built.map(route).sort());
  const selected=new Set();
  for(const p of built){
    const html=await readFile(join(f.out,route(p)),'utf8');const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)].map(m=>m[1]);assert.deepEqual(scripts,[p.template==='Home'?clockScript():p.view==='index'?mediaIndexScript():scrollScript()]);assert.doesNotMatch(html,/<script\b[^>]*\bsrc=/i);
    await checkOutput(html,p.file,async()=>{throw Error('unexpected linked resource');},{allowExternalLinks:p.template==='Content'});
    const images=p.view==='contact'?[f.library.images.find(i=>i.id===p.content.image)]:p.view==='story'?p.content.sections.map(s=>f.library.images.find(i=>i.id===s.image)):p.template==='Home'?p.content.featuredPieces.map(id=>f.library.images.find(i=>i.id===id)):p.view==='index'?p.content.categories.map(c=>f.library.images.find(i=>i.id===c.image)):f.library.images.filter(i=>i.piece&&i.category===p.content.category);
    for(const i of images){selected.add(i.original);assert.ok(html.includes('/media/'+i.original));}
    if(p.template==='Media'){
      assert.ok(html.includes(pictureFirst.sharedHeader(f.site,p.path)));assert.ok(html.includes(pictureFirst.sharedFooter(f.site)));
      assert.equal([...html.matchAll(/class=["']g-track(?: c-track)?["']/g)].length,p.view==='index'?0:images.length);
    }
  }
  assert.deepEqual(Object.keys(files).filter(n=>n.startsWith('media/')).sort(),[...selected].map(n=>'media/'+n).sort());
  for(const n of selected)assert.deepEqual(await readFile(join(f.out,'media',n)),await readFile(join(f.store,f.slug,'originals',n)));
  // Undrawn pages need no originals or documents copied to the generated site.
  for(const i of f.library.images)if(!selected.has(i.original))await rm(join(f.store,f.slug,'originals',i.original));
  const limited=join(f.root,'unused-missing');await buildSite(f.repo,f.slug,f.store,limited);assert.deepEqual(await tree(limited),files);
  // Invalid known skipped content and unknown names are errors, not successful skips.
  const about=f.pages.find(p=>p.view==='story');const saved=await readFile(about.file,'utf8');
  try{const bad=JSON.parse(saved);delete bad.content.title;await writeFile(about.file,JSON.stringify(bad));await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad-slot')),e=>e.message.includes(about.file)&&e.message.includes('content.title'));bad.template='Unknown';await writeFile(about.file,JSON.stringify(bad));await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad-template')),/template/i);}finally{await writeFile(about.file,saved);}
  for (const page of f.pages.filter(p=>p.template==='Content'||p.view==='index')) {
    const saved=await readFile(page.file,'utf8');
    try {
      const bad=JSON.parse(saved);bad.content.image='missing-library-id';
      await writeFile(page.file,JSON.stringify(bad));
      await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad-reference')),e=>e.message.includes(page.file)&&e.message.includes('content.image'));
      bad.view='unknown';await writeFile(page.file,JSON.stringify(bad));
      await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad-view')),e=>e.message.includes(page.file)&&/view/.test(e.message));
    } finally { await writeFile(page.file,saved); }
  }
  const cat=f.categories[0],library=structuredClone(f.library);library.images.reverse();
  const target=library.images.filter(i=>i.piece&&i.category===cat.content.category);assert.ok(target.length>1);
  target[0].piece.size='20 by 30';target[0].piece.price='$500';target[0].title='A <script>bad()</script> & picture';
  const content={...cat.content,title:'Work <one>',intro:'An intro & more'};const before=structuredClone({library,content});const seen=[],asks=[];
  const html=await renderMediaCategory(f.site,library,content,i=>{seen.push(i.id);return '/media/'+i.original;},i=>{asks.push(i.id);return '/contact?piece='+encodeURIComponent(i.id);},cat.path);
  assert.deepEqual(seen,target.map(i=>i.id));assert.deepEqual(asks,target.map(i=>i.id));assert.deepEqual({library,content},before);
  assert.ok(html.includes('20 by 30')&&html.includes('$500')&&html.includes('Work &lt;one&gt;')&&html.includes('An intro &amp; more'));assert.ok(html.includes('&lt;script&gt;'));assert.ok(!html.includes('<script>bad()'));
  const imageUrl=i=>'/media/'+i.original,askUrl=i=>'/contact?piece='+encodeURIComponent(i.id);
  const empty=await renderMediaCategory(f.site,library,{title:'Empty',category:'empty'},imageUrl,askUrl);assert.doesNotMatch(empty,/class=["']g-track["']/);
  for(const [field,value] of [['width',0],['height',-1],['alt',''],['title','']]){const lib=structuredClone(library);lib.images.find(i=>i.id===target[0].id)[field]=value;await assert.rejects(()=>renderMediaCategory(f.site,lib,content,imageUrl,askUrl),new RegExp(field+'|image|piece','i'));}
  for(const field of ['size','price','medium']){const lib=structuredClone(library);lib.images.find(i=>i.id===target[0].id).piece[field]='';await assert.rejects(()=>renderMediaCategory(f.site,lib,content,imageUrl,askUrl),new RegExp(field+'|piece','i'));}
  await assert.rejects(()=>renderMediaCategory(f.site,library,{...content,category:''},imageUrl,askUrl),/category/i);
  await assert.rejects(()=>renderMediaCategory(f.site,library,content,()=>'',askUrl),/url|image/i);
  await assert.rejects(()=>renderMediaCategory(f.site,library,content,imageUrl,()=>{throw Error('ask-sentinel');}),/ask-sentinel/);
  const spec=await readFile(new URL('../../src/templates/templates.md', import.meta.url),'utf8');const block=spec.split('### TPL-MED-2\n')[1]?.split('\n### ')[0];assert.ok(block);assert.match(block,/Status: Current/);assert.match(block,/Gap:/);assert.match(block,/renderMediaCategory/);assert.match(block,/tests\/(templates|generator)\//);
  console.log('Category renderer, full imported partial build, skipped list, validation and deterministic media passed.');
}finally{await f.close();}
});
