---
kind: readme
domain: DES
status: current
---

# frontend/src/site/read/

`route.ts` uses these readers to turn CMS records into page content for the drawing.

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [cms.ts](cms.ts) | Current | DES-CMS-1..3, DES-GAL-3, DES-HDR-3, DES-ORG-2, DES-TPL-5 | Translate public settings, pages and media into the site and gallery library; select Featured pictures. |
| [sections.ts](sections.ts) | Current | DES-ALL-2..3, DES-CON-1..2, DES-CRD-2..4, DES-MAP-2, DES-ONE-5, DES-ORD-1 | Map saved sections to ordered story pictures, text, links and contact details. |
| [gallery.ts](gallery.ts) | Current | DES-GAL-3 | Identify gallery pictures and resolve leaf-gallery grid addresses. |
| [home-photos.ts](home-photos.ts) | Current | DES-ALL-2, DES-HOM-1 | Resolve Home’s own slide list separately from the gallery library. |
| [page-photos.ts](page-photos.ts) | Current | DES-ALL-2, DES-MAP-3 | Resolve section pictures with dimensions and alt text; describe invalid data with `MappingError`. |
| [library.ts](library.ts) | Current | DES-CMS-3, DES-PKG-1, DES-TPL-2, DES-TPL-5 | Types for the pictures, pieces and documents a template can use. |
