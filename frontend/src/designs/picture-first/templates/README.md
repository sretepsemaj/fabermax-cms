---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/

All six renderers accept optional last `options: { head?, href? }`. `pageContext`
adds escaped metadata immediately after the viewport and transforms only generated
site-path anchors, after renderer validation and active-navigation selection.
It does not process stored HTML, image URLs, scripts or external destinations.
Image callbacks remain caller-owned. Omitted, undefined and empty options preserve
the previous document byte for byte. CMS routing and SEO title selection are not
yet implemented.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [content/](content/README.md) | Current | DES | Story and Contact |
| [home/](home/README.md) | Current | DES | Clock-driven Home |
| `index.ts` | Current | — | Public declarations and rendering |
| [media/](media/README.md) | Current | DES | Gallery index, category and portable picture page (renderMediaPiece, pieceNeighbours, MediaPieceContent, mediaPieceTemplate) |
| `page-head.ts` | Current | — | Optional PageHead/PageOptions and generated-document context shared by all six renderers |
| `template-contract.ts` | Current | — | Template declarations and shallow validation |
