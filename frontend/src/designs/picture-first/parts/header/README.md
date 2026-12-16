---
kind: readme
domain: DES
status: current
---

# Picture First header

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

DES-PRT-1/2: templates supply the current path and derived menu entries. The header owns the site name and logo (including the logo's image URL), Home branding and optional view switch. It composes the Menu part; `applyHeaderStyles` resolves the measured layout for either look without changing footer CSS. Font stacks come from Look, never from reading the raw theme.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-GAL-4, DES-HDR-1..2, DES-KEEP-1, DES-LOOK-3, DES-MNU-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 | `siteName`, `headerBrand`, `addressLogo`, `writtenName`; `sharedHeader` and `homeHeader` return HTML |
| `lettering.ts` | Current | DES-LOOK-3, DES-PRT-1 | `centeredHeader` and `ownHeaderCss` interpret layout, brand and link lettering |
| `settings.ts` | Current | DES-HDR-2, DES-KEEP-1 | Measured header dimensions, responsive lanes, typography and exact original-drawing choice |
| `styles.ts` | Current | DES-HDR-1, DES-SID-1 | Shared, Home, content and short-screen fragments, embedded at their original cascade positions |
| `view-switch.ts` | Current | DES-GAL-4 | `renderViewSwitch` and `viewSwitchStyles` supply an ordinary accessible anchor and its local CSS |
