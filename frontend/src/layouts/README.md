---
kind: readme
domain: none
status: current
---

# Page shells

These Astro layouts wrap admin screens, not the visitor drawing.

| Entry | Clauses | Purpose |
|---|---|---|
| [BaseLayout.astro](BaseLayout.astro) | DES-ADM-1, DES-ADM-3 | Fixed editing shell with the admin mark and Orion assistant. |
| [AdminFrame.astro](AdminFrame.astro) | DES-ADM-1, DES-ONE-2 | Minimal branded frame for account screens and the isolated Preview document. |
| [admin/](admin/) | DES-ADM-3 | Shared mark and the server-side config loader used by BaseLayout. |

Editing routes use `BaseLayout`; login, signup and Preview use `AdminFrame` without the editing tools.
