import { PICTURE_FIRST_CURVE, type Curve } from './curve.ts';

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

/** @clause MOT-DRV-1, MOT-SAFE-1 */
export function scrollFrame(progress: number, reducedMotion = false): { pic: number; words: number } {
  return frame(progress, reducedMotion, PICTURE_FIRST_CURVE);
}

/**
 * Standalone event-driven classic source, strictly below 2,000 UTF-8 bytes.
 * @clause MOT-DRV-1, MOT-SAFE-1, MOT-SAFE-2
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
