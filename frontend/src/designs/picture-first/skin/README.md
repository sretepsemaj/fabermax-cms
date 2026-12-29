---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/skin/

The skin holds the drawing’s shared styles and page-specific sheets as importable strings.

**Status:** Current  
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-PKG-1 | Assemble page styles, design tokens and shared header/footer functions. |
| [base.css.ts](base.css.ts) | Current | — | Base typography, layout and shared chrome styles. |
| [Content.css.ts](Content.css.ts) | Current | DES-CNT-1..2, DES-CON-2, DES-SID-1, DES-SUB-1 | Story scenes, reading layout, contact details and related links. |
| [Gallery.css.ts](Gallery.css.ts) | Current | DES-MOT-1 | Fading gallery stage and its normal-flow alternative. |
| [Home.css.ts](Home.css.ts) | Current | DES-MOT-1 | Home opening layout, layered slides and footer spacing. |
| [Media.css.ts](Media.css.ts) | Current | — | Responsive cover grid and gallery names on the collection index. |
| [Piece.css.ts](Piece.css.ts) | Current | DES-PCE-3 | Fit the whole picture and its details on a single piece page. |

Templates read `pictureFirst.styles` from `index.ts`; the media renderer also imports `Gallery.css.ts` for category pages.
