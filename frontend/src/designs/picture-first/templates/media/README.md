---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/media/

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-GAL-1, DES-MOT-1, DES-PCE-1..3, DES-TPL-1..2, DES-TPL-5, DES-TTL-1 | Gallery and picture page declarations and rendering |

`mediaPieceTemplate` declares Media/piece with required `image`, `backLabel`, `backPath`
string slots. `MediaPieceContent` is its portable input. `renderMediaPiece(site, library,
content, imageUrl, pieceUrl, askUrl, currentPath?)` returns a complete document;
callers own URLs. `pieceNeighbours(library, id)` returns original previous/next
same-category pieces in library order, without wrapping. Unknown IDs and missing
pieces are errors. Details preserve artist text in size, medium, price, description
order; empty details still have a page. `backPath` must be an absolute site path.
