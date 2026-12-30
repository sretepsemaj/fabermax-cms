import { FLOW_CURVE, type Curve } from './curve.ts';

/** Own-only wall clock; the six-picture Featured kernel is intentionally frozen.
 * @clause DES-HOM-1, DES-MOT-1
 */
export function ownHomeSample(now: number, count: number, curve: Curve) {
  if (!Number.isFinite(now) || !Number.isInteger(count) || count < 1 || count > 12) throw new RangeError('Invalid own clock arguments');
  const mod = (n: number, d: number) => ((n % d) + d) % d;
  const index = mod(Math.floor(now / 8000), count), progress = mod(now, 8000) / 8000;
  const pic = count === 1 ? 1 : Math.min(1, progress / curve.pic.fadeIn[1]);
  const c = curve.words;
  const words = count === 1 ? 1 : Math.max(0, Math.min(1, (progress-c.fadeIn[0])/(c.fadeIn[1]-c.fadeIn[0]), (c.fadeOut[1]-progress)/(c.fadeOut[1]-c.fadeOut[0])));
  return { index, previous: mod(index-1,count), pic, outgoing: 1-pic, words };
}

/** Two loaded layers retain a visible picture while replacements load.
 * Reduced motion advances only by the accessible button, never by the clock.
 * @clause DES-HOM-1, DES-MOT-1
 */
export function ownClockScript(): string {
  return `(()=>{
const frame=${ownHomeSample.toString()},curve=${JSON.stringify(FLOW_CURVE)};
function start(){
const stage=document.querySelector('.h-stage'),details=stage?.querySelector('.h-details'),next=stage?.querySelector('.h-next');if(!details||!next)return;
let slides;try{slides=JSON.parse(stage.dataset.slides);}catch{return;}
if(!Array.isArray(slides)||!slides.length||slides.length>12||!slides.every(s=>s&&['src','alt'].every(k=>typeof s[k]==='string'&&s[k].trim())&&['width','height'].every(k=>Number.isInteger(s[k])&&s[k]>0)&&['title','label'].every(k=>s[k]===undefined||typeof s[k]==='string')))return;
const imgs=[...stage.querySelectorAll('.h-picture img')];if(imgs.length!==2)return;
const dots=[...stage.querySelectorAll('.h-dots i')],still=matchMedia('(prefers-reduced-motion: reduce)');
const loaded=imgs.map(()=>slides.map(s=>{const i=new Image();i.src=s.src;i.alt=s.alt;i.width=s.width;i.height=s.height;return i;}));
const ids=[0,0],alpha=[1,0];let shown=0,manual=0,pending=null;
function opacity(i,v){alpha[i]=v;imgs[i].parentElement.style.setProperty('--pic',v.toFixed(4));}
function assign(i,n){if(ids[i]===n)return imgs[i].complete&&imgs[i].naturalWidth>0;const image=loaded[i][n];if(!image.complete||!image.naturalWidth)return false;opacity(i,0);ids[i]=n;imgs[i].replaceWith(image);imgs[i]=image;return true;}
function show(n){const s=slides[n];details.replaceChildren();for(const [key,tag]of [['label','p'],['title','h2']])if(s[key]){const e=document.createElement(tag);if(key==='label')e.className='g-eyebrow';e.textContent=s[key];details.append(e);}details.hidden=!details.childElementCount;dots.forEach((d,i)=>d.classList.toggle('on',i===n));shown=n;}
function update(){
pending=null;stage.classList.toggle('h-motion',!still.matches);
if(still.matches){if(assign(0,manual)){opacity(0,1);opacity(1,0);show(manual);}stage.style.setProperty('--words','1');return;}
const f=frame(Date.now(),slides.length,curve);let a=ids.indexOf(f.index);
if(a<0){a=alpha[0]<alpha[1]?0:1;if(!assign(a,f.index)){pending=requestAnimationFrame(update);return;}}
const b=1-a;
if(imgs[a].complete&&imgs[a].naturalWidth){
if(shown!==f.index)show(f.index);stage.style.setProperty('--words',f.words.toFixed(4));
if(f.outgoing===0||slides.length===1){opacity(a,1);opacity(b,0);}
else if(assign(b,f.previous)){opacity(a,f.pic);opacity(b,f.outgoing);}else opacity(a,1);
}else if(imgs[b].complete&&imgs[b].naturalWidth)opacity(b,1);
pending=requestAnimationFrame(update);
}
function reset(){if(pending!==null)cancelAnimationFrame(pending);update();}
next.addEventListener('click',()=>{manual=(manual+1)%slides.length;reset();});
for(const row of loaded)for(const image of row)image.addEventListener('load',()=>{if(still.matches)reset();});
still.addEventListener('change',()=>{manual=shown;reset();});
stage.classList.add('h-ready');opacity(1,0);reset();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();`;
}
