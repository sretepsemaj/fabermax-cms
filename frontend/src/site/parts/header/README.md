---
kind: readme
domain: DES
status: current
---

# Picture First header

This part draws the linked site name or logo, the menu and the optional gallery switch.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-GAL-4, DES-HDR-1..2, DES-KEEP-1, DES-LOOK-3, DES-MNU-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 | Resolve the site brand and addresses and render the Home and shared headers. |
| [settings.ts](settings.ts) | Current | DES-HDR-1..2, DES-KEEP-1 | Translate layout, dimensions, border and lettering settings to responsive styles. |
| [lettering.ts](lettering.ts) | Current | DES-LOOK-3, DES-PRT-1 | Choose name alignment and lettering rules for the site’s own look. |
| [styles.ts](styles.ts) | Current | DES-HDR-1, DES-SID-1 | Base, Home, content and short-screen header CSS fragments. |
| [view-switch.ts](view-switch.ts) | Current | DES-GAL-4 | Render the accessible gallery/grid toggle link and its styles. |

Home templates call `homeHeader`; other page templates call `sharedHeader`. The shared styles in `style/` import the header CSS fragments.
