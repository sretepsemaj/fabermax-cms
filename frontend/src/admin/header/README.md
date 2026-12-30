---
kind: readme
domain: none
status: current
---

# Header navigation

This feature owns the controls and data for the visitor header.

| Entry | Clauses | Purpose |
|---|---|---|
| [admin/](admin/) | DES-HDR-2 | `HeaderScreen.astro` loads the settings form; `menu/` provides the Pages screen's Menu card and API. |
| [core/](core/) | DES-PRT-1 | Settings types, defaults and normalization. |
| [public/](public/) | DES-HDR-2 | Read the public header configuration. |

`pages/admin/headerNav.astro` loads the editor; the public page adapter reads the settings and passes them to the drawing.
