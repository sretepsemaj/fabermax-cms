---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

Portable Picture First package, including `renderMediaPiece`, `MediaPieceContent`,
`pieceNeighbours` and `mediaPieceTemplate` in templates/media; `Piece` includes an
optional readonly description. Picture page styling is isolated in skin/Piece.css.ts.

Portable Picture First package; the public response adapter now consumes it for explicitly opted-in sites. `renderSitePage` maps published CMS pages and gallery pieces, reporting unsupported data as Classic and absent paths as not found. It does not inspect page_design or activate a site. Callers own image and site-address callbacks. Home accepts one to six selected pictures without fabrication; `featuredPieces` selection is unchanged.

Section mapping reads saved values, never slot HTML/CSS/tree. Story pictures precede ordered text; unrepresentable ordering falls back explicitly. Page photos use a copied library and collision-free local IDs. `MappingError` denotes data incompatibility; renderer and callback failures propagate. SEO titles are selected separately from content headings. Optional PageHead and href context is forwarded to all renderers.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `public-head.ts` | Current | — | Pure public metadata precedence, pieces and canonical passthrough |
| `site.ts` | Current | DES-MAP-1 | renderSitePage portable routing, collection-aware galleries, explicit fallbacks and SEO title precedence |
| `sections.ts` | Current | DES-MAP-2 | Saved section values, ordered text/links/contact details, typed sections and compatibility checks |
| `page-photos.ts` | Current | DES-MAP-3 | Isolated pagePhotos resolution, dimensions and alt priority; MappingError |
| `cms.ts` | Current | DES-CMS-1..3 | Translate public CMS data, preserve nonblank descriptions and select Featured pictures |
| `library.ts` | Current | DES-CMS-3, DES-PKG-1, DES-TPL-2 | Portable picture and document types |
| [motion/](motion/README.md) | Current | DES | Pure curves and standalone browser drivers |
| [screens/](screens/README.md) | Current | DES | Five-screen registry, resolution and style checks |
| [skin/](skin/README.md) | Current | DES | Embedded CSS and shared chrome |
| [templates/](templates/README.md) | Current | DES | Page renderers and content contracts |
