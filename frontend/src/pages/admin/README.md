---
kind: readme
domain: none
status: current
---

# Admin routes

`index.astro` (Home), `pages.astro`, `pages/` (the saved-page editor), `headerNav.astro`, `footer.astro`, `site.astro`, `site-profile.astro`, `media/`, `sites.astro` and `export.astro` use the shared admin shell and PageHeader. Media's rendered headings live in its feature components. View site opens Home except when the saved-page editor supplies its published path or draft Preview URL. `action/` and the `demo.ts` redirect are not screens.

`site-profile.astro` loads the full admin pages collection, distinguishing load failure from an empty list. Site Profile uses the Pages rows for existing pages; only a confirmed empty site gets suggestions. `action/site-profile/save.ts` writes the profile, not pages, even with a staged Orion proposal. Collections are preserved when the form does not edit them.

`preview.astro` authenticates before either operation. **GET** accepts a positive saved page ID and reads through the tenant's admin API; invalid or unavailable pages receive a not-found response. **POST** still checks unsaved content through the existing preview API. Neither saves. Both pass just that revision to Picture First, including drafts, and return noindex, private/no-store documents without member bars. `auth.astro` and `signup.astro` deliberately keep their pre-login site look and omit View site.
