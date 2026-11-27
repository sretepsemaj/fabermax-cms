import assert from "node:assert/strict";
import { test } from "node:test";
import { SCREENS, screenFor, screensCss } from "../../../../src/designs/picture-first/screens/screens.ts";

test("Definitions are ordered, exact, and frozen (DES-SCR-1)", () => {
  assert.deepEqual(SCREENS, [
    { name: "phone", query: null, sideMarginPx: 16 },
    { name: "tablet", query: "(min-width: 600px) and (max-aspect-ratio: 5/4)", sideMarginPx: 40 },
    { name: "sideways", query: "(min-aspect-ratio: 5/4) and (min-width: 640px)", sideMarginPx: 40 },
    { name: "laptop", query: "(min-aspect-ratio: 5/4) and (min-width: 1100px)", sideMarginPx: 64 },
  ]);
  assert.ok(Object.isFrozen(SCREENS));
  for (const screen of SCREENS) assert.ok(Object.isFrozen(screen));
});

const sizes = [
  [390, 844, "phone"], [844, 390, "sideways"], [820, 1180, "tablet"],
  [1180, 820, "laptop"], [1440, 900, "laptop"],
  [599, 900, "phone"], [600, 900, "tablet"],
  [639, 400, "phone"], [640, 400, "sideways"],
  [1099, 700, "sideways"], [1100, 700, "laptop"],
  [999, 800, "tablet"], [1000, 800, "sideways"], [1001, 800, "sideways"],
  [600, 479, "phone"], [600, 480, "tablet"], [600, 481, "tablet"],
  [1100, 879, "laptop"], [1100, 880, "laptop"], [1100, 881, "tablet"],
] as const;
for (const [width, height, expected] of sizes) {
  test(`${width} × ${height} selects ${expected} (DES-SCR-1)`, () => {
    assert.equal(screenFor(width, height), expected);
  });
}

for (const invalid of [0, -1, NaN, Infinity, -Infinity]) {
  test(`Reject invalid dimension ${invalid} on either axis (DES-SCR-1)`, () => {
    assert.throws(() => screenFor(invalid, 800), RangeError);
    assert.throws(() => screenFor(800, invalid), RangeError);
  });
}

test("CSS is exact and repeatable with one final newline (DES-SCR-1)", () => {
  const expected = `@custom-media --tablet (min-width: 600px) and (max-aspect-ratio: 5/4);
@custom-media --sideways (min-aspect-ratio: 5/4) and (min-width: 640px);
@custom-media --laptop (min-aspect-ratio: 5/4) and (min-width: 1100px);

:root { --side: 16px; }
@media (min-width: 600px) and (max-aspect-ratio: 5/4) { :root { --side: 40px; } }
@media (min-aspect-ratio: 5/4) and (min-width: 640px) { :root { --side: 40px; } }
@media (min-aspect-ratio: 5/4) and (min-width: 1100px) { :root { --side: 64px; } }
`;
  assert.equal(screensCss(), expected);
  assert.equal(screensCss(), expected);
});
