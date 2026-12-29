---
kind: readme
domain: DES
status: current
---

# Visitor snapshot exports

**Status:** Current
**Spec:** [Five-screen page designs](../../designs/designs.md), DES-ALL-4.

Run `node frontend/src/features/export/checkPictureFirst.mjs <snapshot-directory>` from
repository root (or `node src/features/export/checkPictureFirst.mjs` from frontend).
The CLI validates the snapshot envelope and export destination, normalizes with the existing
snapshot loaders, and draws all unique published pages and eligible pictures. Broken dimensions
do not erase a required picture; CMS pages take precedence over colliding pictures.

DES-GAL-3: requiredPictureFirstPaths and data.ts both use the portable gallery address helper.
In the staged source the builder replaces a unique `@export-routes` marker with the corresponding static-path enumerator from `routes.ts`, leaving the route's response unchanged.
The three-part Astro route receives each eligible `all` slug once, including
legacy picture collisions and local-demo builds. The grid wins such a
legacy picture address without rewriting the stored picture. Executed evidence:
frontend/tests/features/export/gallery-all.test.mjs checks actual route enumeration and the
real checker; the real backend export/build test additionally verifies prefix-correct grid
artifacts and offline browser access. Empty, draft and collection pages gain no grid.

Stdout contains exactly one JSON object with `issues`. Drawing failures exit 0 with issues;
malformed input, crashes and timeouts exit nonzero. Vite has a disposable writable cache,
no watch/WebSocket listener, and a process deadline. Diagnostics go to stderr.

Import-only opt-in: pass a second argument `--include-html` to also return `routes`, an object
mapping each successfully drawn site-relative route to its HTML. Failures keep the same ordered
`issues` envelopes. Without that argument, stdout remains exactly the original protocol,
including `{"issues":[]}\n` on success. No rendering rules or visitor output change.

The same helper serves the real visitor-export response branch, using the portable renderer,
public head, snapshot header (either look), footer and base-path callbacks. Page normalization carries an explicit false dropdown choice. An old Picture First snapshot with no header settings does not implicitly request a measured Classic layout. Required failures throw an error with `issue`
and a single-line `PICTURE_FIRST_EXPORT_ISSUE ` JSON marker. No copied page or member bar is
read, written or inserted. Unknown addresses use portable/emergency not-found behavior; the
backend stages a dedicated 404 route for every build. Local demos also carry private-review metadata and a notice. No portable drawing or media-copy behavior changes.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `checkPictureFirst.mjs` | Current | DES-ALL-4 | Stable bounded server-side CLI and strict snapshot/protocol boundary |
| `pictureFirst.ts` | Current | DES-ALL-4 | Shared drawing, route requirements, structured issues and not-found document |
| `data.ts` | Current | — | Existing normalized snapshot readers and artwork route enumeration |
| `routes.ts` | Current | — | Existing static route selection |
| `admin/` | Current | — | Unchanged export controls |

Evidence: frontend/tests/features/export/picture-first.test.mjs; backend/tests/services/export/test_picture_first_export.py;
frontend/tests/features/export/static-browser.test.mjs (artifact supplied by the real backend build test).
