import { PICTURE_FIRST_CURVE } from './curve.ts';

/** Names use words(clamp(1 - coverCenterY / innerHeight)); the midpoint is fully shown.
 * Enhancement never changes images. Queued work reads current preferences.
 * @clause TPL-MED-4
 */
export function mediaIndexScript(): string {
  const w = PICTURE_FIRST_CURVE.words;
  return `(()=>{const covers=[...document.querySelectorAll('.m-cover')],reduce=matchMedia('(prefers-reduced-motion: reduce)'),hover=matchMedia('(hover: hover)'),[a,b,c,d]=${JSON.stringify([...w.fadeIn,...w.fadeOut])};let queued=false;function update(){queued=false;for(const e of covers){let v=1;if(!reduce.matches){if(hover.matches)v=e.matches(':hover,:focus-within')?1:0;else{const r=e.getBoundingClientRect(),p=Math.max(0,Math.min(1,1-(r.top+r.height/2)/innerHeight));v=p<=a||p>=d?0:p<b?(p-a)/(b-a):p<=c?1:(d-p)/(d-c);if(e.matches(':focus-within'))v=1;}}e.querySelector('.m-name').style.opacity=v;}}function queue(){if(!queued){queued=true;requestAnimationFrame(update);}}for(const e of covers)for(const n of ['mouseenter','mouseleave','focusin','focusout'])e.addEventListener(n,queue);for(const n of ['scroll','resize'])addEventListener(n,queue,{passive:true});reduce.addEventListener('change',update);hover.addEventListener('change',update);update();})();`;
}
