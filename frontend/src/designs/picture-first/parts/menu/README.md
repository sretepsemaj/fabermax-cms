---
kind: readme
domain: DES
status: current
---

# Picture First menu

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

DES-PRT-1/2: menu settings determine not only links but the gallery hierarchy and Home's fallback destination. Only this part reads those page fields. `headerMenu` includes a parent’s published menu children by default. Explicit `show_children_as_dropdown: false` omits them from the wide and folded menus without losing the current parent, changing gallery selection, or changing the related row. The header uses the enabled public tree; the unchanged footer consumes original top-level entries; content pages ask the menu to draw their related links.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-CMS-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 | `topLevelLinks`, `menuLabel`, `isGalleryChild`, `galleryChildren`, `homeFallback` derive entries and selections; `relatedPages` and `renderContentNavigation` supply the content-section row |
| `header-menu.ts` | Current | DES-KEEP-1, DES-MNU-1..2, DES-PRT-1, DES-SUB-1 | Published menu groups, promoted orphans, accessible desktop toggle and indented folded list |
| `styles.ts` | Current | DES-MNU-2, DES-SUB-1 | Related navigation styles, including hidden-title presentation |
