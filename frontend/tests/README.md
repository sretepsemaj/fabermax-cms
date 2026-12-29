---
kind: readme
domain: DES
status: current
---

# frontend/tests/

**Status:** Current  
**Spec:** [Five-screen page designs](../src/designs/designs.md)

Tests mirror the source folders. See [testing policy](../../TESTING.md) for the project-wide commands. Run a named test from `frontend` with `node --test tests/<path>`. Browser tests require Playwright and Chromium; missing tools are failures, not skips.

## Mary's drawing (DES-ORG-5)

`designs/picture-first/mary-fingerprint.test.mjs` checks `designs/fixtures/mary/drawn.json` without writing it. Each entry is a SHA-256 of complete bytes; both maps are sorted by their public address or relative artifact path. If a difference is unexpected, investigate the named pages and files. For a **deliberate design change**, run this command from `frontend` and commit `drawn.json` in the **same commit** as the change:

```
npm run mary:fingerprint
```

The command and test both call `support/mary-fingerprint.mjs`. They require the frontend and Python backend dependencies. They work offline in a disposable current frontend with a temporary HOME, caches and backend. Only the command writes the expectation. Neither changes the Mary JSON or images.

- **Visitor:** read a fresh `cms-live.json`, with raw site, pages and media, empty header and footer `{show_site_name:true}`. `support/mary-pages.mjs` supplies the API and copy-store boundaries. Vite uses `ssrLoadModule`, `configFile:false`, `envFile:false`, base `/`, a temporary cache and middleware mode with watch, WebSocket and HMR disabled. Draw ordinary visitor requests at `https://static.example` without trailing slash except `/`, without an admin/demo bar. Check production `requiredPictureFirstPaths` against published CMS pages, eligible pictures and served gallery `/all` grids. Draw the missing `/404.html` as a 404. Each live result must equal the production export response at the same URL and context.
- **Static export:** `support/mary-export.py` reads a separate fresh clone, sets `site_config.identity.page_design` to `picture_first`, uses published pages, fixture media, empty `site_profile` and `header_nav`, the same footer and no redirects. Stage every media URL from the local same-basename Mary WebP or, if absent, the lexicographically first WebP. Run `write_export_snapshot_files`, `build_static_astro_export` and `shape_static_export_repo` with origin `https://static.example`, base `/folio` and run ID `mary-fingerprint`. Astro uses the production configuration via a relative config path with writable caches. Hash every regular file in the final repository, including pages, grids, pictures, 404, media, README, `.nojekyll` and export manifest.
- **Calendar:** snapshot and repository timestamps are `2000-01-01T00:00:00+00:00`. In drawing and build subprocesses `support/mary-calendar.mjs` fixes no-argument JavaScript Date construction to `2000-01-01T00:00:00.000Z` in UTC. `Date.now()`, performance and timeout clocks still advance. No output is stripped or rewritten before hashing.

## Drawing tests

Paths in this table are under `designs/picture-first/` unless indicated otherwise. The fingerprint checks complete Mary output; focused tests specify what should happen with other content and settings.

| Entry | Purpose |
|---|---|
| `cms.test.ts`, `cms-description.test.ts`, `site.test.ts`, `mary-live.test.ts` | Published routing, Featured selection, descriptions, CMS sections, local images and page identity. |
| `templates/`, `skin/` | Template contracts, escaping, story/contact details, piece neighbours, metadata, chrome and styles. `templates/cms-screens.test.ts` also exercises the `cms.json` fixture. |
| `screens/`, `motion/`, `templates/flow-screens.test.ts` | Screen definitions and stylesheet resolution; handover, scrolling, clock, reduced motion and no-JavaScript geometry with local images. |
| `content-reading.test.ts`, `content-reading-screens.test.ts` | Split About and Selected press, related navigation, readable prose, scenes, contact details and layout at five sizes. |
| `contact-sections.test.ts`, `picture-order.test.ts`, `page-title.test.ts` | Mapping and validation, immutable inputs, saved order, four-picture limit and title on/off without losing SEO, sections or introductions. |
| `draws.test.ts`, `failure.test.ts`, `not-found.test.ts`, `package.test.ts` | Capability mirror and projections, structured errors, missing pages and portable package boundary. |
| `home-gallery.test.ts`, `home-gallery-screens.test.ts` | First nonempty own strip, Featured fallback, count limits, empty categories, name-only links, image order and screen/motion cases. |
| `collection-header.test.ts`, `gallery-all.test.ts`, `gallery-all-screens.test.ts` | Gallery titles and links, grid route eligibility, escaped view switches, detail navigation, tiles and accessible geometry. |
| `doorways-grid.test.mjs` | Strict doorway data, empty choices, one through four doors, both looks, prefixed export, five screens, motion and script settings, tile order and Back. |
| `parts-ownership.test.mjs`, `parts-documents.test.mjs` | Settings ownership and shared chrome in site, export, missing pages and the standalone contact API. |
| `own-look.test.mjs`, `own-look-screens.test.mjs` | Default and own look, safe palettes, packaged font catalogue and licences, typography and header geometry. |
| `header-menu.test.mjs`, `footer.test.mjs`, `home-footer.test.mjs` | Menu and branding switches, partial/full/disabled footers, every Home kind, content and geometry. |
| `keep-documents.test.mjs`, `../../support/keep-db.py` | Run the real keep command on disposable original and split menus, reload saved fields and exercise live/export documents. |
| `story-choices.test.mjs`, `picture-split.test.mjs`, `story-words.test.mjs` | Independent story choices, legacy fallback, word colours and layout, visitor/Preview/export agreement. |
| `sentence-links.test.ts` | Strict inline tokens and escaping through every paragraph path. |
| `../single-design.test.mjs` | One public drawing and superseded-clause documentation. |

## Adapters and editing

| Entry | Purpose |
|---|---|
| `features/pages/public/one-design.test.mjs`, `pictureFirst.test.ts` in the same folder | Draw published Mary content across stored design values and check the real visitor route boundaries. |
| `features/pages/public/pictureFirst-{copies,regressions,reasons}.test.mjs`, `support/picture-first-copies.mjs` | Exercise the public adapter with offline CMS and copy-store boundaries: access, failure recovery, draft reservation, ordering and diagnostics. |
| `features/pages/public/pictureFirst-seo.test.mjs`, `pictureFirst-admin-bar.test.ts` | Routed SEO facts, escaping and visitor/member chrome. |
| `features/export/` | Export checker, strict error details, gallery paths, real static artifacts and browser checks (including local fonts). |
| `features/pages/admin/admin-boundary.test.mjs`, `profile-pages.test.mjs`, `one-design.test.mjs` | Compiled screens and actions, fixed admin look and translations, page lists, framed Preview, access checks and submitted edits. |
| `features/pages/admin/story-card.test.mjs`, `story-card.astro.txt`, `fixtures/story-card-media/` | Styled story editor with actual form controls, image selection/upload/removal, validation, save, reorder, undo and reload. Authored fixture routes import the current components. |
| `features/pages/admin/draws-editor.test.mjs`, `support/draws-editor.mjs` | Compile EditPage with current backend layout metadata, operate it in Chromium and submit through the real update action. Checks recursive controls, saved values, legacy items and independent story choices. |
| `features/pages/admin/story-words.test.mjs`, `doorways-grid-editor.test.mjs`, `page-title-editor.test.ts`, `picture-limit-editor.test.ts` | Dedicated editor controls, persisted changes, capacity, validation and guarded edits. |
| `features/pages/admin/drawing-notices.test.mjs`, `support/drawing-admin.mjs` | Read-only diagnostics on compiled editors and lists; escaped guidance, repair, copy dates and shared loads. |
| `features/siteConfig/` | Compiled own-look/settings forms, save boundaries, palette and font controls; settings-stage tests audit offered fields against the spec. |
| `designs/fixtures/mary/` | CMS inputs, local WebPs and the single refreshable `drawn.json`. |
