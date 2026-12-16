---
kind: readme
domain: DES
status: current
---

# Picture First footer

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

DES-PRT-1/2: `sharedFooter` uses the already-derived written name, tagline and menu. `homeFooter` draws only the existing `nav.h-foot`. Neither reads header, menu or theme settings.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-HDR-1, DES-PKG-1, DES-PRT-1 | `footerDisplay` derives the existing name visibility option; `sharedFooter` and `homeFooter` return HTML |
| `styles.ts` | Current | — | Shared, Home and content-page footer CSS fragments |
