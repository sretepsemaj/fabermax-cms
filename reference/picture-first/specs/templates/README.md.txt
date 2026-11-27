---
kind: readme
domain: TPL
status: planned
---

# src/templates/

The page kinds: Home, Media, and Content.

**Status:** Planned
**Spec:** [Templates](templates.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `templates.md` | Current | TPL | Spec |
| [template-contract.ts](template-contract.ts) | Current | TPL-CON-1, TPL-CON-3 | Declaration and shallow content validation only |
| [Focused tests](../../tests/templates/template-contract.test.ts) | Current | — | Local sample declarations and content |

| [home/index.ts](home/index.ts) | Planned | TPL-HOME-1, TPL-HOME-2 | Built standalone Home renderer; real-site sign-off pending |
| [Home tests](../../tests/templates/home.test.ts) | Current | — | Fabricated images, counts and ten screen/motion cases |

Home is built, but no actual template is Current under [TPL-CON-2](templates.md#tpl-con-2).
Media/Content rendering and generator support, and real-site comparison remain unbuilt.

## Declaration API

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | — | Five actual declarations and ordered allTemplates registry |
| [media/](media/README.md) | Current | TPL-MED-2, TPL-MED-3 | Media declarations and nested content contract |
| [content/](content/README.md) | Current | TPL-CNT-1, TPL-CNT-2, TPL-CNT-3 | Content declarations and nested content contract |
| [Declaration tests](../../tests/templates/declarations.test.mjs) | Current | — | Shallow checks and temporary data-only sites |

`allTemplates` contains Home, Media index, Media category, Content story and Content
contact exactly once, reusing the exported objects. Consumers explicitly pass it to
existing reader/checker APIs; the generator and import are unchanged. Layout identifiers
are opaque, not implemented renderers. Nested types are exported by the owning modules.
`checkContent` proves only requiredness and top-level types; `checkSite` also checks
existing image/piece reference conventions. Neither proves section length, nested item
shape, category existence, email syntax or document IDs.

## Home API

`homeTemplate` declares the three required slots: `featuredPieces` (3–6 library IDs,
ordered), `homeLinkLabel` (nonblank string), and `homeLinkPath` (clean absolute site
path, with optional trailing slash). No extra content properties are accepted.
`renderHome(site, library, content, imageUrl): Promise<string>` returns a complete
Picture First document, with inline package CSS resolved against the shared screens,
exact package chrome and the inline clock driver. Inputs are not mutated.

The synchronous `imageUrl(LibraryImage)` callback owns URL routing and scheme policy;
it must return a nonblank string and its errors propagate. Rendering never reads originals.
Shallow `checkContent` diagnostics are supplemented with ID, piece, positive-integer
width/height, nonblank alt, path and extra-field checks. Errors name the affected field.
Text and attributes are escaped, including JSON serialized into `data-slides`; no content
is interpolated into executable source. The first selected image is populated without JS.

Clock slides carry paired dimensions, updated in the existing hidden swap window.
Legacy slides with neither dimension retain image dimensions; partial or invalid pairs
fail open before animation. [Dimension regressions](../../tests/motion/dimensions.test.ts)
cover that compatibility.

Evidence is partial: fabricated-site unit/browser tests and the operator's rendered-document
checks passed at all five sizes in both motion modes, including JavaScript disabled.
Mary Silverwood content and real-site all-size sign-off remain pending.
