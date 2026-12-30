import { FLOW_CURVE, type Curve } from './curve.ts';

/** Shared pure kernel, also serialized verbatim in the gallery driver.
 * Travel is measured in viewport heights: local = .2 + .8 * (travel - index).
 * @clause DES-MOT-1
 */
export function gallerySample(travel: number, index: number, count: number, reduced: boolean, curve: Curve) {
  if (!Number.isFinite(travel) || !Number.isInteger(count) || count < 1 || !Number.isInteger(index) || index < 0 || index >= count) throw new RangeError('Invalid gallery arguments');
  if (reduced) return { pic: 1, words: 1 };
  const p = .2 + .8 * (travel - index);
  const sample = (c: Curve['pic']) => Math.max(0, Math.min(1, (p-c.fadeIn[0])/(c.fadeIn[1]-c.fadeIn[0]), (c.fadeOut[1]-p)/(c.fadeOut[1]-c.fadeOut[0])));
  return { pic: sample(curve.pic), words: sample(curve.words) };
}

/** One screen-height step per painting, with a 60% local full-picture plateau.
 * @clause DES-MOT-1
 */
export function galleryFrame(travel: number, index: number, count: number, reducedMotion = false) {
  return gallerySample(travel, index, count, reducedMotion, FLOW_CURVE);
}

/** Shared wall-clock kernel: the selected painting arrives over its predecessor.
 * @clause DES-MOT-1
 */
export function homeSample(now: number, count: number, reduced: boolean, curve: Curve) {
  if (!Number.isFinite(now) || !Number.isInteger(count) || count < 1 || count > 6) throw new RangeError('Invalid clock arguments');
  const mod = (n: number, d: number) => ((n % d) + d) % d;
  const index = reduced ? 0 : mod(Math.floor(now / 8000), count);
  const progress = reduced ? 0 : mod(now, 8000) / 8000;
  const pic = reduced || count === 1 ? 1 : Math.min(1, progress / curve.pic.fadeIn[1]);
  const c = curve.words;
  const words = reduced || count === 1 ? 1 : Math.max(0, Math.min(1, (progress-c.fadeIn[0])/(c.fadeIn[1]-c.fadeIn[0]), (c.fadeOut[1]-progress)/(c.fadeOut[1]-c.fadeOut[0])));
  return { index, previous: mod(index-1,count), progress, pic, outgoing: 1-pic, words };
}

/** Deterministic samples, including backward jumps and wraparound.
 * @clause DES-MOT-1
 */
export function homeFrame(now: number, count: number, reducedMotion = false) {
  return homeSample(now, count, reducedMotion, FLOW_CURVE);
}
