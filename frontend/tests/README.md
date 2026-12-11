---
kind: readme
domain: DES
status: current
---

# frontend/tests/

Tests of the documented source roots, mirroring them. Policy is in [TESTING.md](../../TESTING.md).

**Status:** Current
**Spec:** [Five-screen page designs](../src/designs/designs.md)

Run from this folder: `node --test --test-concurrency=1 designs/picture-first/*.test.ts designs/picture-first/{templates,screens,skin,motion}/*.test.ts`.
Chromium is required; missing browsers fail rather than skip. All image fixtures are local.

Additional settings preparation tests run with `node --test features/siteConfig/core/normalize.test.ts features/siteConfig/admin/forms/siteConfigForm.test.ts`.

| Entry | Purpose |
|---|---|
| `features/siteConfig/core/normalize.test.ts` | DES-SET-1/2 identity normalization and production wiring |
| `features/siteConfig/admin/forms/siteConfigForm.test.ts` | DES-SET-1/2 saved form settings and admin controls |
| `designs/picture-first/public-head.test.ts` | DES-SWT-1: pure metadata precedence, pieces and escaped rendering |
| `features/pages/public/pictureFirst.test.ts` | DES-SWT-1/2: production Vite boundary tests, eligibility, fallbacks and four branch positions |
| `features/pages/admin/page-title-editor.test.ts` | DES-TTL-1: offline full EditPage build, real Chromium controls and section events, submitted JSON through the unchanged action route; only the existing settings loader and API boundary stubbed |
| `designs/picture-first/page-title.test.ts` | DES-TTL-1: frozen base Contact comparison, both gallery routes, metadata/navigation/intro preservation and excluded Home/pictures |
| `designs/picture-first/page-title-screens.test.ts` | DES-TTL-1: both galleries at five sizes and both motion settings, clipped accessible headings with no empty title band |
| `designs/picture-first/contact-sections.test.ts` | DES-CON-1/2: cloned cms-live moved contact, both page templates, ordered/repeated/empty/phone-only/full sections, nested security, callbacks, metadata and unchanged picture restrictions |
| `designs/picture-first/content-reading-screens.test.ts` | DES-CON-2, DES-CNT-1/2, DES-SID-1: moved and title-off Contact plus About/Selected press, five sizes and both motion settings, dense sampling, opaque photos, 44px links, arrangement and no-script reachability |
| `designs/picture-first/site.test.ts` | DES-MAP-1..3, DES-PAG-1: published routing, fixture sections, isolated photos, fallbacks, typed sections and SEO precedence |
| `designs/picture-first/site-screens.test.ts` | DES-SCR-1, DES-MAP-2: mapped Mary About, Press and Contact, ten screen/motion cases, local images and below-fold text |
| `designs/picture-first/cms.test.ts` | DES-CMS-1, DES-CMS-2: Mary conversion, navigation, diagnostics and Featured selection |
| `designs/picture-first/cms-description.test.ts` | DES-CMS-3: exact descriptions, omitted keys and unchanged category HTML |
| `designs/picture-first/templates/page-head.test.ts` | DES-PAG-1 renderer context: all six optional APIs, escaped metadata, anchor prefixing and unchanged omitted context |
| `designs/picture-first/templates/content-flexible.test.ts` | DES-TPL-3 renderer extensions: zero through four pictures, exact paragraphs and contact trailing text |
| `designs/picture-first/templates/media-piece.test.ts` | DES-PCE-1..2: details, declarations, validation and neighbours |
| `designs/picture-first/templates/piece-screens.test.ts` | DES-PCE-3, DES-SCR-1: two Mary pictures, five screens, both motion settings, with and without JavaScript |
| `designs/picture-first/package.test.ts` | DES-PKG-1: embedded CSS and isolated imports |
| `designs/picture-first/templates/` | DES-TPL-1, DES-TPL-2: renderer contracts, escaping and optional details; DES-SCR-1: Mary five-renderer Chromium matrix and Home no-JS coverage |
| `designs/picture-first/screens/` | DES-SCR-1: registry, media resolution, stylesheet diagnostics and shared browser helper |
| `designs/picture-first/skin/` | DES-TPL-1: chrome escaping, palettes and reduced motion |
| `designs/picture-first/motion/` | DES-SCR-1: curves, clocks, scroll drivers and real-browser safety |
| `designs/fixtures/mary/` | Immutable CMS JSON and WebP assets |

## Public switch evidence

Passed `node /fas/acceptance/run-behavior.mjs`: actual-adapter boundary checks,
the two switch node:test files, five focused backend export tests, focused Ruff,
Pyright, and Astro check (zero errors). Passed `node /fas/acceptance/run-export.mjs`:
three real offline Mary builds using temporary writable HOME/Astro/Vite caches,
`/base`, and `https://visitor.example.test`. Home, About, Press, Contact, Pastels,
Landscapes and the Chaco picture were Picture First with fixture prose/details,
canonical/share metadata, prefixed links/images and copied portrait/contact files.
Classic output matched byte-for-byte against the same snapshot with all four
carried base route files restored (excluding unpublished prepared export source).
Full builds are deliberately delegated to this independent acceptance, not repeated
inside each unit test. All child processes have finite timeouts.

`backend/tests/services/export/test_picture_first.py` proves prepared branches and
anchors survive the existing patcher, and recursive discovery/copy includes gallery
and section photos using temporary files. No export production change was needed.
No sites, defaults or stored settings were switched. The Classic picture route alone
adds exactly one caught site-settings request, but no new page/media-list requests.
DES-SWT-1/2 remain Planned: the adapter is outside the documented source root and
the picture-route exception does not meet DES-SWT-2's zero-extra-load requirement.

## Optional ordered contact evidence — fab-fmcms-17, 2026-12-11

Executed offline, with temporary databases and writable copies under `/tmp`:

- Backend gate: `cd backend && python -m pytest`: 2186 passed, 3 existing PostgreSQL-only
  skips (no PostgreSQL test URL), including 26 new contact cases. No browser or type check skipped.
- Backend lint gate: `cd backend && ruff check .` and `pyright`; the initial new-test import
  formatting and email-pattern grouping findings were corrected, then both passed with zero errors.
- Frontend check gate: `npm run check` (Astro, zero errors) and `npm run build`.
- Frontend tests gate: the documented design-suite command above, 132 passed, none skipped,
  including real Chromium. This gate is separate from the focused acceptance commands.
- `node /fas/acceptance/run.mjs backend` passed: independent temporary-database API tests and
  a real Astro build compared saved Classic output byte-for-byte in all three variants.
- `node /fas/acceptance/run.mjs frontend` passed: independent behavior, seven specifically named
  regression files and Astro check with zero errors.
- `node /fas/acceptance/run.mjs screens`: independent moved-contact behavior, the ten-case
  Chromium matrix and the named repository content-reading browser regression passed. Its final
  documentation stage is **blocked by the immutable script**, not counted as passing: in
  `/fas/acceptance/run.mjs`, `clause()` searches `rest.slice(1)` for a heading, which matches the
  remaining `## DES-CON-1` at offset zero, so it returns only `#` for every clause. The first
  Current assertion therefore fails regardless of the actual spec. The supplied input was not
  edited. This extraction defect needs an operator correction before that acceptance can pass.
- FAS `index --root /work` regenerated clause hashes, declaration tags and source README
  mappings; `check --root /work` passed. Built/Rebuilt history records the final clause hashes.

The backend regression is `backend/tests/schemas/page_content/test_contact_visit.py`. Its frozen
source/CSS fixture comes from d60c529 as supplied in the independent acceptance input (and matches
our pre-edit layout), never from the extended layout. Its Classic build exists only in a temporary
copy. Shared validation and the Classic renderer are unchanged. Backend implementation paths and
Python declaration names are explicit in DES-CON-1; generated declaration mappings cover the
repository's documented TypeScript source root, with the backend folders declared as Spans.

## Per-page title evidence — fab-fmcms-18, 2026-12-11

Executed in temporary copies with writable HOME/cache paths, no network or live database:

- Backend gate: `cd backend && python -m pytest`: 2207 passed, 3 existing PostgreSQL-only
  skips (no PostgreSQL test URL). The new `schemas/page_content/test_page_title.py` cases
  include direct pre-change rows, strict booleans, stored defaults, false round trips through
  both serializers, unchanged section data and non-mutating reads of unrelated legacy fields.
- Backend lint gate: `ruff check .` and `pyright`: clean, zero type errors.
- Frontend check gate: `npm run check`: zero errors; `npm run build`: completed.
- Frontend tests gate: the documented design-suite command above: 136 passed, none skipped.
  The extended content-reading browser matrix retains every previous assertion and adds
  title-off Contact at all ten screen/motion cases and without JavaScript.
- Additional named frontend run: `features/pages/admin/page-title-editor.test.ts`,
  `features/pages/public/pictureFirst.test.ts`, `features/pages/public/pictureFirst-admin-bar.test.ts`,
  `features/pages/templates/media/layouts.test.ts`, `features/siteConfig/core/normalize.test.ts`
  and `features/siteConfig/admin/forms/siteConfigForm.test.ts`: 9 passed. The real editor test
  builds 48 cases, including unknown design, exercises checkbox and section edit/move/add/
  remove/undo events, and sends the serialized form through the actual unchanged update action.
- Independent `node /fas/acceptance/run.mjs editor`, `render` and `screens`: passed. These
  checks are additional to the gates, not substitutes. Browser and child-process operations
  are bounded; missing Chromium fails. Generated routes/configuration exist only under `/tmp`.
- FAS docs `index --root /work` regenerated clause hashes and source mappings; `check --root
  /work` passed. DES-TTL-1 is Current with spans and Built history; affected Current rules
  retain narrow compatibility promises and have Rebuilt history at their final hashes.

Static inspection confirmed no route, migration, Classic renderer, visitor-export implementation
or immutable Mary asset changes. `title-base-story.ts` is the frozen a0828bf renderer supplied
by acceptance, with import paths relocated only, not a recaptured candidate baseline. The
Mary tests use structuredClone. False-only presentation adds no bytes to true/absent output.
The existing immutable compatibility fingerprints remain unchanged.

The public-renderer compatibility test retains all pre-edit full-document hashes, stripping only
an explicitly enumerated additive contact stylesheet before comparison; it does not regenerate
expectations from candidate markup. Existing provenance-based style-stripped fingerprints remain.
All Mary JSON and image fixtures remain immutable. No map is implemented or requested.
