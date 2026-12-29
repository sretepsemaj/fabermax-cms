---
kind: readme
domain: none
status: current
---

# Page shells

`BaseLayout.astro` sets the root theme variables and selects font stylesheets. Authenticated admin screens use `DEFAULT_SITE_THEME` regardless of the site or design. The bar linking to `/admin` contains only the translated FaberMax wordmark (fallback: FaberMax). The site's own name is the heading on admin Home, not the mark. Orion and the page slot remain. This is a presentation boundary, not a substitute settings object for the forms.

`admin/` loads the site's identity without composing site navigation or footer for that shell. There is no visitor layout branch; public routes return standalone Picture First documents. `AdminFrame.astro` and `admin/Mark.astro` give login, signup and Preview the fixed admin frame without loading authenticated chrome or offering Orion. Saved and validated-unsaved Preview isolate the complete visitor document in a sandboxed iframe. A visitor member bar belongs to the Picture First document, not this frame.
