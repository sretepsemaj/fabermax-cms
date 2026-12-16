---
kind: readme
domain: DES
status: current
---

# Picture First menu

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

DES-PRT-1/2: menu settings determine not only links but the gallery hierarchy and Home's fallback destination. Only this part reads those page fields. The header and footer consume top-level entries; content pages ask the menu to draw their related links.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-CMS-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 | `topLevelLinks`, `menuLabel`, `isGalleryChild`, `galleryChildren`, `homeFallback` derive entries and selections; `relatedPages` and `renderContentNavigation` supply the content-section row |
| `styles.ts` | Current | DES-SUB-1 | Related navigation styles, including hidden-title presentation |
