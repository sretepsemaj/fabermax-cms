import { PICTURE_FIRST_CURVE, type Curve } from './curve.ts';

// This same function runs in Node and is serialized into the classic program.
function frame(nowMs: number, slideCount: number, reducedMotion: boolean, curve: Curve) {
  if (!Number.isFinite(nowMs) || !Number.isInteger(slideCount) || slideCount < 1) throw new RangeError('Invalid clock arguments');
  if (reducedMotion) return { index: 0, progress: 0, pic: 1, words: 1 };
  const mod = (n: number, d: number) => ((n % d) + d) % d;
  const progress = mod(nowMs, 8000) / 8000;
  const sample = (c: Curve['pic']) => {
    const [a, b] = c.fadeIn, [c0, d] = c.fadeOut;
    if (progress <= a || progress >= d) return 0;
    if (progress < b) return (progress - a) / (b - a);
    return progress <= c0 ? 1 : (d - progress) / (d - c0);
  };
  return { index: mod(Math.floor(nowMs / 8000), slideCount), progress, pic: sample(curve.pic), words: sample(curve.words) };
}

/**
 * Wall-clock sample; invalid time/count throws RangeError.
 * @clause MOT-DRV-1, MOT-DRV-2, MOT-SAFE-1
 */
export function clockFrame(nowMs: number, slideCount: number, reducedMotion = false) {
  return frame(nowMs, slideCount, reducedMotion, PICTURE_FIRST_CURVE);
}

/**
 * Standalone classic browser source, under 4,000 UTF-8 bytes.
 * @clause MOT-DRV-1, MOT-DRV-2, MOT-SAFE-1, MOT-SAFE-2
 */
export function clockScript(): string {
  return `(()=>{
const frame=${frame.toString()},curve=${JSON.stringify(PICTURE_FIRST_CURVE)};
function start(){
const stage=document.querySelector('.h-stage');if(!stage)return;
let slides;try{slides=JSON.parse(stage.dataset.slides);}catch{return;}
if(!Array.isArray(slides)||!slides.length||!slides.every(s=>s&&['src','alt','category','title'].every(k=>typeof s[k]==='string')&&s.src.trim()&&s.alt.trim()&&(!('width'in s)&&!('height'in s)||Number.isInteger(s.width)&&s.width>0&&Number.isInteger(s.height)&&s.height>0)))return;
const img=stage.querySelector('img'),eyebrow=stage.querySelector('.g-eyebrow'),title=stage.querySelector('h2');
if(!img||!eyebrow||!title)return;
const dots=[...stage.querySelectorAll('.h-dots i')],still=matchMedia('(prefers-reduced-motion: reduce)');
let shown=0,pending=null;
const set=(pic,words)=>{stage.style.setProperty('--pic',pic.toFixed(3));stage.style.setProperty('--words',words.toFixed(3));};
const show=index=>{const s=slides[index];img.src=s.src;img.alt=s.alt;if(s.width!==undefined){img.width=s.width;img.height=s.height;}eyebrow.textContent=s.category;title.textContent=s.title;dots.forEach((d,i)=>d.classList.toggle('on',i===index));shown=index;};
function update(){
pending=null;
const f=frame(Date.now(),slides.length,still.matches,curve);
if(still.matches){if(shown!==0)show(0);set(1,1);return;}
if(shown!==f.index){set(0,0);show(f.index);}
set(f.pic,f.words);pending=requestAnimationFrame(update);
}
function reset(){if(pending!==null)cancelAnimationFrame(pending);pending=null;update();}
still.addEventListener('change',reset);reset();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();`;
}
