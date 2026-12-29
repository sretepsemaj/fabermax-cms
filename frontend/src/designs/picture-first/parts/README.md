---
kind: readme
domain: DES
status: current
---

# Picture First page parts

Shared page parts interpret settings once for all the visitor page types.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [header/](header/README.md) | Current | DES | Site name or logo, responsive header, Menu and gallery switch. |
| [footer/](footer/README.md) | Current | DES | Full settings-driven footer, including Home’s footer and reserved space. |
| [menu/](menu/README.md) | Current | DES | Derive navigation groups, labels, order and current-page state. |
| [look/](look/README.md) | Current | DES | Apply the site palette and local lettering when its own look is selected. |
| [escape.ts](escape.ts) | Current | — | Escape text and quoted HTML attributes for the parts. |

Templates call the header and footer parts around their own page bodies; `site.ts` applies the selected look.
