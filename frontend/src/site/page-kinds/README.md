---
kind: readme
domain: DES
status: current
---

# frontend/src/site/page-kinds/

Page types combine portable content with the shared parts to draw a visitor document.

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [home/](home/README.md) | Current | DES | Featured and own-photo slideshows and the static doorway layout. |
| [media/](media/README.md) | Current | DES | Collection index, fading gallery, still grid and individual picture pages. |
| [content/](content/README.md) | Current | DES | Story rendering for CMS content and contact pages, plus the standalone contact API. |
| [not-found.ts](not-found.ts) | Current | DES-ALL-1, DES-LOOK-1, DES-LOOK-3, DES-PKG-1, DES-PRT-2, DES-SCR-1 | Draw the missing-address page or its chrome-free fallback for live and export callers. |
| [index.ts](index.ts) | Current | — | Collect the six named Home, media and content template declarations. |
| [template-contract.ts](template-contract.ts) | Current | — | Define template requirements and validate input shape. |
| [page-head.ts](page-head.ts) | Current | DES-LNK-1, DES-PAG-1..2 | Apply page metadata, language and address callbacks to a document. |
| [title.ts](title.ts) | Current | DES-TTL-1 | Styles for a title that stays accessible when hidden from sight. |

`route.ts` selects the Home, media or content renderer. The adapters call the not-found renderer for a missing address.
