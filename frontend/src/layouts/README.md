---
kind: readme
domain: none
status: current
---

# Page shells

`BaseLayout.astro` sets the root theme variables and selects font stylesheets. Authenticated admin screens use `DEFAULT_SITE_THEME` regardless of the site or design. Only the site name appears in the bar linking to `/admin`; Orion and the page slot remain. This is a presentation boundary, not a substitute settings object for the forms.

`admin/` loads the site's identity without composing site navigation or footer for that shell. `public/` composes the visitor shell. Login and signup retain their pre-login site look; both kinds of authenticated Preview retain the visitor drawing. The public AdminBar and DemoBar are distinct from the admin's own bar.
