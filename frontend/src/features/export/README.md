---
kind: readme
domain: DES
status: current
---

# Visitor snapshot exports

The static export reads a CMS snapshot and requires a Picture First drawing for each published address.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs/designs.md), DES-ALL-4.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [checkPictureFirst.mjs](checkPictureFirst.mjs) | Current | DES-ALL-4 | CLI that validates the snapshot, runs the drawing check and returns structured issues. |
| [pictureFirst.ts](pictureFirst.ts) | Current | DES-ALL-4 | Enumerate required pages and render them or report why they cannot be exported. |
| [data.ts](data.ts) | Current | — | Read normalized settings, pages and media from the export snapshot. |
| [routes.ts](routes.ts) | Current | — | Build the path lists for static Astro routes from snapshot data. |
| [admin/](admin/) | Current | — | Publish controls, status and repository actions for the Export screen. |

The backend invokes `checkPictureFirst.mjs` before the static build; the checker and export response both use `pictureFirst.ts`.
