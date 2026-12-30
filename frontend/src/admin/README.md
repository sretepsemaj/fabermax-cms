---
kind: readme
domain: none
status: current
---

# Admin screens

[Astro routes](../pages/admin/README.md) select a screen or action here. Where present, `admin/` handles editing, `core/` defines CMS values, and `public/` reads data for the [visitor drawing](../site/README.md).

| Group | Caller and purpose |
|---|---|
| [home/](home/README.md) | `/admin` displays the ordered tiles from `tiles.ts`; account routes use the login and signup screens and handlers. |
| [site-profile/](site-profile/admin/README.md) | `/admin/site-profile` edits the business profile and shows its pages. |
| [site-settings/](site-settings/README.md) | `/admin/site` edits identity, colours, fonts and search settings. |
| [media/](media/README.md) | `/admin/media/images` and its editor browse, upload and edit pictures. |
| [pages/](pages/README.md) | Page list, editor and Preview routes; public routes use its CMS adapter. |
| [header/](header/README.md) | `/admin/headerNav` edits navigation; the Pages screen uses its menu card. |
| [footer/](footer/README.md) | `/admin/footer` edits the site's footer. |
| [publish/](publish/README.md) | `/admin/export` shows publishing and domain controls; the backend calls the snapshot checker and stages export routes. |
| [site-list/](site-list/README.md) | `/admin/sites` lists sites, switches between them and issues demo links; `/admin/demo` receives the invite. |
| [orion/](orion/) | Shared assistant used by the admin layout and the Home, profile, header and settings workflows. |
| [i18n/](i18n/) | Home uses the admin language control; its form posts to the language action. |
