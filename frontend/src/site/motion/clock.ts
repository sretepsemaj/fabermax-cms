import { FLOW_CURVE } from './curve.ts';
import { homeFrame, homeSample } from './handover.ts';

/** Wall-clock sample; invalid time/count throws RangeError. */
export const clockFrame = homeFrame;

/** Standalone classic browser source, strictly below 4,000 UTF-8 bytes.
 * Loaded visible layers are retained while replacements load; ready pairs are
 * staged and sampled in the same update, even after skipped or backward times.
 * @clause DES-MOT-1
 */
export function clockScript(): string {
  return `(()=>{
const frame=${homeSample.toString()},curve=${JSON.stringify(FLOW_CURVE)};
function start(){
const stage=document.querySelector('.h-stage');if(!stage)return;
let slides;try{slides=JSON.parse(stage.dataset.slides);}catch{return;}
if(!Array.isArray(slides)||!slides.length||slides.length>6||!slides.every(s=>s&&['src','alt','category','title'].every(k=>typeof s[k]==='string')&&s.src.trim()&&s.alt.trim()&&(!('width'in s)&&!('height'in s)||Number.isInteger(s.width)&&s.width>0&&Number.isInteger(s.height)&&s.height>0)))return;
const imgs=[...stage.querySelectorAll('.h-picture img')],eyebrow=stage.querySelector('.g-eyebrow'),title=stage.querySelector('h2');
if(imgs.length!==2||!eyebrow||!title)return;
const dots=[...stage.querySelectorAll('.h-dots i')],still=matchMedia('(prefers-reduced-motion: reduce)');
const loaded=imgs.map(()=>slides.map(s=>{const i=new Image();i.src=s.src;i.alt=s.alt;if(s.width){i.width=s.width;i.height=s.height;}return i;}));
const ids=[0,0],alpha=[1,0],ready=i=>imgs[i].complete&&imgs[i].naturalWidth>0;
let shown=0,pending=null;
function opacity(i,v){alpha[i]=v;imgs[i].parentElement.style.setProperty('--pic',v.toFixed(4));}
function assign(i,n){const image=loaded[i][n];if(!image.complete||!image.naturalWidth)return false;opacity(i,0);ids[i]=n;imgs[i].replaceWith(image);imgs[i]=image;return true;}
function show(n){const s=slides[n];eyebrow.textContent=s.category;title.textContent=s.title;dots.forEach((d,i)=>d.classList.toggle('on',i===n));shown=n;}
function update(){
pending=null;const f=frame(Date.now(),slides.length,still.matches,curve);
if(shown!==f.index)show(f.index);
stage.style.setProperty('--words',f.words.toFixed(4));
stage.classList.toggle('h-motion',!still.matches);
if(still.matches){if(ids[0]!==0)assign(0,0);opacity(0,1);opacity(1,0);return;}
let a=ids.indexOf(f.index);
if(a<0){a=alpha[0]<alpha[1]?0:1;if(!assign(a,f.index)){pending=requestAnimationFrame(update);return;}}
const b=1-a;
if(ready(a)){
if(f.outgoing===0||slides.length===1){opacity(a,1);opacity(b,0);}
else if((ids[b]===f.previous||assign(b,f.previous))&&ready(b)){opacity(a,f.pic);opacity(b,f.outgoing);}
else opacity(a,1);
}else if(ready(b))opacity(b,1);
pending=requestAnimationFrame(update);
}
function reset(){if(pending!==null)cancelAnimationFrame(pending);update();}
still.addEventListener('change',reset);opacity(1,0);reset();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();`;
}
