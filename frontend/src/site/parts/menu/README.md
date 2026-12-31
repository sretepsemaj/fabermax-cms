---
kind: readme
domain: DES
status: current
---

# Picture First menu

The menu part turns saved page hierarchy and visibility into header links and related-page navigation.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-CMS-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 | Choose labels, ordered pages, gallery children and related-page links. |
| [header-menu.ts](header-menu.ts) | Current | DES-HDR-3, DES-KEEP-1, DES-MNU-1..2, DES-PRT-1, DES-SUB-1 | Group visible pages under their parents and render desktop dropdowns and folded lists. |
| [styles.ts](styles.ts) | Current | DES-MNU-2, DES-SUB-1 | CSS for related-page links and the visually hidden heading. |

`cms.ts` calls `headerMenu` for the header groups; the story and contact templates call `renderContentNavigation` for the row below the header.
