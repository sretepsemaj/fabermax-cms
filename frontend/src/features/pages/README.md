---
kind: readme
domain: DES
status: current
---

# Page features

This feature connects CMS pages to the admin editor and the public drawing.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs/designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [core/](core/) | Current | — | Page types, normalization, template metadata and address rules. |
| [admin/](admin/README.md) | Current | DES-ADM-2, DES-ALL-2 | Authenticated page loaders, editor forms, lists and drawing notices. |
| [public/](public/README.md) | Current | DES-ALL-1..2, DES-ONE-1 | Load CMS data, draw the requested page and handle missing or failed drawings. |
| [sections/](sections/) | Current | DES-ALL-3, DES-ONE-2, DES-ORG-4 | The section editor builds fields for drawn sections and round-trips stored undrawn cards without editing their values. |
| [templates/](templates/) | Current | DES-ALL-3 | Supported section definitions and defaults for the editor; media page controls and serialization. |

Astro routes call the `admin/` loaders or `public/` adapter. Visitor page renderers live in `designs/picture-first/`, not in this feature’s `templates/`.
