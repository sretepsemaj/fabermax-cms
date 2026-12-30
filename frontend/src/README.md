---
kind: readme
domain: none
status: current
---

# Frontend source

Astro routes connect CMS data and admin screens to the browser. The visitor drawing lives in `site/`.

| Entry | Clauses | Purpose |
|---|---|---|
| [pages/](pages/) | DES-ONE-1, DES-ADM-1 | URL entry points for visitor pages, account screens and the admin. |
| [middleware.ts](middleware.ts) | DES-SWT-3 | Set request context, handle access redirects and identify site members and demo visitors. |
| [env.d.ts](env.d.ts) | — | Type Astro request locals for membership and demo links. |
| [admin/](admin/README.md) | DES-ORG-1, DES-ORG-3 | Screens, CMS readers, actions and export adapters grouped by Home tile. |
| [site/](site/README.md) | DES-PKG-1, DES-ONE-1 | Visitor drawing rules and the portable Picture First renderer. |
| [layouts/](layouts/README.md) | DES-ADM-1..3 | Fixed admin documents and their shared FaberMax mark. |
| [components/](components/) | DES-ADM-2 | Reusable UI, including forms and the admin heading with its View site link. |
| [lib/](lib/) | — | Request context, API clients, URL helpers and admin session utilities. |
| [styles/](styles/) | — | Global stylesheet imported by the admin layouts. |

Visitor routes call `admin/pages/public/pictureFirst.ts`; admin routes delegate to the screen or action for the requested address.
