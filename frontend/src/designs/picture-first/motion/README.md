---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/motion/

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `clock.ts` | Current | DES-MOT-1 | Two reusable loaded Home layers, 8-second wall-clock driver |
| `curve.ts` | Current | DES-MOT-1 | Immutable validated legacy and complementary flow curves |
| `handover.ts` | Current | DES-MOT-1 | Pure galleryFrame/homeFrame and shared serialized kernels |
| `media-index.ts` | Current | — | Gallery cover motion |
| `scroll.ts` | Current | DES-MOT-1 | Isolated gallery export; unchanged default story/contact driver |

## Flow timing and executed evidence

Gallery travel is `-track.top / viewportHeight`, one screen-height step per painting.
Layer `i` samples local progress `0.2 + 0.8 * (travel - i)`. The picture's
`[0, .2]` and `[.8, 1]` ramps complement its neighbours; its `[.2, .8]`
plateau is 60% of local travel (75% of a scroll step). Words run only within
`[.3, .7]`. The single track is `(paintingCount + 1)` screen heights, including
the sticky stage; the last painting fades out before the footer. Incoming layers
follow outgoing layers in DOM/paint order. CSS normal flow is the default;
only the gallery driver plus no-preference media query enable the stack.

Home selects `floor(now / 8000)` modulo slide count and cross-fades from the
previous painting during the first 20% of each slot, including wraparound.
One picture is always still. Each reusable layer has detached, preloaded image
buffers: only complete images with nonzero natural width enter a hidden layer.
Until an incoming buffer loads, the loaded visible picture stays. Reduced motion
selects the first painting and cancels the clock loop. Gallery has no idle loop.

Executed with `node --test` from `frontend/tests`:
- `designs/picture-first/motion/handover.test.ts`: dense handovers, exact boundaries,
  wraparound, plateaus, exclusive words, invalid inputs, single/reduced modes.
- `designs/picture-first/motion/curve.test.ts`: both validated immutable curves.
- `designs/picture-first/motion/scroll.test.ts`: legacy behavior and gallery
  resize, scroll coalescing and absence of idle animation work.
- `designs/picture-first/motion/clock.test.ts`: deterministic jumps, delayed image
  delivery, two-layer browser sampling, live preferences and malformed payloads.
- `designs/picture-first/motion/dimensions.test.ts`: hidden loaded replacements,
  dimension validation and dimensionless legacy payloads.

Measured UTF-8 driver sizes: legacy scroll 1,562 bytes, gallery scroll 1,782 bytes,
Home clock 3,330 bytes. Limits remain strictly below 2,000 / 4,000 bytes.
