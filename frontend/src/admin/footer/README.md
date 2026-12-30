---
kind: readme
domain: none
status: current
---

# Footer settings

Footer settings control the visitor footer, including the one on Home.

| Entry | Clauses | Purpose |
|---|---|---|
| [admin/](admin/) | DES-FTR-1 | Authenticated API, loader, editor sections and save payload. |
| [core/](core/) | DES-PRT-1 | Footer types and normalization. |
| [public/](public/) | DES-FTR-1, DES-FTR-3 | Fetch footer settings for rendering. |

`/admin/footer` selects `admin/FooterScreen.astro` to load the editor; `admin/pages/public/pictureFirst.ts` reads the public settings for the drawing.
