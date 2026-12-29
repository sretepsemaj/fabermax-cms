---
kind: readme
domain: DES
status: current
---

**Single visitor implementation (DES-ONE-3/4).** `features/pages/public/pictureFirst.test.ts` checks that every visitor route ends at the Picture First adapter. `designs/single-design.test.mjs` checks the spec and its supersession records. `fixtures/fmcms56-base/oracle.json` was captured before removal against the supplied 58789b11 base (worktree Git pointer unavailable), using the same Vite loader, static build and disposable local publish as the comparison. Do not regenerate it from candidate output.

**All-site drawing (DES-ONE-1).** `features/pages/public/one-design.test.mjs` checks every Mary document in CMS, demo-link, preview-adapter, export and local-demo contexts. Every context and every stored `page_design` value (Picture First, Classic, none) must give the CMS document byte for byte. `features/pages/admin/one-design.test.mjs` compiles the actual authenticated Preview route and settings action, checking a saved draft, validated unsaved edits, stale form input and reload.

**Admin controls (DES-ONE-2).** The controls tests compile production forms, submit the page and picture actions, and compare offered settings to DES-SET-3 across historical designs. Backend tests check retained raw JSON and metadata across saves. Preview now isolates the visitor document in the fixed admin frame.

# frontend/tests/

Tests of the documented source roots, mirroring them. Policy is in [TESTING.md](../../TESTING.md).

**Status:** Current
**Spec:** [Five-screen page designs](../src/designs/designs.md)

Run from this folder: `node --test --test-concurrency=1 designs/picture-first/*.test.ts designs/picture-first/{templates,screens,skin,motion}/*.test.ts`.
Chromium is required; missing browsers fail rather than skip. All image fixtures are local.

For DES-PRT-1/2 run `node --test designs/picture-first/parts-*.test.mjs`. Before extraction, reconstructing the supplied checkout in a temporary Git index (excluding the newly saved fixture) produced tree `c1fb30733e43a4c3533c10c2f506c8276fc13613`, the tree for `9bdbe64fb8d7812d1bcc691f1ac7745d9e73244e` in the FAS context. Its complete designs, export and pages/public subtrees were `af91b188491644dfb21db3a7c096d1e978e9e227`, `49c7f186cf07410e40891dc019f34ddd9415bf96` and `288f0d4e16d79a05f2e7c404ac3059ef969f1291`. The historical manifest keeps the hashes for those trees, Mary and all 17 named regressions. The removed visitor renderer has no source payload in the stage 40–42 archives. `designs/picture-first/document-server.mjs` verifies and supplies frozen bytes on demand for modules imported by the Picture First comparisons; it does not restore the manifest as a source tree. No Git checkout is needed.

The settings normalization matrix checks that missing, malformed, Classic and Picture First input all produce `picture_first`, independently of tagline trimming. Run it and the form test with `node --test features/siteConfig/core/normalize.test.ts features/siteConfig/admin/forms/siteConfigForm.test.ts`.

| Entry | Purpose |
|---|---|
| `designs/picture-first/home-footer.test.mjs`, `footer-fixture.mjs`, `fixtures/fmcms52-base/` | DES-FTR-3: seven pre-edit source fragments at their original Vite module IDs. Compare the whole footer, Home stage and scripts, non-Home documents, visitor/export routing and Chromium picture boxes against c1c3eea. `legacy-home.ts` translates only default Home’s changed footer and row fragments for older byte comparisons; their goldens stay frozen. |
| `designs/picture-first/story-words.test.mjs` | DES-CRD-4: computed word sizes, alignment and ink (including inline links) and an unchanged neighbour on both page templates, both looks, five screens and both motion preferences. Compares visitor and Preview with corresponding export documents. |
| `features/pages/admin/story-words.test.mjs` | DES-CRD-4: compiles the real editor, submits its action and rebuilds with saved page and site settings. Exercises contrast against both walls, recent list order and capacity, reuse on another card/page, and reset. DES-CRD-5 checks Black and White on desktop and phone, exact site matches, and content/contact saves and reloads without changing other fields or writing site settings. |
| `features/pages/admin/story-card.test.mjs`, `story-card.astro.txt` | DES-CRD-1: styled Story card on phone and desktop, field order and omission, upload/library/clear, link kinds, Picture and Button validation summaries, reload and move/delete/undo. `fixtures/story-card-media/` supplies the three preview images; unknown paths return 404. Compares complete saved content and unaffected card HTML for fixed section identities. |
| `support/draws-editor.mjs`, `fixtures/fmcms50-base/` | Shared disposable EditPage/Chromium/action harness for the draws-editor and story-card tests. The latter builds both versions through Astro, restoring the frozen 0d76fa1 card, slot, field, link, summary, initialization and save-check sources in its reference build. Only settings, page and media API replies are local stand-ins. |
| `designs/picture-first/picture-split.test.mjs` | DES-CRD-3: all picture sizes and sides, odd/even geometry, actual portrait growth, scoped legacy fallback and unchanged small screens under both motion settings. `features/pages/admin/draws-editor.test.mjs` covers Classic isolation, per-story action payloads, independent reset, saved reload and legacy page-field preservation. `features/export/picture-first.test.mjs` retains legacy split comparisons. |
| `designs/picture-first/story-choices.test.mjs`, `fixtures/fmcms49-base/` | DES-CRD-2: complete Mary and synthetic content/contact documents, with and without interleaving, compared with the pre-edit 9a048b3 mapper and story renderer via the same Vite loader; export equality with matched live and Preview URLs. |
| `fixtures/fmcms42-base/` | Picture First reference modules from the supplied 8f46952 checkout (worktree Git metadata unavailable). The original SHA-256 manifest is retained. Both sides use the same Vite loader for complete-document comparisons after the keep command and with legacy partial footer options. |
| `designs/picture-first/footer.test.mjs` | DES-FTR-1/3: five screens, both motion settings, no JavaScript, configured geometry including the full footer’s LTR/RTL navigation edge, saved content and switches, Home variants and all snapshot routes. |
| `features/siteConfig/settings-stage-table.test.mjs`, `settings-stage-notes.test.mjs` | DES-SET-4: audit compiled controls, production parsers and page action output against the live spec table; inject an undocumented editable field to exercise the failure path. |
| `fixtures/fmcms41-base/`, `designs/picture-first/keep-documents.test.mjs` | DES-KEEP-1: untouched source payloads and complete-document digests captured with Vite before implementation; run the real keep command on disposable copies of Mary's original menu and the existing split-About fixture. Compare complete documents and exports with verified 3417514a sources using the same Vite loader and `/folio/` base (featured, own, grid, missing, with and without logo); also retain the original digest assertions |
| `designs/picture-first/header-menu.test.mjs` | DES-HDR-2, DES-MNU-1/2: per-parent on/off, independent related rows and gallery links, settings-driven branding, short-header bounds and native nested menus across screens, motion and script preferences |
| `fixtures/fmcms40-base/` | DES-PRT-1/2: immutable source inventory and pre-extraction complete-document hashes, Vite SSR under `/folio/` |
| `designs/picture-first/parts-documents.test.mjs`, `parts-documents.mjs` | DES-PRT-2: 296 complete live, export, legacy contact and missing-page documents, route lists and unchanged inputs |
| `designs/picture-first/parts-ownership.test.mjs` | DES-PRT-1/2: structural settings isolation, negative cases, compatibility references and template composition |
| `designs/picture-first/doorways-grid.test.mjs` | DES-HOM-2 / DES-GAL-5: strict public data and empty choices, one/three doors plus two/four-door and gallery-grid matrices at all exact screens, both motion/JavaScript settings, default/own look, actual local Ubuntu loading, callbacks, prefixed export drawing byte equality, whole pictures/columns/Back, title-off/empty grids and complete same-Vite baseline documents |
| `features/pages/admin/doorways-grid-editor.test.mjs`, `doorways-grid-editor.astro.txt` | Real offline compiled EditPage, normal picture chooser, two/four doors, every field, reorder/remove, real action, persisted fixture reload, both Opens as choices, title/SEO, default/Classic isolation and named HTTP/service backend tests |
| `fixtures/fmcms38-base/` | Immutable recursive e27ec12083d62df804d980a501bd90be568416c1 Picture First sources and spec, frozen before edits; provenance records the shared vite.ssrLoadModule loader, not candidate output |
| `fixtures/features/` | Type-only forwarding modules resolving original frozen-source relative type imports without modifying the baseline or adding runtime dependencies |
| `features/siteConfig/own-look-admin.test.mjs` | Compiled own-look site/header controls, catalogue-only choices, actual save-action payloads and live/preview header API wiring in an isolated copied frontend; executed and passed |
| `features/siteConfig/own-look-admin-run.mjs`, `own-look-adapter.mjs`, `own-look-support.mjs` | Bounded offline compiled-form and adapter fixtures used by the own-look integration test |
| `features/export/own-look-browser.mjs` | Invoked by backend test_own_look_export.py: production static pages and 404 under /folio, JavaScript off, dark preference, local fonts, owner colours/header and no outside requests |
| `designs/picture-first/own-look.test.mjs` | DES-LOOK-1..3: same-Node-loader complete pre-edit default comparisons, original styles/scripts, safe values, prefix-once URLs, catalogue packaging parity and original font/licence checks |
| `designs/picture-first/own-look-screens.test.mjs` | Eight synthetic page types including not-found at all five screens, both headers, motion, JavaScript and colour-scheme preferences; local fonts, native phone Menu, named outside 44px switches and no overflow |
| `designs/picture-first/look-fixture.mjs` | Synthetic own-look palette, fonts, header settings, pages and pictures |
| `fixtures/look-base/` | Verbatim pre-edit portable TS/JSON sources, captured before editing because Git metadata was unavailable; .ts.txt files restored without edits for same-loader comparisons |
| `designs/picture-first/gallery-all-fixture.ts` | Synthetic public gallery with twelve ordered mixed-aspect pictures, shared by focused grid tests |
| `designs/picture-first/gallery-all.test.ts` | DES-GAL-3/4, DES-PCE-2: routing/metadata, optional header API, escaping and outline symbols, ignored ask callbacks, first/middle/last details, complete independent base remainders and script bytes |
| `designs/picture-first/navigation-base.ts` | Same-Node-loader comparison helper; exact switch/enquiry removals only, never broad style/script/header stripping |
| `fixtures/nav-base/` | Verbatim pre-edit skin/index, site, media index/all/view-switch sources; supplied-file provenance because Git metadata was unavailable |
| `designs/picture-first/gallery-all-screens.test.ts` | DES-GAL-3/4: whole images, titles, picture/Back links and accessible switches at all five sizes, both motion/colour preferences and JavaScript on/off, open phone Menu, nav position/colour/scale, outline-only shapes, target/focus and no overlap/overflow |
| `features/pages/public/gallery-all.test.mjs` | Actual visitor/preview grids, real page loader, draft/absence precedence and explicit broken-grid recovery |
| `features/export/gallery-all.test.mjs` | Real static enumeration/checker, prefixed grids, legacy deduplication and grids on legacy and local-demo sites |
| `designs/picture-first/sentence-links.test.ts` | DES-LNK-1: strict tokens and literal bytes, every paragraph path at the five exact screens and both motion preferences |
| `features/pages/public/sentence-links.test.mjs` | DES-LNK-1: actual visitor response and export checker, inline anchors and export prefix applied once |
| `designs/picture-first/draws.test.ts` | DES-ALL-3: exact JSON mirror parity, recursive admin projections, immutable inputs and complete Mary page/picture output against the frozen e3a32c75 routing/mapping reference |
| `designs/picture-first/offer-base.mjs` | Frozen successful routing/mapping reference supplied with ctr-fmcms-24; only imports relocated to unchanged drawing dependencies, no candidate goldens captured |
| `features/pages/admin/draws-editor.test.mjs` | DES-LNK-1: per-control paragraph help including generated/nested/new controls and media intro; DES-ALL-3: real temporary Astro build/Chromium and action payload, all templates across historical designs, recursive controls/list operations, operator restrictions, allowed fields and legacy delete/undo |
| `features/pages/admin/draws-editor.astro.txt` | Actual EditPage fixture with real backend built-in metadata exported offline, controlled page/media values and no diagnostic requests for drafts |
| `designs/picture-first/failure.test.ts` | DES-ALL-2: constructor/message compatibility, every owner reason, cloned Mary structured failures, nested validators, CMS scene position, Home/page-level failures and programming-error propagation |
| `features/pages/public/pictureFirst-reasons.test.mjs` | DES-ALL-2: actual mapper/adapter logs once with sanitized section/ID/reason fields, preserving kept HTML/status/header and no writes; occupied default Vite WebSocket port regression for S1-001 |
| `features/pages/admin/drawing-notices.test.mjs` | DES-ALL-2: compiled EditPage/CreatePage/PageListSection in Chromium, failed/good/repaired editors/list, kept dates/no copy/failed lookup, backend failures, escaped keyboard details, draft/Classic/unknown exclusion, shared loads/draws, no browser diagnostic I/O or kept HTML |
| `features/pages/admin/drawing-editor.astro.txt` | Real feature-component build fixture for read-only drawing diagnostics |
| `support/drawing-failures.mjs` | Structured clones of immutable Mary data for mapping and public/admin diagnosis tests |
| `support/drawing-admin.mjs` | Fake backend, controlled IDs/timestamp and per-request renderer/load journal for the real Astro diagnostic build |
| `support/editor-drawing.mjs` | Offline public page/media/footer/copy reads for existing title and four-picture editor harnesses |
| `features/siteConfig/core/normalize.test.ts` | DES-SET-1/2 identity normalization and production wiring |
| `features/siteConfig/admin/forms/siteConfigForm.test.ts` | DES-SET-1/2 saved form settings and admin controls |
| `designs/picture-first/public-head.test.ts` | DES-SWT-1: pure metadata precedence, pieces and escaped rendering |
| `features/pages/public/pictureFirst.test.ts` | DES-SWT-1/2: production Vite boundary tests, eligibility, strict real visitor-export failures, retained preview/demo gates and four early Picture First branch positions |
| `features/pages/public/pictureFirst-copies.test.mjs` | DES-ALL-1: fake internal backend, store-once/change/isolation/retry/nonblocking saves, exceptions/MappingError/load failures, kept-copy headers, stale-copy absence precedence, emergency 404, member bar and exemptions |
| `features/pages/public/pictureFirst-regressions.test.mjs` | R2-001/R2-002: actual page loader with published-only boundary semantics, content-free draft reservation, a colliding `/collection/admin/preview` picture (ordinary recovery, member bar and strict export), stale copy, member 404/exempt callers, serialized writes against reverse-completion backend |
| `support/picture-first-copies.mjs` | Bounded Vite/fake-backend harness with cloned immutable Mary inputs, optional real page API loader and controlled durable commits; no external network or Vite WebSocket listener |
| `designs/picture-first/not-found.test.ts` | DES-ALL-1: portable escaping, prefix, logo/footer settings, immutable/empty inputs |
| `designs/picture-first/not-found-screens.test.mjs` | DES-ALL-1 DES-SCR-1: real missing/failed pages, Chromium at five exact screens and two motion settings, visible heading/Home/chrome and no overflow |
| `features/pages/admin/picture-limit-editor.test.ts` | DES-ORD-1: compiled EditPage in Chromium, single settings load, both templates, filtered picker, scene capacity, guarded photo/layout edits, removal/undo and historical flags |
| `designs/picture-first/picture-order.test.ts` | DES-ORD-1: cloned Mary both mapper branches/templates, shared picture-section-counts.json and complete pre-edit base documents in fixtures/picture-order-base with provenance |
| `features/pages/admin/page-title-editor.test.ts` | DES-TTL-1: offline full EditPage build, real Chromium controls and section events, submitted JSON through the unchanged action route; only the existing settings loader and API boundary stubbed |
| `designs/picture-first/page-title.test.ts` | DES-TTL-1: frozen base Contact comparison, both gallery routes, metadata/navigation/intro preservation and excluded Home/pictures |
| `designs/picture-first/page-title-screens.test.ts` | DES-TTL-1: both galleries at five sizes and both motion settings, clipped accessible headings with no empty title band |
| `designs/picture-first/contact-sections.test.ts` | DES-CON-1/2: cloned cms-live moved contact, both page templates, ordered/repeated/empty/phone-only/full sections, nested security, callbacks, metadata, saved picture/text order and unrelated validation |
| `designs/picture-first/content-reading-screens.test.ts` | DES-CON-2, DES-CNT-1/2, DES-SID-1: moved and title-off Contact plus About/Selected press and both interleaved templates, no overlap, five sizes and both motion settings, dense sampling, opaque photos, 44px links, arrangement and no-script reachability |
| `designs/picture-first/home-gallery-fixture.ts` | Structured clones of immutable cms-live.json, own photos and empty White Sands child |
| `designs/picture-first/home-gallery.test.ts` | DES-HOM-1, DES-GAL-1: first nonempty strip, one/eight/twelve/thirteen, strict photos, optional independent words, callbacks/links, immutable input, empty/all-empty galleries and unchanged complete base documents |
| `designs/picture-first/home-gallery-screens.test.ts` | DES-SCR-1, DES-MOT-1: real Chromium five exact screens, normal/reduced motion, every own slide, continuous cross-fades, no blank word space, dimensions/alt, 44px visible empty covers, no overflow/script errors and no-script first frame |
| `designs/picture-first/site.test.ts` | DES-MAP-1..3, DES-PAG-1: published routing, fixture sections, isolated photos, fallbacks, typed sections and SEO precedence |
| `designs/picture-first/site-screens.test.ts` | DES-SCR-1, DES-MAP-2: mapped Mary About, Press and Contact, ten screen/motion cases, local images and below-fold text |
| `designs/picture-first/cms.test.ts` | DES-CMS-1, DES-CMS-2: Mary conversion, navigation, diagnostics and Featured selection |
| `designs/picture-first/cms-description.test.ts` | DES-CMS-3: exact descriptions, omitted keys and unchanged category HTML |
| `designs/picture-first/templates/page-head.test.ts` | DES-PAG-1 renderer context: all six optional APIs, escaped metadata, anchor prefixing and unchanged omitted context |
| `designs/picture-first/templates/content-flexible.test.ts` | DES-TPL-3 renderer extensions: zero through four pictures, exact paragraphs and contact trailing text |
| `designs/picture-first/templates/media-piece.test.ts` | DES-PCE-1..2: details, declarations, validation and neighbours |
| `designs/picture-first/templates/media-render.test.ts` | DES-TPL-1, DES-PCE-2: escaped category details/images, ordered selection, immutable inputs and script bytes; ignored enquiry callback and no enquiry markup/CSS |
| `designs/picture-first/templates/media.test.ts` | DES-TPL-1, DES-PCE-2: consumed metadata/image callback validation before chrome; legacy enquiry callbacks never invoked, including invalid returns and exceptions, with complete-document equality to omission |
| `designs/picture-first/templates/piece-screens.test.ts` | DES-PCE-3, DES-SCR-1: two Mary pictures, five screens, both motion settings, with and without JavaScript |
| `designs/picture-first/package.test.ts` | DES-PKG-1: embedded CSS and isolated imports |
| `designs/picture-first/templates/` | DES-TPL-1, DES-TPL-2: renderer contracts, escaping and optional details; DES-SCR-1: Mary five-renderer Chromium matrix and Home no-JS coverage |
| `designs/picture-first/screens/` | DES-SCR-1: registry, media resolution, stylesheet diagnostics and shared browser helper |
| `designs/picture-first/skin/` | DES-TPL-1: chrome escaping, palettes and reduced motion |
| `designs/picture-first/motion/` | DES-SCR-1: curves, clocks, scroll drivers and real-browser safety |
| `designs/fixtures/mary/` | Immutable CMS JSON and WebP assets |

## Admin mark and actual pages — fab-fmcms-47

`features/pages/admin/admin-boundary.test.mjs` checks the single mark and visible Home heading across the existing fixed-theme, translated View site and pixel matrix. `features/pages/admin/profile-pages.test.mjs` compiles the real routes, including the profile save action. Its shuffled ten-page studio fixture has a Jewelry hub, five galleries, independent nav labels, a hidden page and a draft. Chromium compares the two lists, exercises the actual controller (including staged proposals), and checks empty and failed loads. The fake backend records every write and tests preservation of unrelated profile data. Complete public and export documents use the same request and compiler with the pre-edit `fixtures/fmcms47-base` sources. Pre-login and Preview now check the fixed shell and isolated drawing. The earlier fmcms46 sources and fingerprints remain immutable.

## Navigation switches and no picture enquiries — fab-fmcms-33

`gallery-all-screens.test.ts` passed all forty screen/motion/JavaScript/colour combinations,
including open phone Menu, hidden gallery titles and retained grid whole-image/order/column/Back
checks. The focused gallery/header/picture API tests and complete-document regressions passed.
`site.test.ts`, `page-title-screens.test.ts`, `templates/flow-screens.test.ts` and
`templates/piece-screens.test.ts` retain routing, title-off, gallery motion and whole-picture checks.
No gallery or picture enquiry remains. Both exported renderers retain ignored optional `askUrl`
parameters in their old positions, followed by unchanged `currentPath` and `options` slots.

Base provenance: `git show 2a9b300:<path>` was unavailable because the supplied `.git` points to
missing task-worktree metadata. Before edits, sources were saved in `/tmp/fmcms33-base`;
`fixtures/nav-base` retains the five verbatim production sources needed for independent rendering.
`navigation-base.ts` copies immutable drawing dependencies and overlays those frozen sources.
Base and candidate both use Node type stripping, not mismatched Node/Vite serialization.
Every changed fingerprint test compares complete documents after only exact switch markup/CSS
and obsolete enquiry paragraph/rule removal, and separately compares complete script strings.
Home, collection, content/contact and not-found comparisons remain unchanged. No shared CSS,
screen, motion, grid layout, Home/content/not-found or production adapter/exporter was edited.

Final executed commands/results: `node /fas/acceptance/run.mjs nav.mjs` passed independent
complete-document compatibility, the forty-case Chromium matrix, Astro check (zero errors,
zero warnings; 30 hints) and 25 named repository regressions. Its first attempt caught the
grid's remaining obsolete enquiry rule; that exact rule was then filtered locally and the
failed command rerun successfully. `node /fas/acceptance/run.mjs export.mjs` passed on its
single run: real production static builder, synthetic prefixed gallery/grid/picture artifacts,
the same forty-case offline Chromium matrix, Rebuilt history checks, and both
`features/export/gallery-all.test.mjs` and `features/pages/public/gallery-all.test.mjs`.
The separate named focused regression command passed 35 tests, including whole-picture and
motion browsers. `node /fas/docs/scripts/docs/cli.ts check --root /work` passed. FAS-managed
post-commit full checks are not claimed as executed here; no whole suite was run.

### S1-001 follow-up — fab-fmcms-33

The two reported frontend failures reproduce in `templates/media-render.test.ts` and
`templates/media.test.ts`: their old expectations required enquiry callback invocation and
validation. Those assertions now require zero invocations, no enquiry markup or obsolete CSS,
and complete-document equality for omitted/undefined callbacks and callbacks that would return
invalid values or throw. All consumed metadata/image URL validation, escaping, selection order,
immutable-input, chrome and gallery-script assertions remain. No production code, fixture,
fingerprint, clause wording or clause hash changed. Both exported renderers still retain the
ignored optional `askUrl` slot before the unchanged `currentPath` and `options` positions.

Git metadata remains unavailable. Verbatim supplied pre-edit test/README/index copies and their
SHA-256 checksums were saved before editing in `/tmp/fmcms33-s1-001-before`; the independent
`fixtures/nav-base` sources remain untouched.

Executed the two failing files before editing (two failures), then the focused command
`node --test` with `templates/media-render.test.ts`, `templates/media.test.ts`,
`templates/media-piece.test.ts`, `templates/page-head.test.ts`,
`templates/partial-details.test.ts` and `templates/flow-compatibility.test.ts`
under `frontend/tests/designs/picture-first/`: all 15 tests passed. The supplied
`node /fas/acceptance/run.mjs nav.mjs` passed independent document/script comparisons,
Chromium checks and 25 named regressions; Astro check reported zero errors, zero warnings
and 29 hints. Its initial run caught missing `site`/`original` type fields in the new synthetic
fixture; those were added before rerunning the failed check successfully.
`node /fas/acceptance/run.mjs export.mjs` passed on its single run: production static export,
prefixed gallery/grid/picture artifacts, Chromium matrix, Rebuilt history and two adapter tests.
The FAS docs index was regenerated and docs check passed. Full fixed suites remain
FAS's responsibility; this follow-up does not claim a whole-suite run.

## All pictures — fab-fmcms-32 (historical; switch drawing superseded by fab-fmcms-33)

Executed the five new focused test files above, named existing CMS/routing/package/title,
Home/gallery, picture-order, complete-document and public-copy/export regressions, plus the
real backend production-stager/build test and its offline browser. The built-grid browser
also navigates to a picture and Back with JavaScript disabled. All passed. Astro check:
zero errors, zero warnings, 28 existing hints. Current source boundaries and the changed
shared-header wiring are documented above. At that historical stage, of seventeen Mary documents,
thirteen are byte-identical; four categories differ only by exact symbol markup and its CSS.
Only the routable /pastels/landscapes fingerprint changed; its old full-document hash remains
asserted after removing precisely those additions. The existing title-off geometry assertion
now requires zero extra space: the symbol lives inside navigation, never in a content row.

The supplied export.mjs and slugs.mjs acceptance commands each ran once and passed. grid.mjs
ran once and stopped in compatibility.mjs before its visitor/browser matrix: three legacy
content/contact fingerprints differ because the expected hashes come from Node's type-stripped
function serialization while the check loads those renderers through Vite. A separate bounded
diagnostic rendered the same story from both the preserved pre-edit source and the changed
source through Vite: their complete documents are identical. Comparing the same base renderer
under Node exposes only the existing serialized frame function's whitespace and quote changes.
The existing Node complete-document regression passes unchanged. Fixing this acceptance
mismatch requires correcting the read-only runner's execution mode or expected fingerprints;
changing legacy content motion scripts to accommodate it is forbidden by this contract.
This is a named acceptance blocker, not a claimed pass. The new repository grid browser matrix
executed independently and passed all twenty screen/motion/JavaScript cases. Full fixed checks
remain FAS's responsibility; no whole suite was run here.

## Sentence links — fab-fmcms-31

Executed focused verification: sentence-links.test.ts (portable paragraph matrix at all five
exact sizes and both motion preferences), features/pages/public/sentence-links.test.mjs
(real visitor and export), features/pages/admin/draws-editor.test.mjs (compiled controls,
per-field help, nested/new/typed paragraphs and unchanged Classic/action behavior), plus
the existing content, collection-header, home-gallery, picture-order and flow-compatibility
tests. All passed; no fingerprints were recaptured. Astro check passed with zero errors,
zero warnings and 28 hints. No whole frontend suite was run.

The three supplied acceptance commands each ran once. Sentence rendering initially failed
on adjacent malformed fragments; the candidate scanner now consumes the whole malformed
candidate, and the added literal/paragraph/browser regression passes. Import acceptance
reported 26 passed and two failures on rechecking persisted compiler metadata as prose;
that issue is corrected with schema-position-specific metadata exclusion, tested against
actual saved pages while unknown value keys remain inspected. Neither initial acceptance
failure is recorded as a pass, and the commands were not repeatedly rerun.

Named acceptance blocker: /fas/acceptance/admin.mjs requires both `Probe typed` (a
contact_intro body) and `Probe rich` (a rich_text body) on every Classic content/contact
page. The unchanged SectionEditorShell.astro renders contact_intro only on Classic contact
and rich_text only on Classic content. The acceptance run reaches Classic content and
fails `Probe typed missing editor`. A bounded Chromium probe confirms all fields exist on
both Picture First templates, but those two cross-template Classic fields do not exist.
The expanded repository compiled-editor regression verifies exactly that baseline and
passes. Creating those Classic controls would violate this contract's explicit unchanged
Classic-controls requirement. The acceptance fixture/assertions need correction; production
Classic controls and serialization were left unchanged. The four fixed full checks remain
FAS's post-commit responsibility.

## Complete visitor exports — fab-fmcms-25

- `features/export/picture-first.test.mjs`: actual Node CLI on cloned Mary snapshots, all failures, broken eligible picture dimensions, drafts/collisions, strict legacy/demo checking and malformed input; actual snapshot response success, identical structured issues, missing-address Picture First 404 and no CMS/copy/admin dependency.
- backend/tests/services/export/test_picture_first_export.py: disposable DB/media/workspaces, real checker-to-ExportRun failures before Astro/shaping, build-marker validation before truncation, malformed checker/process failures and timeout cleanup without touching previous runs; real Astro build under `/folio`, final repo 404/media/documents and controlled Classic/demo comparisons against the base null gate, resolving generated asset references by contents rather than filenames.
- `features/export/static-browser.test.mjs` is invoked by that real backend build test with its temporary artifact. Chromium blocks everything except the static host, checks page headers, canonical metadata, images/links and the not-found document at all five sizes with both motion settings. A standalone invocation without that artifact skips; the backend invocation exercises it, not a skip.
- The named public adapter/copies/regressions/reasons/admin-bar tests, portable failure/package/not-found tests and existing not-found five-screen test retain live/preview/demo assertions. Only real visitor-export failure assertions changed. Existing Mary JSON and drawing goldens are untouched.
- Source staging and build/cache inputs are disposable; no dependencies or live services are used. Git status remains unavailable due to the supplied dangling worktree pointer; Git metadata was not modified.
- Executed: 32 focused backend tests plus 21 subtests; 24 named frontend tests including the existing live/admin diagnostics regressions; real static builds and Chromium; focused Ruff; Astro check with 0 errors, 0 warnings and 28 hints. The four supplied acceptance checks (`backend`, `artifacts`, `frontend`, `docs`) each ran once and all passed, including the independent real static build, Classic/demo document compatibility, five-screen not-found browser checks and another zero-error Astro check. No whole backend/frontend suite was run. FAS docs index/check regenerated and validated final-hash history and declaration tags.

### R3-001 follow-up — fab-fmcms-25

The named rejected-footer regression in `features/export/picture-first.test.mjs` failed
before the fix with a missing expected rejection. Visitor exports now throw the exact
page-naming issue and marker, preserving the technical error without invented section
metadata or copy access. Complete live and preview documents remain equal to successful
default-footer loads. The shared boundary harness can now reject footer loads.

The export test and five named public adapter/copy/recovery/reasons/admin-bar files passed
all 11 tests. Immutable Mary cms-live.json is cloned, not edited; no goldens were changed.
All four supplied acceptance checks ran once and passed, including real static Astro builds,
Classic/demo document compatibility and static-only Chromium with five-screen 404 coverage.
Astro check reported 0 errors, 0 warnings and 28 hints. FAS docs index/check regenerated and
validated final-hash history and declaration tags. No whole suite or live service was used.
Git inspection remains unavailable because the supplied worktree pointer is dangling;
Git metadata was left unchanged.

## Drawing capabilities — fab-fmcms-24

Focused offline evidence:

- Backend named files: services/cms_pages/test_draw_policy.py, test_picture_sections.py, schemas/page_content/test_page_title.py and test_contact_visit.py: 95 tests passed on disposable databases. The new cases cover raw refusals before slot stripping, nested fields, all templates, defaults, direct service and HTTP saves, atomicity, tenant/design isolation, unchanged Mary Home, exact legacy occurrence matching, edits/repairs, duplication/exchange attempts and retained schema security.
- Frontend named portable files: draws.test.ts, home-gallery.test.ts, site.test.ts, failure.test.ts, contact-sections.test.ts, picture-order.test.ts, page-title.test.ts, mary-live.test.ts, content-reading.test.ts, skin/header.test.ts, package.test.ts and templates/flow-compatibility.test.ts. All 46 named portable tests passed. The new complete-document comparison uses the supplied frozen e3a32c75 successful-routing/mapping reference, not captured candidate output. Existing goldens and Mary cms-live.json remain untouched.
- Actual compiled EditPage browser tests: draws-editor.test.mjs, drawing-notices.test.mjs, picture-limit-editor.test.ts and page-title-editor.test.ts: all four passed. They use temporary Astro builds, real Chromium, local/fake backend replies and the actual action route; no run-dependent IDs, filenames or timestamps are compared. New coverage includes all template pickers versus Classic, nested fields after list operations and layout switches, typed editing, operator restrictions, effective Home choices, media payloads and opaque legacy delete/undo. The existing limit test now requires Show all only on Classic while retaining all its guard assertions.
- Astro check reported 0 errors, 0 warnings and 28 hints; the required frontend build completed in a disposable copy. Package isolation now permits only the explicitly imported capability JSON, retaining no-filesystem and no-outside-runtime-import assertions.
- FAS docs index/check regenerated declaration tags and README cells and validated final-hash Built/Rebuilt history. Git status is unavailable because the supplied worktree pointer is dangling; Git metadata was not changed. No whole backend/frontend suite was run.
- Final supplied acceptance: backend passed 23 tests; render passed 10 including complete Mary equivalence; docs/history passed and its Astro check reported 0 errors; the real-editor admin check passed. The admin command initially stopped before tests because its absolute-path export_layouts.py helper could not import app. Retrying only that startup failure as `PYTHONPATH=. node /fas/acceptance/check.mjs admin` let the helper import from the disposable backend cwd and all browser/action assertions passed. No acceptance file or application import behavior was changed. The other three checks ran once.

### R3-001 follow-up — fab-fmcms-24

Home choice enforcement now matches every populated occurrence when above normal
capacity, including the effective first choice. The six new backend regressions failed
before the fix and pass after it: repeated prepended CTA/strip saves through direct services
and HTTP, atomic refusal, and retained legacy reorder/removal/editing without identity
exchange. The four named backend files listed above now pass 102 tests, including
second_action diagnostic precedence; focused Ruff and Pyright passed. No editor or
visitor drawing code, Mary fixture or golden changed.

The supplied render (10 tests), real-editor admin and docs/history checks passed once;
Astro reported 0 errors, 0 warnings and 29 hints. The backend check initially exposed
changed field-message precedence, corrected with an added regression; its sole rerun
passed all 23 tests. The admin helper used PYTHONPATH=. as documented above. The required
frontend build passed in a disposable copy. FAS docs index/check regenerated and validated
the final DES-ALL-3 hash and preserved earlier history. No whole suite was run.

## Drawing diagnostics — fab-fmcms-23

Executed focused evidence (from frontend):

- `node --test tests/features/pages/admin/drawing-notices.test.mjs tests/features/pages/admin/page-title-editor.test.ts tests/features/pages/admin/picture-limit-editor.test.ts`: all three passed. These build the real Astro components in temporary copies with offline fake backends, then exercise Chromium. No live service or dependency installation is used.
- `node --test --test-concurrency=1` with named files `tests/designs/picture-first/failure.test.ts`, `site.test.ts`, `home-gallery.test.ts`, `contact-sections.test.ts`, `picture-order.test.ts`, `page-title.test.ts`, `mary-live.test.ts`, `content-reading.test.ts`, `skin/header.test.ts`, `package.test.ts`, `templates/flow-compatibility.test.ts`, and `tests/features/pages/public/pictureFirst.test.ts`, `pictureFirst-admin-bar.test.ts`, `pictureFirst-copies.test.mjs`, `pictureFirst-regressions.test.mjs`, `pictureFirst-reasons.test.mjs`: 52 tests passed. All names after a directory refer to that directory. Compatibility goldens and immutable Mary JSON are unchanged.
- `npm run check` reported 0 errors, 0 warnings and 25 existing hints; `npm run build` completed. No whole backend/frontend suite was run. Git inspection remains unavailable because the supplied `.git` points to a missing worktree directory; that metadata was not changed.
- Supplied acceptance was run once at the end: `node /fas/acceptance/check.mjs reasons`, `admin` and `docs` all passed. The independent real-component build confirmed shared server loads, one draw per published row, copy dates/no-copy state, repair and Classic exclusions. Its Astro check reported 0 errors and 0 warnings (26 hints including one in the supplied test). FAS docs index/check passed with final-hash Built/Rebuilt history for fab-fmcms-23.
- Shared copy-test mocks preserve the additive original error on classic results. S1-001 exposed that disabling HMR alone still starts Vite's WebSocket listener; the SSR-only harness now also sets `server.ws: false`, without filtering or weakening the application log assertions.
- The diagnostic build checks controlled IDs and a fixed kept timestamp, not generated form IDs, media slugs, asset names or current timestamps. Copy HTML and scripts are never inserted into admin output. Draft editor checks are deliberately omitted so no stale-copy notice is claimed for an unpublished page.

### S1-001 follow-up — fab-fmcms-23

The structured-log test now occupies Vite's default port 24678 (or confirms it is already
occupied), reproducing parallel-worker contention deterministically. Before the harness fix,
the regression failed with an extra WebSocket port error. With the listener disabled, the
harness starts without logs and each real public failure still produces exactly one line.
No production code, visitor response, fixture or compatibility golden changed.

Validation: the five named public files `pictureFirst-reasons.test.mjs`,
`pictureFirst-copies.test.mjs`, `pictureFirst-regressions.test.mjs`,
`pictureFirst-admin-bar.test.ts` and `pictureFirst.test.ts` passed all eight tests together
with Node's default parallel execution. Astro check reported 0 errors, 0 warnings and
25 existing hints; frontend build completed in a disposable copy. Full suites remain
with FAS; this follow-up ran only named tests. All three supplied acceptance checks
(`reasons`, `admin`, `docs`) passed once after the fix, including the real admin build
and zero-error Astro check. FAS docs index/check passed; existing clause hashes and
fab-fmcms-23 Built/Rebuilt history remain unchanged.

## Durable Picture First copies — fab-fmcms-22

Focused commands (from frontend, never a live backend):

- `node --test --test-concurrency=1 tests/features/pages/public/pictureFirst.test.ts tests/features/pages/public/pictureFirst-admin-bar.test.ts tests/features/pages/public/pictureFirst-copies.test.mjs tests/designs/picture-first/not-found.test.ts tests/designs/picture-first/not-found-screens.test.mjs tests/designs/picture-first/package.test.ts tests/designs/picture-first/site.test.ts tests/designs/picture-first/templates/flow-compatibility.test.ts`.
- Named browser test: "DES-ALL-1 DES-SCR-1 real missing and failed pages have Picture First chrome on five screens"; Chromium at 390x844, 844x390, 820x1180, 1180x820 and 1440x900, each normal/reduced motion, with bounded waits and local immutable fixture assets.
- `astro build` completed in a disposable /tmp worktree with temporary HOME/Vite caches.
  Existing compatibility goldens and all fixture inputs are unchanged.
- Focused frontend run: 18 tests passed. All four supplied checks passed: backend
  (16 tests including migration regressions), public adapter, Chromium matrix and
  docs/ASTRO. The docs check initially caught an implicit-any in the new test;
  after its annotation fix it reported 0 errors, 0 warnings and 25 existing hints.
  The adapter check also passed after strengthening missing-address precedence
  over an unrelated media failure. No full backend/frontend suite was run.
- FAS docs `index --root /work` regenerated hashes/cells/tags, and
  `check --root /work` passed after final-hash Built/Rebuilt history was added.

Review regressions R2-001/R2-002 run with
`node --test --test-concurrency=1 tests/features/pages/public/pictureFirst-regressions.test.mjs`.
The first uses the actual page API loader against a fake backend that excludes draft
rows from its public projection, returning only the internal reservation boolean.
The second attempts newest-first completion: B must remain queued until A commits,
and a subsequent B draw must agree with durable storage without delaying visitors.
Backend boundary evidence is `backend/tests/api/endpoints/internal/test_picture_first_pages.py`:
real public-list filtering, no draft content, stale-copy setup, tenant/registered/forwarded
host isolation, strict schema refusals and no browser `/api` route.
Review validation passed: 31 focused backend tests; seven focused adapter/member/gate
and regression tests; focused Ruff and Pyright; disposable Astro build; all four
supplied acceptance checks, run once at the end (16 backend tests, adapter, ten-case
Chromium matrix, docs/Astro). Astro reported 0 errors, 0 warnings and 25 existing hints.
FAS docs index/check passed with final-hash history; no full project suite was run.
Git status/diff inspection was unavailable because the supplied `.git` points to a
missing worktree directory; that metadata was left unchanged.

The tests exercise the actual adapter with fake boundary services and a fake
internal backend. Copy GET/PUT origins and forwarded tenant hosts are asserted;
non-settling writes do not delay responses. Synchronous and asynchronous store
failures are retryable. Known unpublished/deleted/unknown addresses never read a
stale copy, including unpublished precedence over media failure and picture collisions.
The admin bar is appended to fresh/copy responses but excluded from stored HTML.
Demo links, previews, prerender and exports do not access visitor copies.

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
DES-SWT-1/2 remain Planned: export activation/failure policy is deferred, and the
picture-route exception does not meet DES-SWT-2's zero-extra-load requirement.
DES-ALL-1 explicitly spans the public adapter/backend for ordinary visitor recovery;
it does not change demo, admin-preview or export behavior.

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

## Authenticated admin shell — fab-fmcms-46

From `frontend`, run `node --test tests/features/pages/admin/admin-boundary.test.mjs`. Its in-process Astro SSR build uses production routes and tenant-scoped synthetic HTTP responses. With JavaScript enabled, Chromium checks the rendered heading, settings and controls on Classic and Picture First. It checks the fixed root variables after the Site settings controller initializes and after it redraws with an Orion draft, while the fields show saved and staged values. It also compares full, unmasked Media screenshots from two site IDs with different themes and identical visible data. Login and signup use the fixed mark and have no authenticated chrome or View site action. GET Preview reads saved drafts privately; POST previews validated unsaved content without saving.

`tests/fixtures/fmcms46-base/` retains SHA-256 provenance and pre-edit same-Vite digests. The helper compiles the actual admin without injecting older sources. The test checks the authenticated Preview read/validation boundary and compares complete Picture First public and export documents to the retained digests. No markup or assets are stripped.

Executed locally: the named admin-boundary test and `tests/features/siteConfig/settings-stage-notes.test.mjs` passed, including Chromium and the retained settings controls. Astro check reported zero errors. Both supplied acceptance checks (`behavior` and `docs`) ran once and passed. The FAS docs index was regenerated and the docs check passed. The four full post-commit gates are delegated to FAS, not counted as local results.

## Own Home and empty galleries — fab-fmcms-20, 2026-12-12

Executed evidence (not proposed):

- Both supplied acceptance commands were first run against the untouched base. Each failed
  in its behavioral preflight with `Home has no available gallery pictures`, proving the
  missing own-picture feature rather than a missing browser or tooling dependency.
- Focused `node --test --test-concurrency=1`, from `frontend`, passed 44 tests in these
  specifically named files under `tests/designs/picture-first/`: `home-gallery.test.ts`,
  `home-gallery-screens.test.ts`, `site.test.ts`, `cms.test.ts`, `templates/home.test.ts`,
  `templates/media-render.test.ts`, `templates/partial-details.test.ts`,
  `templates/flow-compatibility.test.ts`, `templates/flow-screens.test.ts`,
  `templates/page-head.test.ts`, `page-title.test.ts`, `page-title-screens.test.ts`,
  `motion/clock.test.ts`, `motion/handover.test.ts`, and `package.test.ts`.
- The new Chromium test checks 390x844, 844x390, 820x1180, 1180x820 and 1440x900 with normal
  and reduced motion. Eight fixture photos reach full visibility with matching alt/dimensions,
  independent optional words and no blank heading space. Every 200ms of a complete normal cycle
  retains a loaded visible picture; reduced mode advances by Next picture, not time. Empty
  White Sands keeps its words, name-only covers stay visible and at least 44px tall without
  interaction, all-empty indices work, and no overflow or script errors occur. Each normal-mode
  size additionally checks the first frame with JavaScript disabled. The final five-test own/empty
  rerun also passes hidden-title empty galleries with their populated introduction at all ten
  cases. Existing Featured motion, no-script and title-choice browser regressions remain intact.
- Complete SHA-256 documents for actual Mary Featured Home, pictured index and nonempty category
  were captured from the untouched base before editing. They pass unchanged, alongside existing
  compatibility fingerprints; no fixture, asset or compatibility baseline was refreshed.
- `astro check`: zero errors; `astro build`: completed. No backend, admin, route, importer,
  Classic renderer, database or live-system changes. Whole gates are delegated to FAS; the
  local iteration uses only the named affected files above.
- Final supplied acceptance, each run once against the completed implementation:
  `node /fas/acceptance/run.mjs behavior` and `node /fas/acceptance/run.mjs screens` both pass.
  Behavior includes independent validation, frozen legacy documents, 33 named regression tests,
  zero-error Astro check and wording/hash/history assertions. Screens repeats independent behavior
  and passes its own Chromium ten-case own-slide/empty-gallery matrix. No browser was skipped.
- FAS docs `index --root /work` regenerated declaration tags, applicable source README cells
  and clause-index.md; `check --root /work` passed. Built/Rebuilt history uses actual final clause
  hashes. Tests are indexed here only, with no nested test READMEs.

