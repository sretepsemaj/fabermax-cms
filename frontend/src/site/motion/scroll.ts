import { PICTURE_FIRST_CURVE, FLOW_CURVE, type Curve } from './curve.ts';
import { gallerySample } from './handover.ts';

/** Isolated event-driven gallery enhancement, strictly below 2,000 UTF-8 bytes.
 * @clause DES-MOT-1
 */
export function galleryScrollScript(): string {
  return `(()=>{
const frame=${gallerySample.toString()},curve=${JSON.stringify(FLOW_CURVE)};
function start(){
const track=document.querySelector('[data-gallery-track]');if(!track)return;
const layers=[...track.querySelectorAll('[data-gallery-layer]')];if(!layers.length)return;
const still=matchMedia('(prefers-reduced-motion: reduce)');let pending=null;
function update(){
pending=null;track.classList.toggle('gallery-motion',!still.matches);
track.style.setProperty('--steps',layers.length+1);
const p=-track.getBoundingClientRect().top/innerHeight;
layers.forEach((layer,i)=>{const f=frame(p,i,layers.length,still.matches,curve);layer.style.setProperty('--pic',f.pic.toFixed(4));layer.style.setProperty('--words',f.words.toFixed(4));layer.style.pointerEvents=still.matches||f.words>0?'':'none';});
}
function queue(){if(pending===null)pending=requestAnimationFrame(update);}
still.addEventListener('change',queue);addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue);update();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();`;
}

// Shared by the pure API and the serialized classic program.
function frame(p: number, reduced: boolean, curve: Curve) {
  if (!Number.isFinite(p)) throw new RangeError('Progress must be finite');
  if (reduced) return { pic: 1, words: 1 };
  p = Math.max(0, Math.min(1, p));
  const sample = (channel: Curve['pic']) => {
    const [a, b] = channel.fadeIn, [c, d] = channel.fadeOut;
    if (p <= a || p >= d) return 0;
    if (p < b) return (p - a) / (b - a);
    return p <= c ? 1 : (d - p) / (d - c);
  };
  return { pic: sample(curve.pic), words: sample(curve.words) };
}

export function scrollFrame(progress: number, reducedMotion = false): { pic: number; words: number } {
  return frame(progress, reducedMotion, PICTURE_FIRST_CURVE);
}

/**
 * Standalone event-driven classic source, strictly below 2,000 UTF-8 bytes.
 */
export function scrollScript(): string {
  return `(()=>{
const frame=${frame.toString()},curve=${JSON.stringify(PICTURE_FIRST_CURVE)};
function start(){
const tracks=[...document.querySelectorAll('.g-track')];if(!tracks.length)return;
const still=matchMedia('(prefers-reduced-motion: reduce)');let pending=null;
function update(){
pending=null;
for(const track of tracks){
const rect=track.getBoundingClientRect(),travel=rect.height-innerHeight;
const f=frame(travel>0?-rect.top/travel:0,still.matches||travel<=0,curve);
track.style.setProperty('--pic',f.pic.toFixed(3));track.style.setProperty('--words',f.words.toFixed(3));
}}
function queue(){if(pending===null)pending=requestAnimationFrame(update);}
still.addEventListener('change',()=>{if(pending!==null)cancelAnimationFrame(pending);update();});
addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue);update();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();`;
}
