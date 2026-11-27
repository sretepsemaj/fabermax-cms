---
kind: readme
domain: DES
status: current
---

# frontend/tests/

Tests of the documented source roots, mirroring them. Policy is in [TESTING.md](../../TESTING.md).

**Status:** Current
**Spec:** [Five-screen page designs](../src/designs/designs.md)

Run from this folder: `node --test --test-concurrency=1 designs/picture-first/*.test.ts designs/picture-first/{templates,screens,skin,motion}/*.test.ts`.
Chromium is required; missing browsers fail rather than skip. All image fixtures are local.

Additional settings preparation tests run with `node --test features/siteConfig/core/normalize.test.ts features/siteConfig/admin/forms/siteConfigForm.test.ts`.

| Entry | Purpose |
|---|---|
| `features/siteConfig/core/normalize.test.ts` | DES-SET-1/2 identity normalization and production wiring |
| `features/siteConfig/admin/forms/siteConfigForm.test.ts` | DES-SET-1/2 saved form settings and admin controls |
| `designs/picture-first/site.test.ts` | DES-MAP-1..3, DES-PAG-1: published routing, fixture sections, isolated photos, fallbacks, typed sections and SEO precedence |
| `designs/picture-first/site-screens.test.ts` | DES-SCR-1, DES-MAP-2: mapped Mary About, Press and Contact, ten screen/motion cases, local images and below-fold text |
| `designs/picture-first/cms.test.ts` | DES-CMS-1, DES-CMS-2: Mary conversion, navigation, diagnostics and Featured selection |
| `designs/picture-first/cms-description.test.ts` | DES-CMS-3: exact descriptions, omitted keys and unchanged category HTML |
| `designs/picture-first/templates/page-head.test.ts` | DES-PAG-1 renderer context: all six optional APIs, escaped metadata, anchor prefixing and unchanged omitted context |
| `designs/picture-first/templates/content-flexible.test.ts` | DES-TPL-3 renderer extensions: zero through four pictures, exact paragraphs and contact trailing text |
| `designs/picture-first/templates/media-piece.test.ts` | DES-PCE-1..2: details, declarations, validation and neighbours |
| `designs/picture-first/templates/piece-screens.test.ts` | DES-PCE-3, DES-SCR-1: two Mary pictures, five screens, both motion settings, with and without JavaScript |
| `designs/picture-first/package.test.ts` | DES-PKG-1: embedded CSS and isolated imports |
| `designs/picture-first/templates/` | DES-TPL-1, DES-TPL-2: renderer contracts, escaping and optional details; DES-SCR-1: Mary five-renderer Chromium matrix and Home no-JS coverage |
| `designs/picture-first/screens/` | DES-SCR-1: registry, media resolution, stylesheet diagnostics and shared browser helper |
| `designs/picture-first/skin/` | DES-TPL-1: chrome escaping, palettes and reduced motion |
| `designs/picture-first/motion/` | DES-SCR-1: curves, clocks, scroll drivers and real-browser safety |
| `designs/fixtures/mary/` | Immutable CMS JSON and WebP assets |
