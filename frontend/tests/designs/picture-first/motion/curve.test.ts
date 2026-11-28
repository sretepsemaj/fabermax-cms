import assert from "node:assert/strict";
import { test } from "node:test";
import { defineCurve, PICTURE_FIRST_CURVE, FLOW_CURVE, sampleCurve } from "../../../../src/designs/picture-first/motion/curve.ts";
import type { Curve } from "../../../../src/designs/picture-first/motion/curve.ts";

test('DES-MOT-1: flow curve is validated, detached and keeps words strictly inside its plateau', () => {
  const copy=defineCurve(FLOW_CURVE);
  assert.deepEqual(copy,FLOW_CURVE);assert.notEqual(copy,FLOW_CURVE);
  assert.ok(Object.isFrozen(FLOW_CURVE.pic.fadeIn));
  assert.ok(copy.words.fadeIn[0]>copy.pic.shown[0]);
  assert.ok(copy.words.fadeOut[1]<copy.pic.shown[1]);
  assert.ok(copy.pic.shown[1]-copy.pic.shown[0]>=.4);
});

const fresh = () => ({
  pic: { fadeIn: [0.04, 0.24], shown: [0.24, 0.82], fadeOut: [0.82, 0.95] },
  words: { fadeIn: [0.24, 0.40], shown: [0.40, 0.66], fadeOut: [0.66, 0.78] },
});

function rejects(input: unknown) {
  assert.throws(() => defineCurve(input), RangeError);
  assert.throws(() => sampleCurve(input as Curve, 0.5), RangeError);
}

 test("Reference table, linear ramps, boundaries and clamping (DES-SCR-1)", () => {
  assert.deepEqual(PICTURE_FIRST_CURVE, fresh());
  for (const name of ["pic", "words"] as const) {
    const { fadeIn: [a, b], fadeOut: [c, d] } = PICTURE_FIRST_CURVE[name];
    for (const [p, want] of [[-10, 0], [a, 0], [(a + b) / 2, 0.5], [b, 1],
      [(b + c) / 2, 1], [c, 1], [(c + d) / 2, 0.5], [d, 0], [10, 0]]) {
      assert.ok(Math.abs(sampleCurve(PICTURE_FIRST_CURVE, p)[name] - want) < 1e-12);
    }
  }
});

test("Custom raw curves and independent deterministic samples (DES-SCR-1)", () => {
  const custom = defineCurve({
    pic: { fadeIn: [0, 0.1], shown: [0.1, 0.9], fadeOut: [0.9, 1] },
    words: { fadeIn: [0.2, 0.3], shown: [0.3, 0.5], fadeOut: [0.5, 0.7] },
  });
  const raw = structuredClone(custom);
  const before = structuredClone(raw);
  const sample = sampleCurve(raw, 0.05);
  assert.deepEqual(sample, { pic: 0.5, words: 0 });
  sampleCurve(PICTURE_FIRST_CURVE, 0.5);
  assert.deepEqual(sampleCurve(raw, 0.05), sample);
  assert.deepEqual(raw, before);
  assert.ok(!Object.isFrozen(raw.pic.fadeIn));
});

test("Copies are detached and deeply frozen without freezing input (DES-SCR-1)", () => {
  const input = fresh();
  const curve = defineCurve(input);
  assert.notEqual(curve, input);
  assert.ok(Object.isFrozen(curve));
  assert.ok(!Object.isFrozen(input));
  for (const name of ["pic", "words"] as const) {
    assert.notEqual(curve[name], input[name]);
    assert.ok(Object.isFrozen(curve[name]));
    assert.ok(!Object.isFrozen(input[name]));
    for (const key of ["fadeIn", "shown", "fadeOut"] as const) {
      assert.notEqual(curve[name][key], input[name][key]);
      assert.ok(Object.isFrozen(curve[name][key]));
      assert.ok(!Object.isFrozen(input[name][key]));
      input[name][key][0] = 0.123;
    }
  }
  assert.deepEqual(curve, fresh());
  assert.deepEqual(defineCurve(curve), fresh());
});

test("Malformed shapes, endpoints and windows are refused by both APIs (DES-SCR-1)", () => {
  for (const bad of [null, undefined, [], 3, true, "curve", {}, Object.create(fresh())]) rejects(bad);
  rejects({ ...fresh(), extra: 1 });
  for (const name of ["pic", "words"] as const) {
    for (const bad of [null, [], {}, { ...fresh()[name], extra: 1 }, Object.create(fresh()[name])]) {
      rejects({ ...fresh(), [name]: bad });
    }
    for (const key of ["fadeIn", "shown", "fadeOut"] as const) {
      for (const bad of [null, {}, [], [0], [0, 0.5, 1], new Array(2), new Float64Array(2)]) {
        const input = fresh();
        rejects({ ...input, [name]: { ...input[name], [key]: bad } });
      }
      for (const bad of [NaN, Infinity, -Infinity, -0.1, 1.1, "0.4", null, true, new Number(0.4)]) {
        for (const end of [0, 1]) {
          const input = fresh();
          const window: unknown[] = [...input[name][key]];
          window[end] = bad;
          rejects({ ...input, [name]: { ...input[name], [key]: window } });
        }
      }
    }
    for (const channel of [
      { fadeIn: [0.1, 0.1], shown: [0.1, 0.8], fadeOut: [0.8, 0.9] },
      { fadeIn: [0.2, 0.1], shown: [0.1, 0.8], fadeOut: [0.8, 0.9] },
      { fadeIn: [0, 0.3], shown: [0.3, 0.2], fadeOut: [0.2, 0.9] },
      { fadeIn: [0, 0.1], shown: [0.2, 0.8], fadeOut: [0.8, 0.9] },
      { fadeIn: [0, 0.2], shown: [0.1, 0.8], fadeOut: [0.8, 0.9] },
      { fadeIn: [0, 0.1], shown: [0.1, 0.7], fadeOut: [0.8, 0.9] },
      { fadeIn: [0, 0.1], shown: [0.1, 0.9], fadeOut: [0.8, 0.9] },
      { fadeIn: [0, 0.1], shown: [0.1, 0.8], fadeOut: [0.8, 0.8] },
    ]) rejects({ ...fresh(), [name]: channel });
  }
});

test("Picture First ordering refuses either violation and accepts equality (DES-SCR-1)", () => {
  const early = fresh(); early.words.fadeIn[0] = 0.239;
  rejects(early);
  const late = fresh(); late.words.fadeOut[1] = 0.821;
  rejects(late);
  const equal = fresh(); equal.words.fadeOut[1] = 0.82;
  assert.deepEqual(defineCurve(equal), equal);
  equal.words.shown = [0.4, 0.4]; equal.words.fadeOut[0] = 0.4;
  assert.deepEqual(sampleCurve(defineCurve(equal), 0.4), { pic: 1, words: 1 });
});

test("Invalid progress is never coerced (DES-SCR-1)", () => {
  for (const bad of [NaN, Infinity, -Infinity, null, undefined, "0.5", true, {}, [], new Number(0.5)]) {
    assert.throws(() => sampleCurve(PICTURE_FIRST_CURVE, bad as number), RangeError);
  }
});
