---
kind: readme
domain: GEN
status: planned
---

# src/generator/

**Status:** Planned overall; Home integration implemented.
**Spec:** [Generator](generator.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `generator.md` | Current | GEN | Spec |
| `index.ts` | Current | GEN-BLD-1..2, MED-DOC-2 | Async `buildSite(repositoryRoot, siteId, mediaStoreFolder, outputFolder)` |
| `check-output.ts` | Current | GEN-OUT-1, GEN-OUT-3..4 | Build-blocking output checks |

The entry checks the entire site once using checkSite and allTemplates,
then explicitly renders all five declared views, including Content/contact, returning `{ skipped: [] }`. Unknown or malformed pages fail. Category inquiry links reach the static contact page; query interpretation is not implemented. Routes map to index.html, with trailing-slash collisions rejected. All selected slides', pieces' and covers' originals
are copied unchanged, once each, from the selected site's originals directory.
Symlink media boundaries are rejected. No unused originals are required.
Only the existing motion script is shipped. Output ordering is stable.

Checks require positive img/video dimensions, local resource URLs
and CSS url() references. Content/story and Content/contact opt into safe explicit http/https/mailto/tel
anchor navigation; default Home/Media href checking remains unchanged.
Inclusive gzip budgets remain 4096 JS / 16384 CSS bytes.
Measurement sums node:zlib gzip sizes separately for every inline block, style
attribute, and linked same-site script/stylesheet resource. Missing linked resources
fail. Home emits no linked scripts or stylesheets.

This is a bounded checker for generated HTML, not a hostile-HTML sanitizer: ordinary
quoted/unquoted attributes, basic HTML entities and CSS url() are supported. CSS
escapes, malformed HTML and arbitrary browser parser recovery are not supported.
Story opt-in additionally guards ordinary quoted imports, srcset candidates and poster URLs;
it is still not a general-purpose sanitizer. Local relative paths and fragments are preserved.

Evidence: `tests/generator/build.test.mjs` (routes, deterministic bytes, diagnostics,
media), `tests/generator/guards.test.mjs` (fault-injected output), and
`tests/generator/screens.test.mjs` (both generated pages, five sizes, both motion
preferences, JavaScript disabled). Fixtures are invented, not Mary Silverwood sign-off.
External build/browser checks passed for the full trimmed Mary import: Home plus four
categories and /pastels, followed by About/story, Contact (eight pages, no skips), five screens and both motion preferences, including disabled JS.
Gap: full-image fidelity and complete-site sign-off remain pending.
Index evidence: `tests/generator/media-index-build.test.mjs` and `tests/generator/media-index-screens.mjs` also add a temporary outer index with a non-piece cover.
Gap: nested layout evidence uses temporary content; originals are trimmed copies.
Story evidence: `tests/generator/story-build.test.mjs`, `tests/generator/story-screens.mjs` and external bounded About
build/browser checks, including five sizes, both motion modes and disabled JavaScript.
Exactly linked documents resolve by library ID to `/documents/<original>` and copy
once, byte-for-byte, from the selected site's originals. Unlinked documents  need no files. Missing IDs or missing/unreadable/unsafe
files fail with the referring page file and document ID. Source boundaries and output
descendants reject symlink redirection, as for images. No manifest or PDF processing.
Gap: Final human/production sign-off and untested historical content remain pending.
No CLI, resizing, transitions, or pre-existing output cleanup.
Builds remain nontransactional.
Caller roots are trusted; concurrent hostile replacements are outside the boundary.

Contact evidence: `tests/templates/contact.test.mjs` checks escaped paragraphs, nested details, mailto boundaries and callback failures. The executed external Contact build check covers all eight routes, copies, deterministic output and refusal provenance; its bounded browser matrix passed all five screens, both motion preferences, disabled JavaScript and live motion restoration. The fixed `node --test` suite passed 111 tests. Query-aware forms, original-image fidelity, untested variants and final human/production sign-off remain outside this evidence.
