---
kind: readme
domain: DES
status: current
---

# Visitor snapshot exports

The static export reads a CMS snapshot and requires a Picture First drawing for each published address.

**Status:** Current
**Spec:** [Five-screen page designs](../../site/designs.md), DES-ALL-4.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [checkPictureFirst.mjs](checkPictureFirst.mjs) | Current | DES-ALL-4 | CLI that validates the snapshot, runs the drawing check and returns structured issues. |
| [pictureFirst.ts](pictureFirst.ts) | Current | DES-ALL-4 | Enumerate required pages and render them or report why they cannot be exported. |
| [data.ts](data.ts) | Current | — | Read normalized settings, pages and media from the export snapshot. |
| [routes.ts](routes.ts) | Current | — | Build the path lists for static Astro routes from snapshot data. |
| [admin/](admin/) | Current | — | `PublishScreen.astro` composes the publishing checks, status and repository actions for `/admin/export`. |
| [domain/](domain/) | Current | DES-ORG-3 | Domain card, API and browser actions used by the Publish screen. |

The backend invokes `checkPictureFirst.mjs` before the static build; the checker and export response both use `pictureFirst.ts`.
