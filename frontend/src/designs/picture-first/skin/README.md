---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/skin/

**Status:** Current

`SkinSite.menu` carries the header’s public two-level menu. `nav` remains the unchanged top-level list consumed by the footer and original header.
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `Content.css.ts` | Current | DES-CNT-1..2, DES-CON-2, DES-SID-1, DES-SUB-1 | Embedded stylesheet text |
| `Gallery.css.ts` | Current | DES-MOT-1 | Category-only compact normal flow and enhanced single sticky stack |
| `Home.css.ts` | Current | DES-MOT-1 | Viewport-high opening grid with an inert row reservation; the full footer scrolls in normal flow. Two co-located picture layers; second hidden without enhancement or with reduced motion |
| `Media.css.ts` | Current | — | Embedded stylesheet text |
| `Piece.css.ts` | Current | DES-PCE-3 | Isolated picture page CSS text, exposed as pictureFirst.styles.Piece; whole image with screen custom media and svh |
| `base.css.ts` | Current | — | Embedded stylesheet text |
| `index.ts` | Current | DES-PKG-1 | Tokens, assembled styles and compatibility references to functions in the header and footer parts |

`pictureFirst.sharedHeader(site, currentPath?, { href, all }?)` preserves its complete output
when the third argument is omitted. Only gallery/grid renderers supply it. The ordinary anchor
follows all links and Menu, outside details. Switch CSS belongs to those documents, not to
`base.css.ts` or `Home.css.ts`; the light-only theme and existing nav colours remain unchanged.
