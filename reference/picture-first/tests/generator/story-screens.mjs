import {assert,setup,forEachScreen,screenFor,scrollFrame} from './media-support.mjs';
async function bounded(p,label,ms=8000){let timer;try{return await Promise.race([p,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error(`${label} timed out after ${ms}ms`)),ms);})]);}finally{clearTimeout(timer);}}
const f=await bounded(setup(),'import and build',60000);
f.story=f.pages.find(p=>p.view==='story');
const dom=(p,fn,arg)=>bounded(p.evaluate(fn,arg),'DOM read',5000);
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function until(read,ok,label,ms=5000){const end=Date.now()+ms;while(true){const left=end-Date.now();assert.ok(left>0,label+' timed out');const v=await bounded(read(),label,Math.min(2000,left));if(ok(v))return v;await pause(30);}}
const goto=p=>bounded(p.goto(f.origin+'/about/',{waitUntil:'load',timeout:15000}),'About navigation',16000);
const words=s=>s.replace(/\s+/g,' ').trim();
async function inspect(page,size,motion,active){
  await goto(page);
  const source=f.story.content;
  const head=await dom(page,()=>({title:document.querySelector('.s-title h1')?.textContent,header:document.querySelectorAll('.s-head').length,footer:document.querySelectorAll('.s-foot').length,count:document.querySelectorAll('.c-scenes > .g-track.c-track').length}));
  assert.equal(head.title,source.title);assert.equal(head.header,1);assert.equal(head.footer,1);assert.equal(head.count,4);
  for(let n=0;n<source.sections.length;n++){
    await dom(page,n=>{const e=document.querySelectorAll('.c-scenes .c-track')[n],r=e.getBoundingClientRect();scrollTo(0,scrollY+r.top+Math.max(0,r.height-innerHeight)/2);},n);
    if(active)await until(()=>dom(page,n=>{const e=document.querySelectorAll('.c-track')[n];return ['.g-photo','.g-words'].every(k=>+getComputedStyle(e.querySelector(k)).opacity>.99);},n),Boolean,'scene shown');
    const state=await dom(page,n=>{const e=document.querySelectorAll('.c-track')[n],img=e.querySelector('img'),w=e.querySelector('.g-words'),photo=e.querySelector('.g-photo');const box=x=>{const r=x.getBoundingClientRect();return {x:r.x,right:r.right,y:r.y,bottom:r.bottom,width:r.width,height:r.height};};return {image:box(img),words:box(w),track:box(e),heading:w.querySelector('h2')?.textContent,body:w.querySelector('.c-body')?.textContent,eyebrow:w.querySelector('.g-eyebrow')?.textContent,width:img.getAttribute('width'),height:img.getAttribute('height'),src:img.getAttribute('src'),loaded:img.complete&&img.naturalWidth>0,fit:getComputedStyle(img).objectFit,parts:[photo,w].map(x=>[+getComputedStyle(x).opacity,getComputedStyle(x).transform]),overflow:document.documentElement.scrollWidth};},n);
    const s=source.sections[n],image=f.library.images.find(i=>i.id===s.image);assert.equal(state.heading,s.heading);assert.equal(words(state.body),words(s.body));assert.ok(state.eyebrow.trim());assert.equal(state.width,String(image.width));assert.equal(state.height,String(image.height));assert.equal(state.src,'/media/'+image.original);assert.ok(state.loaded);assert.equal(state.fit,'contain');assert.ok(state.overflow<=size.width+1);
    for(const r of [state.image,state.words])assert.ok(r.width>0&&r.height>0&&r.x>=-1&&r.right<=size.width+1&&r.y>=state.track.y-2&&r.bottom<=state.track.bottom+2,'scene content clipped or outside its track');
    for(const [opacity,transform] of state.parts){assert.ok(opacity>.99);if(motion==='reduce'||!active)assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(transform));}
    const layout=screenFor(size.width,size.height);if(['phone','tablet'].includes(layout))assert.ok(state.image.bottom<=state.words.y+2);else if(n%2===0)assert.ok(state.image.right<=state.words.x+2,'odd picture left');else assert.ok(state.words.right<=state.image.x+2,'even picture right');
  }
  const text=await dom(page,()=>[...document.querySelectorAll('.c-text-sections > .c-text-section')].map(e=>({kind:e.dataset.kind,curved:!!e.closest('.g-track'),opacity:+getComputedStyle(e).opacity,transform:getComputedStyle(e).transform,body:e.querySelector('.c-text-body')?.textContent,answers:[...e.querySelectorAll('.c-answer')].map(a=>({text:a.textContent,rendered:a.innerText,white:getComputedStyle(a).whiteSpace})),links:[...e.querySelectorAll('a')].map(a=>({label:a.textContent,href:a.getAttribute('href')}))})));
  assert.deepEqual(text.map(s=>s.kind),source.textSections.map(s=>s.kind));
  for(const [i,t] of text.entries()){const s=source.textSections[i];assert.equal(t.curved,false);assert.equal(t.opacity,1);assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(t.transform));if(s.kind==='text')assert.equal(words(t.body),words(s.body));if(s.kind==='questions'){assert.equal(t.answers.length,s.questions.length);for(const [j,a] of t.answers.entries()){assert.equal(words(a.text),words(s.questions[j].answer));if(s.questions[j].answer.includes('\n\n'))assert.ok(/\n\s*\n/.test(a.rendered),'paragraph breaks collapsed');}}if(s.kind==='links'){assert.equal(t.links.length,s.links.length);for(const [j,l] of t.links.entries()){assert.equal(l.label,s.links[j].label);const doc=f.library.documents.find(d=>d.id===s.links[j].document);assert.equal(l.href,'/documents/'+doc.original);}}}
  // Scroll every plain block into view; no RAF or driver promise in disabled contexts.
  for(let i=0;i<text.length;i++){await dom(page,i=>document.querySelectorAll('.c-text-section')[i].scrollIntoView({block:'start'}),i);const v=await dom(page,i=>{const e=document.querySelectorAll('.c-text-section')[i],r=e.getBoundingClientRect();return {x:r.x,right:r.right,height:r.height,overflow:document.documentElement.scrollWidth,opacity:+getComputedStyle(e).opacity};},i);assert.ok(v.x>=-1&&v.right<=size.width+1&&v.height>0&&v.overflow<=size.width+1);assert.equal(v.opacity,1);}
  await dom(page,()=>scrollTo(0,document.documentElement.scrollHeight));const footer=await dom(page,()=>{const r=document.querySelector('.s-foot').getBoundingClientRect();return {top:r.top,bottom:r.bottom,overflow:document.documentElement.scrollWidth};});assert.ok(footer.top>=-1&&footer.bottom<=size.height+1&&footer.overflow<=size.width+1);
}
function watch(page){const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));return ()=>{assert.deepEqual(errors,[]);assert.ok(requests.every(u=>u.startsWith(f.origin+'/')),'external resource request');};}
try{
  let cases=0;await bounded(forEachScreen('about:blank',async(page,{size,motion})=>{
    cases++;page.setDefaultTimeout(5000);const done=watch(page);await inspect(page,size,motion,true);
    if(motion==='no-preference'){
      await dom(page,()=>{const e=document.querySelector('.c-track'),r=e.getBoundingClientRect();scrollTo(0,scrollY+r.top+(r.height-innerHeight)*.14);});
      await until(()=>dom(page,()=>{const e=document.querySelector('.c-track'),r=e.getBoundingClientRect();return {p:Math.max(0,Math.min(1,-r.top/(r.height-innerHeight))),pic:+getComputedStyle(e.querySelector('.g-photo')).opacity,words:+getComputedStyle(e.querySelector('.g-words')).opacity,plain:[...document.querySelectorAll('.c-text-section')].every(x=>+getComputedStyle(x).opacity===1)};}),v=>{const expected=scrollFrame(v.p);return Math.abs(v.pic-expected.pic)<.003&&Math.abs(v.words-expected.words)<.003&&v.plain;},'story uses existing curve only on pictures');
    }
    const context=await bounded(page.context().browser().newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:motion}),'disabled context',10000);
    try{const plain=await bounded(context.newPage(),'disabled page',10000);const checked=watch(plain);await inspect(plain,size,motion,false);checked();}finally{await bounded(context.close(),'disabled cleanup',10000);}
    done();
  }),'screen matrix',260000);assert.equal(cases,10);console.log('Real About page passed alternating layouts, plain text, paragraphs and all screen/motion/no-JS cases.');
}finally{await bounded(f.close(),'cleanup',10000);}
