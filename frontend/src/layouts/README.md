---
kind: readme
domain: none
status: current
---

# Page shells

These Astro layouts wrap admin screens, not the visitor drawing.

| Entry | Clauses | Purpose |
|---|---|---|
| [BaseLayout.astro](BaseLayout.astro) | DES-ADM-1, DES-ADM-3, DES-APP-2..3 | Editing shell in the FaberMax site's look, with the admin mark and Orion assistant. |
| [AdminFrame.astro](AdminFrame.astro) | DES-ADM-1, DES-APP-1..3, DES-ONE-2 | Login and signup inside the FaberMax site's header and footer, or a plain bar when the look fails; the admin bar around the isolated Preview document. |
| [admin/](admin/) | DES-ADM-3, DES-APP-2 | Shared mark (the FaberMax site's logo or the word) and the server-side config loader used by BaseLayout. |

Editing routes use `BaseLayout`; login, signup and Preview use `AdminFrame` without the editing tools. Both read the FaberMax site's look from `GET /api/public/v1/app-look`, the default site on every address, through [admin/home/appLook.ts](../admin/home/appLook.ts).
