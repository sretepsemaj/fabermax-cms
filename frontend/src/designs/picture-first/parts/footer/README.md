---
kind: readme
domain: DES
status: current
---

# Picture First footer

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

`sharedFooter` and `homeFooter` use the same footer settings, derived logo, written name and menu. Full settings supply the footer’s own tagline; absent or legacy name-only options keep the old markup and identity tagline. Home shows links only, including on doorways and own-picture Home. The neutral `picture-first` preservation values are listed in the [operator instructions](../../../../../../backend/README.md#preserve-an-existing-picture-first-publication).

The four historical Classic keys share their delivered geometry. The opt-in layouts centre the groups, tighten the lanes, separate columns, or lead with a larger brand. Explicit name, width, brand arrangement and link grouping take priority over Classic branch defaults, including in brand-led navigation (twice the selected logo height). The footer inherits the existing look; it does not apply stage-2 theme controls.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-FTR-1..2, DES-HDR-1, DES-KEEP-1, DES-PKG-1, DES-PRT-1 | Settings interpretation, shared/compact HTML and legacy call compatibility |
| `configured-styles.ts` | Current | DES-FTR-1 | Named-screen geometry for settings-driven layouts |
| `styles.ts` | Current | — | Shared, Home and content-page footer CSS fragments |
