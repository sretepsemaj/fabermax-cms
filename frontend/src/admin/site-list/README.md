---
kind: readme
domain: none
status: current
---

# Site list and demo invites

| Under [admin/](admin/) | Called by |
|---|---|
| `loadSiteList.ts`, `SiteListScreen.astro` | `/admin/sites` loads accessible sites and handles the form that creates a demo invite. |
| `components/` | The list renders the invite form and the one-time link result. |
| `actions/` | The auth switch and stage endpoints handle site choices made in the list. |
| `demo.ts`, `demoLink.ts` | `/admin/demo` saves invite cookies; middleware reads them to direct demo visitors to signup. |
| `siteUnavailable.ts` | Middleware returns this document when an account cannot open the requested site's admin. |
