---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/templates/

All six renderers accept optional last `options: { head?, href? }`. `pageContext`
adds escaped metadata immediately after the viewport and transforms only generated
site-path anchors, after renderer validation and active-navigation selection.
It does not process stored HTML, image URLs, scripts or external destinations.
Image callbacks remain caller-owned. Omitted, undefined and empty options preserve
the same renderer's document byte for byte. The DES-MOT-1 motion-only exception
changes Home and category output, not index, story, contact or piece documents. `../site.ts` provides CMS routing and separate
SEO document-title selection without altering content headings. DES-TTL-1 adds a
false-only clipped heading and empty-title-band removal for story and gallery pages;
true/absent title settings retain all base bytes outside the own-picture and empty-gallery
exceptions of DES-HOM-1 and DES-GAL-1. Populated intros and related navigation stay.
Own Home rendering is isolated from Featured. Empty categories have no gallery stage or script;
name-only index links do not carry the pictured-cover class targeted by the name-fading script.
Fully pictured indices retain all base bytes. DES-GAL-4 moves the category/grid switch into
shared navigation; DES-PCE-2 removes only gallery/picture enquiry markup and locally filters
its obsolete CSS. Both exported renderers retain ignored optional `askUrl` compatibility slots
before unchanged `currentPath` and `options` arguments.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [content/](content/README.md) | Current | DES | Story and Contact |
| [home/](home/README.md) | Current | DES | Clock-driven Home |
| `index.ts` | Current | — | Public declarations and rendering |
| [media/](media/README.md) | Current | DES | Gallery index, category and portable picture page (renderMediaPiece, pieceNeighbours, MediaPieceContent, mediaPieceTemplate) |
| `not-found.ts` | Current | DES-ALL-1, DES-LOOK-1, DES-LOOK-3, DES-PKG-1, DES-PRT-2, DES-SCR-1 | Portable Picture First missing-address document, shared header/footer, prefixed Home link, no I/O |
| `page-head.ts` | Current | DES-LNK-1, DES-PAG-1..2 | Optional PageHead/PageOptions and generated-document context shared by all six renderers |
| `template-contract.ts` | Current | — | Template declarations and shallow validation |
| `title.ts` | Current | DES-TTL-1 | Conditional clipped heading and zero-height empty title wrapper |

## Executed motion evidence

Run from `frontend/tests` with `node --test` and the named files:
- `designs/picture-first/templates/flow-screens.test.ts`: real Chromium, immutable
  `cms-live.json` through `renderSitePage`, local HTTP images on 127.0.0.1. All four
  landscapes reach full opacity in order. At each scroll step (at most 5% of
  screen height), a bounded rendered-frame wait precedes effective ancestor-opacity
  and whole-image viewport checks. All five screens pass continuity, actual
  complementary handovers, exclusive words, content/link order, responsive
  arrangement and overflow checks. Reduced and genuinely disabled JavaScript
  pass compact non-overlapping normal-flow checks. Home passes a complete cycle
  including wraparound sampled every 100 ms, and both still fallbacks.
- `designs/picture-first/templates/flow-compatibility.test.ts`: complete-document
  SHA-256 goldens captured before editing, with local ordinary inputs and all
  style/script bytes. Index, three/four-section story, contact and piece pass.
- `designs/picture-first/templates/home.test.ts`: metadata, geometry and no-script
  assertions adjusted to the visible image in the two-layer model; one-, two-,
  three- and six-picture browser inputs pass all ten screen/motion cases.
- `designs/picture-first/templates/cms-screens.test.ts`: existing `cms.json`
  five-renderer browser coverage retained; category selectors use the new layers.

Gallery markup has one `data-gallery-track`, one `data-gallery-stage` and each
painting in a `data-gallery-layer`, in library order. The category alone imports
`../../skin/Gallery.css.ts`; shared `Media.css.ts`, `base.css.ts` and the default
story/contact scroll program are unchanged. Timing is documented in
[the motion README](../motion/README.md).

Executed gates: all 120 frontend node tests passed (37 named test files under
`frontend/tests/designs` and `frontend/tests/features`, concurrency 1). The supplied
`node /fas/acceptance/run.mjs` check passed in its temporary copy: independent
fine-step gallery/full-cycle Home checks, exact builder comparisons for index,
story and contact, the named affected repository tests, and Astro check with
zero errors. Astro reported 23 pre-existing hints, not errors. No activation,
deployment or live operations were performed.
