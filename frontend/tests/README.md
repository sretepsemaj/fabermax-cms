---
kind: readme
domain: DES
status: current
---

# Frontend tests

**Status:** Current  
**Spec:** [Five-screen page designs](../src/site/designs.md)

Start with the layer you want to check. See the [testing policy](../../TESTING.md) for project commands and dependencies.

| Entry | Purpose |
|---|---|
| [site/](site/) | Portable visitor drawing, screen geometry and complete Mary output. |
| [admin/](admin/) | CMS adapters, editing screens, submitted values and static publishing. |
| [organization/admin-groups.test.mjs](organization/admin-groups.test.mjs) | Map Home groups and routes, check directory names and locate obsolete references. |
| [organization/no-dead-files.test.mjs](organization/no-dead-files.test.mjs) | DES-ORG-4 source reachability and local import resolution, with synthetic counterexamples. |
| [fixtures/](fixtures/) | Local pictures for the story-card chooser, replacement and upload flows. |
| [support/](support/) | Shared test apps, data loaders, isolated API doubles and fingerprint helpers. |

## Drawing and fixtures

| Entry | Purpose |
|---|---|
| [mary-fingerprint.test.mjs](site/mary-fingerprint.test.mjs) | Compare Mary’s drawn pages and pictures and the complete static export with [drawn.json](site/fixtures/mary/drawn.json) (DES-ORG-5). |
| [site-fingerprints.test.mjs](site/site-fingerprints.test.mjs) | Compare Joyce's and Wendy's drawn pages and complete static export with each site's `drawn.json`, drawn from `fixtures/<site>/site.json` with its real header and footer. |
| [doors-position-screens.test.mjs](site/doors-position-screens.test.mjs) | DES-CRD-7 on Joyce's Home: Same as site unchanged, Centre and Low move the doors on laptop and tablets but not phones, at five screens; exports carry the choice. |
| [site/fixtures/](site/fixtures/) | Mary’s CMS inputs and local WebPs; Joyce's and Wendy's live-data copies (`site.json`) and fingerprints; shared picture-section count cases. |
| [route.test.ts](site/route.test.ts), [read/](site/read/) and [parts/](site/parts/) | Addresses, CMS mapping, saved section order and shared page chrome. |
| [package.test.ts](site/package.test.ts) | Named site folders, direct implementations and portable runtime imports. |
| [page-kinds/](site/page-kinds/) and [style/](site/style/) | Template contracts, rendered documents, styles and shared chrome. |
| [motion/](site/motion/) and [screens/](site/screens/) | Slide clocks, scroll transitions, reduced motion and named screen rules; sibling `*-screens` tests check page geometry in a browser. |
| [single-design.test.mjs](site/single-design.test.mjs) | One public drawing across stored settings and one design in the rules. |

For a deliberate drawing change only: run `npm run mary:fingerprint` (or `npm run site:fingerprint joycerobins` / `wendyfostercreative`) from `frontend/` and commit the affected `drawn.json` with the change.

## Routes and editing

| Entry | Purpose |
|---|---|
| [admin/pages/public/](admin/pages/public/) | Visitor routing, copy recovery, missing pages, SEO, links and member-only controls. |
| [admin/publish/](admin/publish/) | Required routes, drawing issues and browsing a staged static export. |
| [admin/pages/admin/](admin/pages/admin/) | Admin frame in the FaberMax look with its fallback, login and signup in the FaberMax site's header and footer, Preview, page lists, drawing notices, SEO review and edits to sections, doors and story cards. Adjacent `.astro.txt` fixtures mount editor components. |
| [legacy-sections.test.mjs](admin/pages/admin/legacy-sections.test.mjs) | Submit and reopen stored read-only sections beside editable fields (DES-ORG-4, DES-ONE-2). `legacy-pages.json` supplies separate typed pages to this test and the backend PATCH regression. |
| [admin/pages/templates/media/](admin/pages/templates/media/) | Interpretation of stored media layouts. |
| [admin/site-settings/](admin/site-settings/) | Settings normalization, editable fields, save payloads and site look controls. |

## Shared helpers

Paths below are relative to [support/](support/).

| Entry | Purpose |
|---|---|
| `mary-fingerprint.mjs` | Orchestrate the visitor and artifact inventories used by the fingerprint tests and deliberate refresh; takes a fixture name (default `mary`). |
| `mary-pages.mjs`, `mary-export.py`, `mary-calendar.mjs` | Load visitor pages through Vite, build the static export and fix the calendar for both drawings. |
| `admin-boundary-app.mjs`, `admin-boundary-backend.mjs`, `admin-boundary-documents.mjs` | Build the in-process admin app, supply its API responses and draw visitor and snapshot-export documents for comparison. |
| `frontend-import-audit.mjs` | Inventory dependencies from Astro, scripts and CSS and follow imports from framework, export and test entry points. |
| `export-imports.py` | Supply the import audit with the backend’s Node command target and pages changed by export staging in a temporary frontend. |
| `draws-editor.mjs`, `editor-drawing.mjs` | Mount the compiled editor for browser interactions and supply its drawing data. |
| `drawing-admin.mjs`, `drawing-failures.mjs` | Provide diagnostic cases and invalid page fixtures for editor and recovery tests. |
| `picture-first-copies.mjs` | Exercise visitor responses with isolated CMS and kept-copy services. |
| `preview-document.mjs`, `profile-pages-fixture.mjs` | Extract the framed drawing and supply ordered page and profile examples, respectively. |
| `keep-db.py` | Prepare disposable site data and exercise the settings-preservation step. |
