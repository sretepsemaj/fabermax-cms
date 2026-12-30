---
kind: readme
domain: DES
status: current
---

# Frontend tests

**Status:** Current  
**Spec:** [Five-screen page designs](../src/designs/designs.md)

Start with the layer you want to check. See the [testing policy](../../TESTING.md) for project commands and dependencies.

| Entry | Purpose |
|---|---|
| [designs/](designs/) | Portable visitor drawing, screen geometry and complete Mary output. |
| [features/](features/) | CMS adapters, editing screens, submitted values and static publishing. |
| [organization/no-dead-files.test.mjs](organization/no-dead-files.test.mjs) | DES-ORG-4 source reachability and local import resolution, with synthetic counterexamples. |
| [fixtures/](fixtures/) | Local pictures for the story-card chooser, replacement and upload flows. |
| [support/](support/) | Shared test apps, data loaders, isolated API doubles and fingerprint helpers. |

## Drawing and fixtures

| Entry | Purpose |
|---|---|
| [mary-fingerprint.test.mjs](designs/picture-first/mary-fingerprint.test.mjs) | Compare Mary’s drawn pages and pictures and the complete static export with [drawn.json](designs/fixtures/mary/drawn.json) (DES-ORG-5). |
| [designs/fixtures/](designs/fixtures/) | Mary’s CMS inputs and local WebPs; shared picture-section count cases. |
| [designs/picture-first/](designs/picture-first/) | CMS mapping, addresses, page parts, metadata and failure handling; focused cases for Home, galleries, reading order and story settings. |
| [templates/](designs/picture-first/templates/) and [skin/](designs/picture-first/skin/) | Template contracts, rendered documents, styles and shared chrome. |
| [motion/](designs/picture-first/motion/) and [screens/](designs/picture-first/screens/) | Slide clocks, scroll transitions, reduced motion and named screen rules; sibling `*-screens` tests check page geometry in a browser. |
| [single-design.test.mjs](designs/single-design.test.mjs) | One public drawing across stored settings and one design in the rules. |

For a deliberate drawing change only: run `npm run mary:fingerprint` from `frontend/` and commit `drawn.json` with the change.

## Routes and editing

| Entry | Purpose |
|---|---|
| [features/pages/public/](features/pages/public/) | Visitor routing, copy recovery, missing pages, SEO, links and member-only controls. |
| [features/export/](features/export/) | Required routes, drawing issues and browsing a staged static export. |
| [features/pages/admin/](features/pages/admin/) | Fixed admin frame, Preview, page lists, drawing notices, SEO review and edits to sections, doors and story cards. Adjacent `.astro.txt` fixtures mount editor components. |
| [legacy-sections.test.mjs](features/pages/admin/legacy-sections.test.mjs) | Submit and reopen stored read-only sections beside editable fields (DES-ORG-4, DES-ONE-2). `legacy-pages.json` supplies separate typed pages to this test and the backend PATCH regression. |
| [features/pages/templates/media/](features/pages/templates/media/) | Interpretation of stored media layouts. |
| [features/siteConfig/](features/siteConfig/) | Settings normalization, editable fields, save payloads and site look controls. |

## Shared helpers

Paths below are relative to [support/](support/).

| Entry | Purpose |
|---|---|
| `mary-fingerprint.mjs` | Orchestrate the visitor and artifact inventories used by the fingerprint test and deliberate refresh. |
| `mary-pages.mjs`, `mary-export.py`, `mary-calendar.mjs` | Load visitor pages through Vite, build the static export and fix the calendar for both drawings. |
| `admin-boundary-app.mjs`, `admin-boundary-backend.mjs`, `admin-boundary-documents.mjs` | Build the in-process admin app, supply its API responses and draw visitor and snapshot-export documents for comparison. |
| `frontend-import-audit.mjs` | Inventory dependencies from Astro, scripts and CSS and follow imports from framework, export and test entry points. |
| `export-imports.py` | Supply the import audit with the backend’s Node command target and pages changed by export staging in a temporary frontend. |
| `draws-editor.mjs`, `editor-drawing.mjs` | Mount the compiled editor for browser interactions and supply its drawing data. |
| `drawing-admin.mjs`, `drawing-failures.mjs` | Provide diagnostic cases and invalid page fixtures for editor and recovery tests. |
| `picture-first-copies.mjs` | Exercise visitor responses with isolated CMS and kept-copy services. |
| `preview-document.mjs`, `profile-pages-fixture.mjs` | Extract the framed drawing and supply ordered page and profile examples, respectively. |
| `keep-db.py` | Prepare disposable site data and exercise the settings-preservation step. |
