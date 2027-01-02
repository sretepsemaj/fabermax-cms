---
kind: readme
domain: DES
status: current
---

# frontend/src/site/page-kinds/home/

Home can draw Featured pictures, an owner’s photo sequence or one to four linked doors.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-ORG-2, DES-PRT-2, DES-TPL-1, DES-TPL-5 | Declare the Home template, render Featured slides and dispatch own-photo slides. |
| [own.ts](own.ts) | Current | DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-PRT-2 | Render selected photos with optional words and their own slideshow clock. |
| [doors.ts](doors.ts) | Current | DES-CRD-6..7, DES-FTR-3, DES-HOM-2..3, DES-PRT-2 | Resolve and render still picture doors with titles and action links, placed under the header as the section's Doors position says. |

`route.ts` calls the Home renderer for slides or `renderDoorways` for doors; each version uses the Home header and shared footer.
