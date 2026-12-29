---
kind: readme
domain: DES
status: current
---

# Site Profile

Site Profile pairs business settings with the Pages list, or starter suggestions when a site has no pages.

**Status:** Current
**Spec:** [The admin](../../../designs/designs.md#the-admin)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [api.ts](api.ts) | Current | — | Authenticated profile reads and replacement. |
| [components/](components/) | Current | DES-ADM-4 | Profile form, shared page list and starter suggestions. |
| [controllers/](controllers/) | Current | DES-ADM-4 | Update the staged profile display and its empty-site suggestions. |
| [starterPageDisplay.ts](starterPageDisplay.ts) | Current | DES-ADM-4 | Localize starter labels and paths for the form and browser controller. |

`pages/admin/site-profile.astro` supplies pages to `SiteProfilePage`, which imports the same `PageListSection` as Pages.
