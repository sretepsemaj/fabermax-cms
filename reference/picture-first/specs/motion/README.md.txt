---
kind: readme
domain: MOT
status: current
---

# src/motion/

The fade curve, the scroll and clock drivers, and the four directions.

**Status:** Current for the curve, Home clock and standalone scroll driver.
Safety has clock/scroll fixture evidence; directions, video and all-template enforcement remain Planned.
**Spec:** [Motion](motion.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `motion.md` | Current | MOT | Spec |
| `curve.ts` | Current | MOT-CUR-1..2 | Shared curve definition and sampler |
| `media-index.ts` | Current | TPL-MED-4 | Progressive cover-name motion |
| `clock.ts` | Current | MOT-DRV-1..2, MOT-SAFE-1..2 | Standalone Home clock and pure frame helper; partial safety evidence |
| `scroll.ts` | Current | MOT-DRV-1, MOT-SAFE-1..2 | Standalone scroll driver and pure sample helper |

## Scroll API

`scrollFrame(progress, reducedMotion = false)` returns `{ pic, words }`, sampling
PICTURE_FIRST_CURVE with finite progress clamped to [0,1]. Nonfinite/invalid inputs
throw RangeError even in reduced mode; reduced mode returns both channels 1.

`scrollScript()` returns deterministic standalone classic JavaScript without tags,
strictly below 2,000 raw UTF-8 bytes. Node calls require no DOM. Serialized windows
come from PICTURE_FIRST_CURVE and sampling is shared with the pure helper.
Each `.g-track` independently uses `clamp(-rect.top / (rect.height - innerHeight), 0, 1)`;
zero/negative travel shows both channels fully. Geometry is reread on updates.
Startup runs once at DOMContentLoaded while loading, otherwise immediately.
Passive scroll and resize events coalesce into rAF work, with no idle loop.
Live reduced motion cancels pending work and restores all tracks, including offscreen
ones; returning to normal recomputes current geometry. Content and Home are untouched.
Existing skin defaults show content without script, including with JavaScript disabled;
there is no visibility gate or production CSS change.

## Media index names

`mediaIndexScript()` is deterministic standalone classic source below 2,000 bytes.
Only names change: hover-capable devices reveal hovered/focused covers; touch uses
PICTURE_FIRST_CURVE.words at `clamp(1 - coverCenterY / innerHeight, 0, 1)`.
The viewport middle therefore shows the name fully. Passive scroll/resize events
coalesce work; preference changes read live state, including already queued work.
Reduced motion and disabled JavaScript show everything. No images move or crop.
Evidence: `tests/generator/media-index-screens.mjs` (five sizes, both motion modes,
explicit touch and disabled-JS contexts, nested links). Gap: nesting is temporary
added content and originals are trimmed test copies, not complete-site sign-off.

## Home clock API

`clockScript(): string` returns deterministic classic JavaScript, without script tags or
runtime dependencies, strictly below 4,000 UTF-8 bytes. Calling it in Node uses no browser
globals. Insert the raw result in an inline script element. It initializes immediately after
parsed markup or once at DOMContentLoaded while loading.

`clockFrame(nowMs, slideCount, reducedMotion = false)` returns `{ index, progress, pic, words }`.
Finite Unix milliseconds and a positive integer count are required (otherwise RangeError).
The slot is `Math.floor(nowMs / 8000)`; index is its nonnegative modulo count, and progress
is nonnegative `nowMs mod 8000 / 8000`. Reduced mode returns `{ index: 0, progress: 0,
pic: 1, words: 1 }`. The serialized program uses the same frame function and windows from
`PICTURE_FIRST_CURVE`, not a separate curve table.

The first `.h-stage` needs `data-slides`: a nonempty JSON array of string records
`{ src, alt, category, title }`, with nonblank src/alt. It needs an `img`, `.g-eyebrow`, and
`h2`; `.h-dots i` indicators are optional. Static markup must contain visible slide zero.
The caller validates URLs. Text uses textContent, never HTML; no resources are preloaded.
Absent or invalid data/nodes leave static content unchanged with no loop.

Each animation update reads Date.now, never the rAF timestamp. Before any changed slide's
image, text or dots are written, both custom properties are synchronously zeroed. Then the
current phase sample is applied. This also synchronizes mid-slot startup, skipped frames,
and forward/backward jumps without preselecting a future slide or adding a delayed fade.
Ordinary boundaries lie in the curve's blackout (0.95..1 and 0..0.04).

Reduced motion cancels pending work, immediately restores slide zero at full visibility
without hiding for a transition, and stays still. Returning to normal motion synchronizes
to the current wall clock with one loop. Existing Picture First reduced-motion rules and
full-opacity variable defaults remain unchanged; only validated running script may hide.

## Evidence and limits

Executed for this change: `node --test` (104 passed), `node --test tests/motion/*.test.ts`
(12 passed), and both `/fas/acceptance/logic.mjs` and `/fas/acceptance/browser.mjs`
(passed). Chromium fixture checks ran, not skipped. The scroll source is 1,562 raw UTF-8 bytes.

`node --test tests/motion/clock.test.ts` exercises pure samples and the fabricated
`tests/motion/clock-fixture.html` through the existing five-size, two-preference screen helper.
It instruments mutations synchronously (including dots), controls clock/rAF, and checks
preference changes, no-script/JavaScript-disabled visibility and fail-open inputs.
`node --test tests/motion/scroll-logic.test.ts tests/motion/scroll.test.ts` covers
curve boundaries, byte budget and the static `scroll-fixture.html` using actual Picture First
styles at all five screens and both preferences, scrolling, resize, live preferences,
fail-open geometry, event scheduling and omitted/disabled-script visibility.
This is not template or real generated-page evidence. Scroll template/generator
integration, directions and all-future-moving-part safety remain gaps. No template,
generator or SKN-PF-1 status is advanced by this fixture.
