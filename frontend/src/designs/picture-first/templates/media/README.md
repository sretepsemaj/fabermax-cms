---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/media/

Media templates draw collections, galleries and individual works, including the still grid for a gallery.

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-GAL-1..2, DES-GAL-4, DES-LNK-1, DES-MOT-1, DES-PCE-1..3, DES-PRT-2, DES-TPL-1..2, DES-TPL-5, DES-TTL-1 | Declare and draw the gallery index, gallery category and individual picture with neighbour links. |
| [all.ts](all.ts) | Current | DES-GAL-3..5, DES-PRT-2 | Render the still whole-picture grid with its own metadata and column rules. |
| [header.ts](header.ts) | Current | DES-GAL-2, DES-LNK-1 | Render the optional gallery introduction and its labelled links. |
| [view-switch.ts](view-switch.ts) | Current | — | Re-export the gallery switch and CSS from the header part. |

`site.ts` calls the media renderers; they use shared page parts and the gallery heading helpers.
