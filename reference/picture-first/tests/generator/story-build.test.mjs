import { test } from 'node:test';
import { createHash } from 'node:crypto';
async function bounded(p,label,ms=10000){let timer;try{return await Promise.race([p,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error(`${label} timed out`)),ms);})]);}finally{clearTimeout(timer);}}
import { symlink } from 'node:fs/promises';
import { assert, setup, tree, join, readFile, writeFile, rm, buildSite } from './media-support.mjs';
import { renderContentStory } from '../../src/templates/content/index.ts';
import { renderHome } from '../../src/templates/home/index.ts';
import { renderMediaCategory, renderMediaIndex } from '../../src/templates/media/index.ts';
import { checkOutput } from '../../src/generator/check-output.ts';

test('stories, linked documents, compatibility and nested validation', {timeout:120000}, async () => {
  const f = await bounded(setup(),'fixture setup',60000);
  try {
    assert.equal(createHash('sha256').update(await readFile(new URL('../../src/skins/picture-first/base.css',import.meta.url))).digest('hex'),'5cba356c5c059f112b190a678306dc0f2ece4bae8d8b4fba1c865ff583c0b590','independent shared CSS baseline');
    const image = i => '/media/'+i.original, document = d => '/documents/'+d.original;
    const story = f.pages.find(p=>p.view==='story');
    const html = await readFile(join(f.out,story.path,'index.html'),'utf8');
    assert.equal((html.match(/class="g-track c-track"/g)||[]).length,4);
    assert.equal(Object.keys(await tree(f.out)).filter(p=>p.endsWith('.html')).length,8);
    assert.deepEqual(f.result.skipped.map(p=>p.view),[]);
    assert.equal(f.library.documents.length,8);
    assert.deepEqual(Object.keys(await tree(f.out)).filter(p=>p.startsWith('documents/')).sort(),f.library.documents.map(d=>'documents/'+d.original).sort());
    for(const d of f.library.documents) assert.deepEqual(await readFile(join(f.out,'documents',d.original)),await readFile(join(f.store,f.slug,'originals',d.original)));
    for(const p of f.pages.filter(p=>p.template==='Home'||p.template==='Media')) {
      const expected=p.template==='Home'?await renderHome(f.site,f.library,p.content,image):p.view==='index'?await renderMediaIndex(f.site,f.library,p.content,image,p.path):await renderMediaCategory(f.site,f.library,p.content,image,i=>'/contact?piece='+encodeURIComponent(i.id),p.path);
      assert.equal(await readFile(join(f.out,p.path,'index.html'),'utf8'),expected);
    }
    const second=join(f.root,'second'); await buildSite(f.repo,f.slug,f.store,second); assert.deepEqual(await tree(second),await tree(f.out));
    const c=structuredClone(story.content); c.sections=c.sections.slice(0,3); delete c.intro;
    c.sections[0].body='First <script>bad()</script>\n\nSecond & paragraph';
    c.textSections=[{kind:'text',body:'One\n\nTwo'},{kind:'questions',questions:[{question:'Why?',answer:'One\n\nTwo'}]},{kind:'links',title:'Links',links:[{label:'Site',path:'/pastels/'},{label:'Web',address:'https://example.test/'},{label:'Email',address:'mailto:a@example.test'},{label:'Phone',address:'tel:+123'},{label:'PDF',document:f.library.documents[0].id}]}];
    const before=structuredClone(c), calls=[];
    const result=await renderContentStory(f.site,f.library,c,image,d=>{calls.push(d.id);return document(d);});
    assert.deepEqual(c,before); assert.deepEqual(calls,[f.library.documents[0].id]); assert.ok(result.includes('&lt;script&gt;')); assert.ok(result.includes('One\n\nTwo'));
    const render=(content,lib=f.library)=>renderContentStory(f.site,lib,content,image,document);
    for(const change of [x=>x.sections=[],x=>x.sections[0].number=Infinity,x=>x.sections[0].eyebrow=' ',x=>x.sections[0].body='',x=>x.sections[0].image='missing',x=>x.textSections=[{kind:'wrong'}],x=>x.textSections=[{kind:'questions',questions:[{question:'?',answer:3}]}],x=>x.sections[0].link={label:'Bad',path:'/ok',address:'https://example.test'},x=>x.sections[0].link={label:'Bad',document:'missing-id'}]) { const bad=structuredClone(c);change(bad);await assert.rejects(()=>render(bad)); }
    for(const address of ['javascript:bad()','data:text/plain,no','file:///x','//example.test','https:\\evil','java\nscript:bad()']) {const bad=structuredClone(c);bad.sections[0].link={label:'No',address};await assert.rejects(()=>render(bad));}
    for(const key of ['width','height','alt']) {const lib=structuredClone(f.library);lib.images.find(i=>i.id===c.sections[0].image)[key]=key==='alt'?'':0;await assert.rejects(()=>render(c,lib));}
    await assert.rejects(()=>renderContentStory(f.site,f.library,c,()=>'',document));
    await assert.rejects(()=>renderContentStory(f.site,f.library,c,image,()=>''));
    await assert.rejects(()=>renderContentStory(f.site,f.library,c,image,()=>{throw Error('sentinel');}),/sentinel/);
    await checkOutput('<a href="https://example.test/">Web</a>','story',async()=>'',{allowExternalLinks:true});
    for(const h of ['<a href="javascript:bad()">Bad</a>','<img width="1" height="1" src="https://example.test/x">','<style>x{background:url(https://example.test/x)}</style>']) await assert.rejects(()=>checkOutput(h,'story',async()=>'',{allowExternalLinks:true}));
    const d=f.library.documents[0], original=join(f.store,f.slug,'originals',d.original), bytes=await readFile(original);
    const fails=()=>assert.rejects(()=>buildSite(f.repo,f.slug,f.store,join(f.root,'bad-doc')),e=>e.message.includes(story.file)&&e.message.includes(d.id));
    const libraryFile=join(f.folder,'library.json'), savedLibrary=await readFile(libraryFile,'utf8');
    try { const lib=JSON.parse(savedLibrary);lib.documents=lib.documents.filter(doc=>doc.id!==d.id);await writeFile(libraryFile,JSON.stringify(lib));await fails(); } finally {await writeFile(libraryFile,savedLibrary);}
    const savedStory=await readFile(story.file,'utf8');
    try {
      const lib=JSON.parse(savedLibrary);lib.documents.push({id:'unlinked',title:'Not selected',original:'f'.repeat(64)+'.pdf'});await writeFile(libraryFile,JSON.stringify(lib));
      const p=JSON.parse(savedStory);p.content.sections[0].link={label:'Repeated PDF',document:d.id};await writeFile(story.file,JSON.stringify(p));
      const out=join(f.root,'repeated');await buildSite(f.repo,f.slug,f.store,out);
      assert.equal(Object.keys(await tree(out)).filter(p=>p.startsWith('documents/')).length,8);
      assert.ok((await readFile(join(out,'about/index.html'),'utf8')).includes('Repeated PDF'));
      const redirected=join(f.root,'redirected');await import('node:fs/promises').then(fs=>fs.mkdir(redirected));await symlink(join(f.root,'repeated','documents'),join(redirected,'documents'));
      await assert.rejects(()=>buildSite(f.repo,f.slug,f.store,redirected),e=>e.message.includes(story.file)&&/document|symlink/.test(e.message));
    } finally {await writeFile(libraryFile,savedLibrary);await writeFile(story.file,savedStory);}
    await rm(original);
    try { await fails();const other=join(f.root,'other.pdf');await writeFile(other,bytes);await symlink(other,original);await fails(); } finally {await rm(original,{force:true});await writeFile(original,bytes);}
  } finally { await bounded(f.close(),'fixture cleanup'); }
});
