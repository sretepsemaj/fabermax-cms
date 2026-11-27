import { assert, join, readFile, writeFile, mkdir, rm, project, entry, fixture, json, tree, rejection, siteId } from './support.mjs';
import { symlink } from 'node:fs/promises';
import { gzipSync } from 'node:zlib';
const buildSite=await entry();
const f=await fixture();
try {
  const a=join(f.dir,'out-a'), b=join(f.dir,'out-b');
  await buildSite(f.root,siteId,f.media,a); await buildSite(f.root,siteId,f.media,b);
  const files=await tree(a); assert.deepEqual(files,await tree(b),'GEN-BLD-2 file set');
  assert.deepEqual(files.filter(x=>x.endsWith('.html')).sort(),f.pageFiles.slice().sort(),'GEN-BLD-1 every page and nested route');
  for(const file of files) assert.deepEqual(await readFile(join(a,file)),await readFile(join(b,file)),`GEN-BLD-2 ${file}`);
  assert.deepEqual(files.filter(x=>x.startsWith('media/')).sort(),f.images.slice(0,3).map(i=>'media/'+i.original).sort());
  for(let i=0;i<3;i++) assert.deepEqual(await readFile(join(a,'media',f.images[i].original)),f.bytes[i],'unchanged original bytes');
  const { renderHome }=await import(new URL('../../src/templates/home/index.ts', import.meta.url));
  const { clockScript }=await import('/work/src/motion/clock.ts');
  for(let i=0;i<f.pageFiles.length;i++) {
    const html=await readFile(join(a,f.pageFiles[i]),'utf8');
    assert.match(html,/<!doctype html>/i); assert.match(html,/<title>Studio Test<\/title>/);
    for(const image of f.images.slice(0,3)) assert.ok(html.includes('/media/'+image.original),'all Home slide URLs are local');
    const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script\s*>/gi)].map(m=>m[1]);
    const styles=[...html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style\s*>/gi)].map(m=>m[1]);
    assert.deepEqual(scripts,[clockScript()],'only the existing motion script is shipped');
    const expected=await renderHome(f.site,f.library,f.pages[i].content,img=>'/media/'+img.original);
    assert.deepEqual(styles,[...expected.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style\s*>/gi)].map(m=>m[1]),'actual Home skin CSS');
    assert.ok(scripts.reduce((n,s)=>n+gzipSync(s).length,0)<=4096);
    assert.ok(styles.reduce((n,s)=>n+gzipSync(s).length,0)<=16384);
    const imgs=[...html.matchAll(/<img\b[^>]*>/gi)]; assert.ok(imgs.length);
    for(const [tag] of imgs) {assert.match(tag,/\bwidth=["']32["']/); assert.match(tag,/\bheight=["']24["']/);}
    assert.doesNotMatch(html,/(?:src|href)\s*=\s*["'](?:https?:)?\/\//i);
  }
  // R2-001: neither ancestor nor leaf symlinks may redirect output writes.
  for (const destination of ['media', 'index.html', 'gallery', 'media/'+f.images[0].original]) {
    const out=join(f.dir,'symlink-out-'+destination.replaceAll('/','-'));
    const outside=join(f.dir,'outside-'+destination.replaceAll('/','-'));
    const directory=['media','gallery'].includes(destination);
    if(directory) await mkdir(outside); else await writeFile(outside,'sentinel');
    await mkdir(join(out,...destination.split('/').slice(0,-1)),{recursive:true});
    await symlink(outside,join(out,destination));
    await rejection(()=>buildSite(f.root,siteId,f.media,out),[/output destination/,/symlink/]);
    if(directory) assert.deepEqual(await tree(outside),[],'no outside file created');
    else assert.equal(await readFile(outside,'utf8'),'sentinel','outside file not overwritten');
  }
  let n=0;
  async function bad(setup,patterns) {
    const x=await fixture(f.dir+'/');
    try {await setup(x); await rejection(()=>buildSite(x.root,siteId,x.media,join(x.dir,'bad-'+n++)),patterns);} finally {await rm(x.dir,{recursive:true,force:true});}
  }
  await bad(async x=>{delete x.pages[1].content.homeLinkLabel; await json(join(x.folder,'pages/z-nested.json'),x.pages[1]);},[/z-nested\.json/,/content\.homeLinkLabel/]);
  await bad(async x=>{x.library.images[1].alt=''; await json(join(x.folder,'library.json'),x.library);},[/library\.json/,/images\[1\]\.alt/]);
  await bad(async x=>{x.pages[1].content.featuredPieces[0]='absent'; await json(join(x.folder,'pages/z-nested.json'),x.pages[1]);},[/z-nested\.json/,/featuredPieces\[0\]/]);
  await bad(async x=>{x.pages[1].template='Unknown'; x.pages[1].view='index'; await json(join(x.folder,'pages/z-nested.json'),x.pages[1]);},[/z-nested\.json/,/template/i,/(not supplied|unsupported|not (?:yet )?(?:built|implemented)|unbuilt|unknown|unavailable)/i]);
  await bad(async x=>{x.pages[1].content.featuredPieces=x.pages[1].content.featuredPieces.slice(0,2); await json(join(x.folder,'pages/z-nested.json'),x.pages[1]);},[/z-nested\.json/,/featuredPieces/]);
  await bad(async x=>{x.pages[1].path='/'; await json(join(x.folder,'pages/z-nested.json'),x.pages[1]);},[/path/i,/(duplicate|collision|same|conflict)/i]);
  await bad(async x=>{x.pages[0].path='/gallery/home'; await json(join(x.folder,'pages/a-home.json'),x.pages[0]);},[/(path|output)/i,/(duplicate|collision|same|conflict)/i]);
  await bad(async x=>{
    const name=x.images[1].original; await rm(join(x.media,siteId,'originals',name));
    await mkdir(join(x.media,'other-site','originals'),{recursive:true}); await writeFile(join(x.media,'other-site','originals',name),x.bytes[1]);
  },[/demo-site/,/original|missing|ENOENT/i]);
  await bad(async x=>{
    const name=x.images[1].original, other=join(x.media,'other-site','originals');
    await mkdir(other,{recursive:true}); await writeFile(join(other,name),x.bytes[1]);
    await rm(join(x.media,siteId,'originals',name)); await symlink(join(other,name),join(x.media,siteId,'originals',name));
  },[/demo-site/,/symlink|symbolic|outside|escape|regular|boundary/i]);
  await rejection(()=>buildSite(f.root,'../other-site',f.media,join(f.dir,'unsafe')),[/site|slug/i]);
  const testFiles=await tree(join(project,'tests/generator'));
  assert.ok(testFiles.some(x=>/\.test\.(?:ts|js|mjs)$/.test(x)),'repository generator tests');
  assert.ok(testFiles.some(x=>/\.json$/.test(x)),'invented site fixtures');
  assert.ok(testFiles.some(x=>/\.(?:png|jpg|webp)$/.test(x)),'tiny original fixtures');
  const specs={
    'src/generator/generator.md':['GEN-BLD-1','GEN-BLD-2','GEN-OUT-1','GEN-OUT-3','GEN-OUT-4'],
    'src/screens/screens.md':['SCR-TEST-1'],
    'src/content/content.md':['CNT-SRC-1','CNT-CHK-1'],
    'src/templates/templates.md':['TPL-CON-1']
  };
  for(const [file,ids] of Object.entries(specs)) {
    const text=await readFile(join(project,file),'utf8');
    for(const id of ids) {
      const section=text.split('### '+id+'\n')[1]?.split(/\n###? /)[0]; assert.ok(section,id);
      assert.match(section,/Gap:/,id+' honest gap');
      assert.match(section,/tests\/generator|\.\.\/\.\.\/tests\/generator/,id+' generated evidence');
      assert.doesNotMatch(section,/no generator exists|generator (?:build blocking|enforcement|integration) (?:remains? )?unbuilt/i);
    }
  }
  const gen=await readFile(join(project,'src/generator/generator.md'),'utf8');
  for(const id of ['GEN-OUT-2','GEN-OUT-5']) assert.match(gen.split('### '+id+'\n')[1].split(/\n### /)[0],/Status: Planned/);
  for(const name of ['clause-index.md','code-index.md']) assert.match(await readFile(join(project,name),'utf8'),/buildSite/);
  console.log('GEN-BLD-1 GEN-BLD-2 CNT-SRC-1 CNT-CHK-1 TPL-CON-1: generated builds and diagnostics passed');
} finally { await rm(f.dir,{recursive:true,force:true}); }
