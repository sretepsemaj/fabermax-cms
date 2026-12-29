---
kind: readme
domain: DES
status: current
---

# Picture First footer

The footer part interprets saved footer settings and draws the same footer across page types.

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-FTR-1, DES-FTR-3, DES-HDR-1, DES-KEEP-1, DES-PKG-1, DES-PRT-1 | Resolve footer visibility, render its contents and apply the selected layout. |
| [configured-styles.ts](configured-styles.ts) | Current | DES-FTR-1 | Responsive CSS for the configured footer arrangement. |
| [styles.ts](styles.ts) | Current | DES-FTR-3 | Shared footer fragments for the base, Home and content sheets. |

Page templates call `sharedFooter`; Home also calls `homeRowSpace` to reserve space in its opening layout.
