---
kind: readme
domain: TPL
status: planned
---

# Media categories and declarations

**Spec:** [Templates](../templates.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | TPL-MED-2..3, TPL-MED-5 | Media declarations and content types |

`mediaIndexTemplate` requires `title: string` and `categories: array`.
`MediaIndexCategory` is `{ name: string, path: string, image: string }`: category name,
absolute site path and cover library image ID. `MediaIndexContent` owns that list.
`mediaCategoryTemplate` requires `title: string`, `category: string` and permits `intro: string`.
`MediaCategoryContent.category` names the library category, with no per-page pieces list.
`renderMediaCategory` renders every matching piece in library order, without mutation or reading originals. Size and price are optional (MED-LIB-1); missing values are omitted. Empty categories render title/chrome and zero tracks. Callers own URL policy; attributes are escaped.

The category uses scrollScript; the index uses mediaIndexScript and alone permits grids.
`renderMediaIndex` validates nested names, clean site paths and cover image dimensions/alt;
its synchronous imageUrl callback owns URL policy. Plain images and pieces are accepted.
Names progressively enhance from visible defaults: hover/focus reveals on hover devices,
and touch samples the shared words curve at clamp(1 - coverCenterY / innerHeight).
Reduced motion restores every name; images never animate. Every SCREENS entry names the opaque
`picture-first-media-index` or `picture-first-media-category` layout, not a renderer.
See [declaration tests](../../../tests/templates/declarations.test.mjs),
[renderer tests](../../../tests/templates/media.test.mjs),
[generator tests](../../../tests/generator/build.test.mjs),
[browser tests](../../../tests/generator/screens.test.mjs) and the
[spec](../templates.md). The full `node --test` suite passed (109 tests), as did
`node /fas/acceptance/build.mjs`, `node /fas/acceptance/browser.mjs` and
`node tests/generator/media-index-screens.mjs`. Content and complete-site sign-off remain pending. TPL-MED-2 is Current: external category build and Chromium checks executed successfully on the trimmed Mary import at all five screens, both motion preferences and disabled JavaScript. Index evidence: `tests/generator/media-index-build.test.mjs` and `tests/generator/media-index-screens.mjs` cover the unchanged imported covers and a temporary outer index. Gap: originals are trimmed test copies; nesting uses temporary added content; Content and complete-site visual sign-off remain pending. Shallow declaration checks prove top-level types and requiredness only;
`checkSite` additionally checks existing image/piece references, not category existence or paths.
