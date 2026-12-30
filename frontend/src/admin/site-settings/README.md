---
kind: readme
domain: none
status: current
---

# Site configuration

Site configuration holds identity, colours, fonts and search defaults.

| Entry | Clauses | Purpose |
|---|---|---|
| [admin/](admin/) | DES-LOOK-1..2, DES-SET-4 | Settings editor, palette controls, form parsing and authenticated API. |
| [core/](core/) | DES-SET-3 | Types and normalization for identity, palettes, themes and lettering. |
| [public/](public/) | DES-LOOK-1 | Read site settings for public pages. |

`/admin/site` selects `admin/SettingsScreen.astro`, which loads the Site form; the public page loader and Preview call `public/api.ts` for site settings.
