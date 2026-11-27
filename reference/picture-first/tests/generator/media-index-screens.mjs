import {assert,setup,bounded,forEachScreen,screenFor,sampleCurve,PICTURE_FIRST_CURVE} from './media-index-support.mjs';
const f=await setup();
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function until(read,predicate,label,ms=5000){const end=Date.now()+ms;while(true){const left=end-Date.now();assert.ok(left>0,label+' timed out');const v=await bounded(read(),label,Math.min(2000,left));if(predicate(v))return v;await pause(Math.min(30,Math.max(1,end-Date.now())));}}
const evalPage=(page,fn,arg)=>bounded(page.evaluate(fn,arg),'DOM evaluation',5000);
const goto=(page,path)=>bounded(page.goto(f.origin+path,{waitUntil:'load',timeout:15000}),'navigation',16000);
function observe(page){const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));return ()=>{assert.deepEqual(errors,[]);assert.ok(requests.every(u=>u.startsWith(f.origin+'/')),'off-site resource request');};}
async function snapshot(page){return evalPage(page,()=>{
  const rect=e=>{const r=e.getBoundingClientRect();return {x:r.x,right:r.right,y:r.y,bottom:r.bottom,width:r.width,height:r.height};};
  const grid=document.querySelector('.m-index');return {title:document.querySelector('.s-title h1')?.textContent,head:document.querySelectorAll('.s-head').length,foot:document.querySelectorAll('.s-foot').length,overflow:document.documentElement.scrollWidth,cols:grid?getComputedStyle(grid).gridTemplateColumns.trim().split(/\s+/).length:0,display:grid?getComputedStyle(grid).display:'',tracks:document.querySelectorAll('.g-track').length,covers:[...document.querySelectorAll('a.m-cover')].map(a=>{const img=a.querySelector('img'),name=a.querySelector('.m-name');return {href:a.getAttribute('href'),label:name?.textContent,opacity:name?+getComputedStyle(name).opacity:-1,transform:name?getComputedStyle(name).transform:'',coverOpacity:+getComputedStyle(a).opacity,imageOpacity:img?+getComputedStyle(img).opacity:-1,alt:img?.alt,width:img?.getAttribute('width'),height:img?.getAttribute('height'),loaded:!!img?.complete&&img.naturalWidth>0,fit:img?getComputedStyle(img).objectFit:'',box:rect(a),img:img?rect(img):null};})};
});}
function validate(s,p,size,visible){assert.equal(s.title,p.content.title);assert.equal(s.head,1);assert.equal(s.foot,1);assert.equal(s.tracks,0);assert.equal(s.display,'grid');assert.equal(s.cols,({phone:1,tablet:2,sideways:2,laptop:3})[screenFor(size.width,size.height)]);assert.ok(s.overflow<=size.width+1);assert.equal(s.covers.length,p.content.categories.length);
  for(const [n,c] of s.covers.entries()){const expected=p.content.categories[n],img=f.library.images.find(i=>i.id===expected.image);assert.equal(c.href,expected.path);assert.equal(c.label,expected.name);assert.equal(c.alt,img.alt);assert.equal(c.width,String(img.width));assert.equal(c.height,String(img.height));assert.ok(c.loaded);assert.equal(c.fit,'contain');assert.ok(c.coverOpacity>.99&&c.imageOpacity>.99);assert.ok(c.box.width>0&&c.box.height>0&&c.box.x>=-1&&c.box.right<=size.width+1);assert.ok(c.img.x>=-1&&c.img.right<=size.width+1);if(visible){assert.ok(c.opacity>.99);assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(c.transform));}}
}
const nameOpacity=(page,n)=>evalPage(page,n=>+getComputedStyle(document.querySelectorAll('.m-name')[n]).opacity,n);
async function scrollCover(page,n,fraction){await evalPage(page,({n,fraction})=>{const b=document.querySelectorAll('.m-cover')[n].getBoundingClientRect();scrollTo(0,scrollY+b.top+b.height/2-innerHeight*fraction);},{n,fraction});}
try{
  let cases=0;
  await bounded(forEachScreen('about:blank',async(page,{size,motion})=>{
    cases++;page.setDefaultTimeout(5000);page.setDefaultNavigationTimeout(15000);const check=observe(page);
    for(const p of [f.index,f.outer]){await goto(page,p.path+'/');validate(await snapshot(page),p,size,motion==='reduce');}
    await goto(page,'/pastels/');
    if(motion==='no-preference'){
      assert.equal(await evalPage(page,()=>matchMedia('(hover: hover)').matches),true);
      await bounded(page.mouse.move(0,0),'move pointer',5000);
      await until(()=>nameOpacity(page,0),o=>o<.02,'hover label starts hidden');
      await bounded(page.locator('.m-cover').first().hover({timeout:5000}),'hover cover',6000);
      await until(()=>nameOpacity(page,0),o=>o>.98,'hover label revealed');
      await bounded(page.mouse.move(0,0),'leave cover',5000);await until(()=>nameOpacity(page,0),o=>o<.02,'hover label hides again');
      await bounded(page.locator('.m-cover').first().focus({timeout:5000}),'focus cover',6000);await until(()=>nameOpacity(page,0),o=>o>.98,'focus reveals name');
      await bounded(page.emulateMedia({reducedMotion:'reduce'}),'live reduced preference',5000);await until(()=>snapshot(page),s=>s.covers.every(c=>c.opacity>.99),'all labels restored');
      validate(await snapshot(page),f.index,size,true);
    }
    await goto(page,'/collections/');await bounded(page.locator('a.m-cover').first().click({timeout:5000}),'outer index click',6000);await bounded(page.waitForURL(u=>u.pathname.replace(/\/$/,'')==='/pastels',{timeout:10000}),'nested index navigation',11000);
    assert.equal((await snapshot(page)).covers.length,4);
    await bounded(page.locator('a.m-cover').first().click({timeout:5000}),'category click',6000);const target=f.index.content.categories[0].path;await bounded(page.waitForURL(u=>u.pathname.replace(/\/$/,'')===target,{timeout:10000}),'category navigation',11000);assert.ok(await bounded(page.locator('.g-track').count(),'category tracks',5000)>0);
    const browser=page.context().browser();
    const touch=await bounded(browser.newContext({hasTouch:true,viewport:{width:size.width,height:size.height},reducedMotion:motion}),'touch context',10000);
    try{
      const t=await bounded(touch.newPage(),'touch page',10000);const done=observe(t);await goto(t,'/pastels/');assert.equal(await evalPage(t,()=>matchMedia('(hover: none)').matches),true);
      validate(await snapshot(t),f.index,size,motion==='reduce');
      for(const fraction of [.85,.5]){
        await scrollCover(t,3,fraction);
        await until(()=>evalPage(t,()=>{const e=document.querySelectorAll('.m-cover')[3],r=e.getBoundingClientRect();return {p:Math.max(0,Math.min(1,1-(r.top+r.height/2)/innerHeight)),opacity:+getComputedStyle(e.querySelector('.m-name')).opacity};}),v=>Math.abs(v.opacity-(motion==='reduce'?1:sampleCurve(PICTURE_FIRST_CURVE,v.p).words))<.025,'touch curve follows cover geometry');
      }
      if(motion==='no-preference'){await bounded(t.emulateMedia({reducedMotion:'reduce'}),'touch reduced preference',5000);await until(()=>snapshot(t),s=>s.covers.every(c=>c.opacity>.99),'touch restores all names');}
      validate(await snapshot(t),f.index,size,true);done();
    }finally{await bounded(touch.close(),'touch cleanup',10000);}
    const plainContext=await bounded(browser.newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:motion}),'disabled context',10000);
    try{
      const plain=await bounded(plainContext.newPage(),'disabled page',10000);const done=observe(plain);
      for(const p of [f.index,f.outer]){
        // No RAF, image.decode promise, driver wait or waitForFunction with JS disabled.
        await goto(plain,p.path+'/');validate(await snapshot(plain),p,size,true);
        for(let i=0;i<p.content.categories.length;i++){await evalPage(plain,i=>document.querySelectorAll('.m-cover')[i].scrollIntoView({block:'center'}),i);validate(await snapshot(plain),p,size,true);}
      }done();
    }finally{await bounded(plainContext.close(),'disabled cleanup',10000);}
    check();
  }),'five-size browser matrix',260000);
  assert.equal(cases,10);console.log('Index layout, hover/focus, touch curve, nesting, reduced and no-JS modes passed.');
}finally{await bounded(f.close(),'fixture/server cleanup',10000);}
