import {assert,setup,forEachScreen,screenFor,progress,settle,scrollFrame} from './media-support.mjs';
import {test} from 'node:test';
test('Mary category scenes across screens, motion preferences and disabled JavaScript', async () => {
const f=await setup();
async function inspect(page,source,size,motion){
  await page.goto(f.origin+source.path+'/');await page.locator('.g-photo img').evaluateAll(is=>Promise.all(is.map(i=>i.decode())));
  const images=f.library.images.filter(i=>i.piece&&i.category===source.content.category);
  assert.equal(await page.locator('.g-track').count(),images.length);assert.equal(await page.locator('.s-head').count(),1);assert.equal(await page.locator('.s-foot').count(),1);
  assert.equal(await page.locator('.s-title h1').textContent(),source.content.title);assert.deepEqual(await page.locator('.g-track .g-words h2').allTextContents(),images.map(i=>i.title));
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow at page start');
  for(const [n,image] of images.entries()){
    const img=page.locator('.g-track .g-photo img').nth(n);assert.equal(await img.getAttribute('width'),String(image.width));assert.equal(await img.getAttribute('height'),String(image.height));assert.equal(await img.getAttribute('alt'),image.alt);
    assert.equal(await page.locator('.g-track .g-ask a').nth(n).getAttribute('href'),'/contact?piece='+encodeURIComponent(image.id));
    const text=await page.locator('.g-track .g-words').nth(n).textContent();assert.ok(text.includes(image.piece.medium));assert.ok(!/undefined|null/.test(text));
    await progress(page,n,.5);
    const v=await page.locator('.g-track').nth(n).evaluate(e=>{const box=x=>{const r=x.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,w:r.width,h:r.height};};const photo=e.querySelector('.g-photo'),image=photo.querySelector('img'),words=e.querySelector('.g-words'),stage=e.querySelector('.g-stage');return {image:box(image),words:box(words),parts:[photo,words].map(x=>({opacity:+getComputedStyle(x).opacity,transform:getComputedStyle(x).transform})),border:getComputedStyle(words).borderLeftWidth,fit:getComputedStyle(image).objectFit,loaded:image.complete&&image.naturalWidth>0,position:getComputedStyle(stage).position,stage:box(stage).h,track:box(e).h,overflow:document.documentElement.scrollWidth};});
    assert.ok(v.loaded);assert.equal(v.fit,'contain');assert.ok(v.overflow<=size.width+1,'horizontal overflow at scene');
    for(const r of [v.image,v.words])assert.ok(r.w>0&&r.h>0&&r.x>=-1&&r.right<=size.width+1&&r.y>=-1&&r.bottom<=size.height+1,JSON.stringify(v));
    for(const p of v.parts){assert.ok(p.opacity>.99);if(motion==='reduce')assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(p.transform));}
    assert.equal(v.position,'sticky');assert.ok(Math.abs(v.stage-size.height)<2);assert.ok(Math.abs(v.track-2.5*size.height)<2);
    const layout=screenFor(size.width,size.height);if(['phone','tablet'].includes(layout))assert.ok(v.image.bottom<=v.words.y+2,'expected stacked layout');else assert.ok(v.image.right<=v.words.x+2,'expected picture left');if(layout==='laptop')assert.equal(v.border,'1px');
  }
  await page.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));await settle(page);
  const footer=await page.locator('.s-foot').evaluate(e=>{const r=e.getBoundingClientRect();return {y:r.y,bottom:r.bottom,height:r.height,links:[...e.querySelectorAll('a')].map(a=>{const b=a.getBoundingClientRect();return [b.x,b.right];}),overflow:document.documentElement.scrollWidth};});
  assert.ok(footer.height>0&&footer.y>=-1&&footer.bottom<=size.height+1,'footer reachable');assert.ok(footer.overflow<=size.width+1);for(const [left,right] of footer.links)assert.ok(left>=-1&&right<=size.width+1);
}
try{
  let cases=0;
  await forEachScreen('about:blank',async(page,{size,motion})=>{
    cases++;page.setDefaultTimeout(5000);const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>requests.push(r.url()));
    for(const source of f.categories)await inspect(page,source,size,motion);
    if(motion==='no-preference'){
      await page.goto(f.origin+f.categories[0].path+'/');
      for(const p of [.14,.32,.72,.9]){await progress(page,0,p);const state=await page.locator('.g-track').first().evaluate(e=>{const b=e.getBoundingClientRect();return {p:Math.max(0,Math.min(1,-b.top/(b.height-innerHeight))),pic:parseFloat(getComputedStyle(e).getPropertyValue('--pic')),words:parseFloat(getComputedStyle(e).getPropertyValue('--words'))};});const expected=scrollFrame(state.p);assert.ok(Math.abs(state.pic-expected.pic)<.002);assert.ok(Math.abs(state.words-expected.words)<.002);}
      await page.emulateMedia({reducedMotion:'reduce'});await settle(page);const parts=await page.locator('.g-photo,.g-words').evaluateAll(es=>es.map(e=>[getComputedStyle(e).opacity,getComputedStyle(e).transform]));for(const [o,t] of parts){assert.equal(o,'1');assert.ok(['none','matrix(1, 0, 0, 1, 0, 0)'].includes(t));}
    }
    const disabled=await page.context().browser().newContext({javaScriptEnabled:false,viewport:{width:size.width,height:size.height},reducedMotion:motion});
    try{const plain=await disabled.newPage();plain.on('pageerror',e=>errors.push(e.message));plain.on('request',r=>requests.push(r.url()));for(const source of f.categories)await inspect(plain,source,size,motion);}finally{await disabled.close();}
    assert.deepEqual(errors,[]);assert.ok(requests.every(u=>u.startsWith(f.origin+'/')),'cross-origin resource request');
  });
  assert.equal(cases,10);console.log('All imported category scenes passed five screens, both motion settings, real scroll and disabled-JS checks.');
}finally{await f.close();}
});
