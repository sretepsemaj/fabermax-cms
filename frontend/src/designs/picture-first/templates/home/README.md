---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/home/

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-PRT-2, DES-TPL-1, DES-TPL-5 | Public declarations and rendering |
| `doors.ts` | Current | DES-FTR-3, DES-HOM-2..3, DES-PRT-2 | Strict independent photo/link resolution and static one-to-four door rendering with Home chrome, centred text-colour title and accent action |
| `own.ts` | Current | DES-FTR-3, DES-HOM-1, DES-MOT-1, DES-PRT-2 | OwnHomeContent/OwnHomeSlide, isolated optional words, responsive styles and rendering |

All three renderers place the shared footer after the opening grid. Featured and own pictures keep their first viewport; doorways retain their natural height, including multiple screens of doors. An inert, invisible row reserves the space that wrapped links used to occupy. Only the full footer is accessible.

Featured callers retain their validation, stage markup, payload and script bytes.
The ownPictures branch takes already resolved src/alt/dimensions, with independent optional
title and label. It draws no absent words or reserved space, no captions or per-item links.
Its reduced-motion-only Next picture button is enabled only with JavaScript; the first frame
and Home link remain usable without it. Named evidence is indexed only in frontend/tests/README.md.
