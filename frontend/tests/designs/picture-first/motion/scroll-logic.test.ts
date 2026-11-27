import assert from 'node:assert/strict';
import { test } from 'node:test';
import { scrollFrame, scrollScript } from '../../../../src/designs/picture-first/motion/scroll.ts';
import { sampleCurve, PICTURE_FIRST_CURVE } from '../../../../src/designs/picture-first/motion/curve.ts';

test('DES-SCR-1 DES-SCR-1: endpoints, windows, intermediate samples, clamps, repeats and invalid inputs', () => {
  const before = JSON.stringify(PICTURE_FIRST_CURVE);
  const points = [-100, 0, 1, 100, ...Object.values(PICTURE_FIRST_CURVE).flatMap(c => [...c.fadeIn, ...c.shown, ...c.fadeOut])];
  for (let i = 0; i <= 1000; i++) points.push(i / 1000);
  for (const p of points) {
    assert.deepEqual(scrollFrame(p), sampleCurve(PICTURE_FIRST_CURVE, p));
    assert.deepEqual(scrollFrame(p), scrollFrame(p));
    assert.deepEqual(scrollFrame(p, true), { pic: 1, words: 1 });
  }
  for (const p of [NaN, Infinity, -Infinity, null, undefined, '0.5', {}, []]) {
    for (const reduced of [false, true]) assert.throws(() => scrollFrame(p as number, reduced), RangeError);
  }
  assert.equal(JSON.stringify(PICTURE_FIRST_CURVE), before);
});
test('DES-SCR-1 DES-SCR-1: deterministic standalone source and raw byte budget', () => {
  const script = scrollScript();
  assert.equal(script, scrollScript());
  assert.ok(Buffer.byteLength(script, 'utf8') < 2000);
  assert.doesNotMatch(script, /<\/?script\b/i);
  new Function(script);
});
