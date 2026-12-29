---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/motion/

These modules describe when pictures and words appear and supply scripts that run inside the drawn page.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [clock.ts](clock.ts) | Current | DES-MOT-1 | Featured Home slideshow clock and two-layer cross-fade. |
| [own-clock.ts](own-clock.ts) | Current | DES-HOM-1, DES-MOT-1 | Clock for Home’s own photos, including manual advance with reduced motion. |
| [curve.ts](curve.ts) | Current | DES-MOT-1 | Validated timing curves for picture and word transitions. |
| [handover.ts](handover.ts) | Current | DES-MOT-1 | Calculate the opacity of adjacent gallery frames and Home slides. |
| [media-index.ts](media-index.ts) | Current | — | Browser script for labels on gallery covers. |
| [scroll.ts](scroll.ts) | Current | DES-MOT-1 | Scroll-driven gallery handover and story/contact script. |

Home imports the clocks; the media templates embed the gallery scroll and cover scripts.
