---
kind: readme
domain: TPL
status: planned
---

# Content stories

**Spec:** [Templates](../templates.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | — | Shallow declarations, nested types and renderer export |
| [contact.ts](contact.ts) | Current | TPL-CNT-2 | Validated static contact rendering |
| [story.ts](story.ts) | Current | TPL-CNT-1, TPL-CNT-3 | Validated story rendering |

`renderContentStory(site, library, content, imageUrl, documentUrl, currentPath?)`
checks the shallow declaration then every consumed nested field. Stories require
three or four pictures, with finite numbers or nonblank eyebrows. Pictures alternate
sides on side-by-side screens and stack on phone/upright tablet.

Bodies are escaped text with pre-wrap paragraph preservation, not HTML. Imported
long prose is never truncated or word-limited. Content-only auto sizing lets long
prose remain reachable; plain text, question/answer lists and link lists scroll
outside the picture curve. The existing scroll script is unchanged. Reduced motion
and disabled JavaScript leave every section readable.

Links have a nonblank label and exactly one clean site path, safe explicit
http/https/mailto/tel address, or existing library document ID. Callbacks receive
resolved library objects, must return nonblank URLs, and propagate exceptions.
The renderer reads only packaged styles, never originals, and does not mutate inputs.
External addresses are navigational anchors, never fetched resources.

`contentStoryTemplate` and `contentContactTemplate` retain shallow declarations.
Contact renders one contained library image, ordered escaped details and a required safe mailto action. External bounded Contact browser checks passed at all five sizes, both motion preferences and with JavaScript disabled.
Evidence: `tests/generator/story-build.test.mjs` and the external bounded About
browser matrix (five sizes, both motion modes, genuinely disabled JavaScript).
Gap: Final human/production sign-off, trimmed-image fidelity and untested historical
content remain pending.

Contact evidence: `tests/templates/contact.test.mjs` checks escaped paragraphs, nested details, mailto boundaries and callback failures. The executed external Contact build check covers all eight routes, copies, deterministic output and refusal provenance; its bounded browser matrix passed all five screens, both motion preferences, disabled JavaScript and live motion restoration. The fixed `node --test` suite passed 111 tests. Query-aware forms, original-image fidelity, untested variants and final human/production sign-off remain outside this evidence.
