---
kind: readme
domain: DES
status: current
---

# Site Profile

**Status:** Current
**Spec:** [The admin](../../../designs/designs.md#the-admin)

| Entry | Purpose |
|---|---|
| `api.ts` | Authenticated profile reads and replacement |
| `components/` | Profile form and empty-site suggestions |
| `controllers/` | Staged profile display and empty-site redraws |
| `starterPageDisplay.ts` | Localized suggestion labels and paths |

`components/SiteProfilePage.astro` shows the same read-only rows as Pages when the site has pages, and a load error if the collection is unavailable. Only a confirmed empty site renders `SiteProfileStarterPagesSection.astro` and its suggestion template. Suggestions use the saved business type on the server and localized labels and paths, without invented editor links.

`controllers/displayController.ts` binds a renderer only to that suggestion section. Initial/staged Orion state, focus, storage, Orion state events and manual type changes have no actual-page rows to redraw. Other staged field and status updates remain active. The form submits to `/admin/action/site-profile/save`, which reads and replaces the profile only; proposed default pages are not page commands.
