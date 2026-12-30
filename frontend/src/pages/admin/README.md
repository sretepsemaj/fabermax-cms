---
kind: readme
domain: none
status: current
---

# Admin routes

Astro maps these files to `/admin` screens, actions and redirects.

| Entry | Clauses | Purpose |
|---|---|---|
| [index.astro](index.astro) | DES-ADM-1..3 | Admin Home with site heading, navigation tiles and operator tools. |
| [auth.astro](auth.astro) | DES-ADM-1 | Login form in the fixed frame. |
| [signup.astro](signup.astro) | DES-ONE-2 | Signup form without authenticated editing tools. |
| [action/](action/) | — | Endpoints for form submissions and admin operations. |
| [demo.ts](demo.ts) | — | Set demo cookies and redirect to Home. |
| [export.astro](export.astro) | DES-ALL-4 | Publish checks, repository, custom domain and last publish details. |
| [footer.astro](footer.astro) | DES-FTR-1 | Load footer settings and display the footer editor. |
| [headerNav.astro](headerNav.astro) | DES-HDR-2 | Load header settings and display the header editor. |
| [media/](media/) | DES-SET-3 | Browse, upload and edit site pictures. |
| [pages.astro](pages.astro) | DES-ADM-4 | List pages and offer page creation and menu editing. |
| [pages/](pages/) | DES-ADM-2 | Load the editor for an individual saved page. |
| [preview.astro](preview.astro) | DES-ONE-2, DES-ADM-2 | Draw a saved page or validated form revision without publishing it. |
| [site-profile.astro](site-profile.astro) | DES-ADM-4 | Edit the business profile; show actual pages or empty-site suggestions. |
| [site.astro](site.astro) | DES-SET-3..4 | Site identity, look, palette, lettering and search settings. |
| [sites.astro](sites.astro) | — | List accessible sites and create demo links. |

These routes connect requests to [admin groups](../../admin/README.md). Routes pass redirects and other responses back to Astro; screen components own the layouts and forms.
