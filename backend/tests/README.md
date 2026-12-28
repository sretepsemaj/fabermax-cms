---
kind: reference
domain: none
status: current
---

`services/test_picture_first_creation.py` applies every registered starter and design family on a fresh tenant, checks canonical storage, and draws generated drafts and fictional/migration demo snapshots with the real offline export checker. `services/export/test_picture_first_export.py` checks the publish-ready documents and retained 404, including legacy settings and local builds.

The page API fixtures use drawable sections and default gallery filters. Tests of historical rows seed those rows directly: grandfathered content can round-trip, but cannot authorize new invisible content. Schema, layout ownership, failed-save atomicity and tenant checks remain independent of design identity.

# Backend tests

pytest, run from the repo root:

```bash
make test            # SQLite, a fresh temporary database per test
make test-postgres   # the same suite on Postgres (fabermax_cms_test)
```

No server is needed; tests call the app directly. They never touch
`backend/data/app.db`.

For the Picture First header/menu stage, run `tests/utils/scripts/test_keep_picture_first_look.py`, `tests/services/site_import/test_header_menu.py` and `tests/api/endpoints/admin/menu/test_read.py` with pytest. The complete-document comparison invokes the operator command separately from `frontend/tests/designs/picture-first/keep-documents.test.mjs`.

For DES-CRD-4 the story tests below also check word alignment, size and strict colour, including low-contrast publication/export. `tests/services/site_config/test_story_words_colors.py` exercises refusal, clearing, tenant isolation, historical reads and omission on unrelated updates.

For DES-CRD-2/3 run `tests/schemas/page_content/test_story_choices.py` and `tests/services/cms_pages/test_story_choice_saves.py` for enum validation, omission and reset, admin writes and published/export settings on both templates and designs. The import test below checks both choices before and after preparation.

For the legacy DES-CNT-3 field run `tests/schemas/page_content/test_picture_split.py`, `tests/services/cms_pages/test_story_split_saves.py` and `tests/services/site_import/test_picture_first.py::test_import_omits_picture_split_even_after_template_validation`. They cover presence-sensitive schema dumps, service and HTTP saves, template transitions and import omission before and after media resolution and validation.

## Where things live

| Folder | What it holds |
| --- | --- |
| `api/endpoints/<admin\|public\|internal>/` | one file per endpoint module, or a folder with one file per route |
| `api/orion/` | Orion's routes |
| `services/`, `schemas/`, `db/`, `core/`, `utils/` | the matching `app/` folders |
| `support/contracts/` | response shapes, shared by every test that reads a domain |
| `support/payloads/` | request bodies and seed data |
| `support/helpers/` | URLs and small functions shared by a split folder |
| `fixtures/` | files read by tests: images, stored page content |

The rules (paths mirror `app/`, one behavior per test, helpers never copied)
are in the repo's `CLAUDE.md`.

## Doorways, grids and old look — fab-fmcms-39

New script tests: test_import_squarespace_look.py and test_import_squarespace_look_compat.py.
Shared sources/workers are listed in support/helpers/README.md. The non-discoverable
[base fixtures](fixtures/import-look-base/README.md) freeze the supplied untouched 33ef491
Python sources before editing, with full commit provenance and SHA256 manifest. Both sides
use ordinary Python imports in disposable copied backends and identical module environments.
Comparisons preserve reader/mapper and persisted page/media/redirect/menu semantics and
actual acquired/stored image bytes; only generated references/IDs and timestamps normalize.
Explicit new Picture First presentation fields are the only permitted semantic difference.

Focused runs use synthetic live fetchers and saved resources, temporary databases, writable
/tmp copies/HOME/Vite caches, bounded real checker subprocesses and telemetry disabled.
They verify direct ordered first-picture doors, caption/extra-picture advice, shop grids,
look reports, exact proposed/saved palette/fonts and isolated look-only on hand-edited sites.
Missing saved files, unsafe/unmapped links, incompatible flags, unknown fonts, unmatched
logos and failed drawing/validation have explicit coverage. No frontend test changes.

Executed: 81 tests in the final focused look/shop/colour group passed; four frozen-base
live/saved compatibility cases passed; named existing regressions and targeted gate reruns
passed. Focused Ruff/Pyright and the FAS docs check passed. Supplied acceptance ran once:
joyce 4 passed, compat 1 plus 26 passed, docs passed, look 5 passed and 2 failed. The two
failures are in the immutable acceptance preservation helper, which masks site_config and
site_configs instead of the actual site_config_settings table. Required look/name updates
therefore remain in its supposedly non-look comparison. Repository preservation tests use
SiteConfig.__tablename__ and pass. This acceptance mismatch is reported as a blocker, not
silently skipped or counted as passing; no immutable tests or database names were changed.

## Shops and Home doorways — fab-fmcms-34

[Service tests](services/site_import/README.md) add test_picture_first_shop.py for product size
and price rules, empty-shop provenance, real Home-copy comparison, source-hub precedence and
title/description advice. [Script tests](utils/scripts/README.md) add
test_import_squarespace_shop.py for synthetic live/saved preview/apply through the actual drawing
gate, all redirects, menu order, captions, positive/zero/missing-variant prices, sold-out products,
nine untitled gallery photos, checked/saved fields and pre-fresh/replace refusal.
[Shared helpers](support/helpers/README.md) include site_import_shop.py, with fixed source-led
expectations and uniquely coloured images. All network access is denied and databases disposable.
The two new test files passed: 37 tests. Named existing reader/fidelity/findings tests also passed.
The supplied shop and compatibility acceptance commands ran once each, passing 7 and 73 tests;
the latter includes frozen-base reader/mapper, full semantic persistence and printed-output
comparisons for both Mary-like Picture First and Classic imports. Focused Ruff and Pyright passed.

## All pictures addresses — fab-fmcms-32

Executed services/media/test_gallery_all.py and test_paths.py: reservation, uploads and renames,
unchanged legacy `all` on unrelated saves, normal suffix collisions, excluded/deleted rows,
case-insensitive namespaces, tenant isolation and read-only importer batch/fresh preparation.
Only synthetic images and disposable databases/files are used. The frontend explicitly tests
that a legacy `all` picture remains in the grid but has no separate picture route there.

Executed services/export/test_picture_first_export.py::test_real_picture_first_export_final_not_found_and_offline_browser:
the unmodified production stager/build emits every eligible grid artifact with `/folio` links
and own canonical metadata, and the existing offline browser verifies built paths without CMS
access. The test's grid assertions extend, not replace, the existing page/picture/404 checks.
Focused Ruff and Pyright checks passed for changed backend implementation/test files.
The named import-gate and visibility regressions also passed (34 tests). The gate's original
fourteen-route assertion remains after subtracting exactly the newly expected gallery grid
addresses; each additional route must actually contain the grid, and checked/persisted picture
identities, read-only preparation and failure-before-write assertions remain unchanged.

## Plain sentence imports and code refusal — fab-fmcms-31

Executed focused tests: services/site_import/apply/test_plain_text.py and
services/site_import/test_sentence_import.py cover paragraph conversion, strict sentence
links, page/item identity rewriting, documents and surrounding words, token-safe splitting,
visible-code refusal, live/saved real drawing and exact pre-fresh state preservation.
Retained regressions passed in services/site_import/apply/test_visibility.py,
services/site_import/test_picture_first.py, services/site_import/test_fidelity_corrections.py,
utils/scripts/test_import_squarespace_picture_first_gate.py,
utils/scripts/test_import_squarespace_fidelity.py,
utils/scripts/test_import_squarespace_picture_first.py and
utils/scripts/test_import_squarespace.py. Old HTML-prose assertions now require plain
paragraphs and inline tokens; Classic assertions and drawing goldens were not weakened.
Only fake acquisition and disposable databases/files are used.

## Picture First draw-before-save — fab-fmcms-27

The current implementation adds import-owned read-only preparation and a real visitor/export
checker gate for live and saved Picture First imports. No renderer, schema or model changes.
The R3-001 menu conflict below is now an explicit limit: galleries remain under their collection,
in collection order, with a printed/saved not-moved menu-place record. The two live/saved
findings cases are ordinary passing tests, not expected failures.

Written evidence: utils/scripts/test_import_squarespace_picture_first_gate.py and
services/site_import/apply/test_visibility.py, using support/helpers/site_import_gate.py
and the existing synthetic Mary-like source helpers. Tests observe the real bounded Node
subprocess before any mutation; checked file paths/slugs/dimensions match persistence.
They cover cached acquisition, clean/rejected preview, refused apply/fresh/replace on populated
sites, unchanged rows/deletion state/document bytes/redirects/design, multiple bad pages,
ignored paragraphs, missing pictures/titles, malformed protocol, missing HTML and process
failure/timeout. No mocked success replaces real drawing. All acquisition is fake or saved
synthetic bytes; databases and storage are disposable.

Executed commands from /work (with PYTHONPATH=backend and ASTRO_TELEMETRY_DISABLED=1):

```bash
python -m pytest -q backend/tests/services/site_import/test_picture_first.py backend/tests/services/site_import/apply/test_visibility.py backend/tests/utils/scripts/test_import_squarespace_picture_first.py backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py backend/tests/utils/scripts/test_import_squarespace.py backend/tests/services/site_import/apply/test_writer.py backend/tests/utils/scripts/test_import_squarespace_saved.py
python -m pytest -q backend/tests/services/export/test_picture_first_export.py
cd frontend && node --test --test-concurrency=1 tests/features/export/picture-first.test.mjs
```

Observed: 97 focused import tests, 16 existing export tests, and 4 frontend export tests passed.
The export tests include literal default success stdout, default/opt-in issue-byte equivalence,
real static export and offline browser verification. Targeted Ruff and Pyright passed with
zero errors/warnings. After the final fresh-import logo-preservation correction, reran
`python -m pytest -q backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py backend/tests/services/site_import/apply/test_visibility.py`: 21 passed, including clean non-mutating preview and the retained logo in the prospective snapshot. Targeted Ruff/Pyright passed again.
No whole backend/frontend suite is claimed; FAS runs its fixed gates.

Both supplied acceptance commands were executed once against temporary writable copies:
`node /fas/acceptance/run.mjs gate` passed (29 tests), and
`node /fas/acceptance/run.mjs docs-export` passed (final clause hashes/history, 4 frontend
export regressions, literal default success stdout, Astro check: 614 files, 0 errors,
0 warnings, 28 hints). `node /fas/docs/scripts/docs/cli.ts index --root /work` regenerated
the index; `node /fas/docs/scripts/docs/cli.ts check --root /work` passed (52 clauses,
84 documents) after removing generated Python bytecode directories, not documenting them.
The supplied .git pointer names an absent external worktree directory, so Git status/commit
operations are unavailable in this container; changes remain in the provided worktree.

## Picture First imports — fab-fmcms-26

Written tests: services/site_import/test_picture_first.py and
utils/scripts/test_import_squarespace_picture_first.py, with new synthetic JSON/HTML
fixtures under fixtures/site_import/squarespace and shared helper
support/helpers/site_import_picture_first.py. These exercise source-led mapping and
real live/saved CLI/writer persistence, including starter/outline precedence, ordered
words/photos/menu, empty pages/galleries, documents, contact/email, exact source-address
redirects and links, recursive drawable-field checks and persisted not-moved reports.
Additional regressions cover nonidentical slideshow, equal empty pages, nested pages,
renamed hubs, source metadata, unsupported blocks, overflow words, inline document words
and preflight failure before mutation. Network is denied; only synthetic bytes and each
test's temporary database are used. No provider is required.

Executed evidence: the two new files plus named existing reader, page, writer, saved,
CLI and saved-CLI files passed together (110 tests). Focused Ruff and Pyright passed.
No whole suite or frontend execution was performed for this backend-only stage.
Static inspection: the new reader mode leaves Classic extraction unchanged; the target
identity selects mapping before starters/outlines, and structural parents are written
without the menu grouping operation. This is not evidence for IMP-PF-1 or IMP-SEO-1/2.
Independent acceptance executed once per supplied command: fidelity passed (4 tests);
rules passed (79 tests), including current Built hashes and named Classic/saved regressions.
The FAS documentation check passed (52 clauses, 84 documents). Full fixed gates remain
for FAS; these focused and independent results do not claim a whole-suite/frontend run.

### Picture First import review — R3-001, R3-002, R3-003

Written: services/site_import/test_picture_first.py adds alias equivalence with
unsupported blocks and gallery-description omission/ordered-word checks.
utils/scripts/test_import_squarespace_picture_first_findings.py adds real live/saved
CLI persistence with --starter, alias redirects, reports for both alias addresses,
and gallery-item video/iframe/form reports in preview/apply summaries and JSON.
The additive picture-first-unsupported.html fixture and focused helper preserve
existing fixture meanings. Network remains denied; databases and assets are temporary.

Executed: these two files, the existing Picture First CLI file and named Classic
reader/page files: 40 passed, 2 strict xfails. Focused Ruff and Pyright passed.
The xfails are the unresolved R3-001 live/saved visible-gallery menu regression;
--runxfail confirms both fail at the expected flat-menu assertion after real writer
persistence, not during setup. They are not passing acceptance evidence.

Static inspection: CmsPage and Picture First rendering share nav_parent_id/nav_order
between collection structure/order and menu nesting/order. R3-001 requires separating
those concerns in out-of-scope persistence and consumers; no importer-only workaround
was applied that would break collection parentage or order. R3-002 and R3-003 are fixed.
No whole suite or frontend execution was performed for this review stage.
Both supplied acceptance commands ran once: fidelity passed (4 tests), rules passed
(79 tests, including named Classic/writer/saved regressions). They do not exercise
the visible-gallery menu conflict and therefore do not resolve R3-001. The docs
check passed (52 clauses, 84 documents); existing clause hashes/Built history remain
unchanged because the normative spec and its evidence lines were not edited.

## Home choice reservations — fab-fmcms-24, R3-001

services/cms_pages/test_draw_policy.py adds repeated prepended CTA/strip attempts through
both update_admin_page_db and real temporary-database HTTP saves. It checks field/section
messages, atomic title/path/content refusal, fresh and duplicate identities, saved-choice
reordering/removal, identity-exchange refusal and effective-choice edits/replacement.
The existing Mary fixture test still verifies her allowed CTA edit and legacy reorder.

Executed: this file plus services/cms_pages/test_picture_sections.py,
schemas/page_content/test_page_title.py and schemas/page_content/test_contact_visit.py:
102 passed, including a second_action diagnostic-precedence regression. All six new
prepend/exchange cases failed before the policy fix and passed after it. Focused Ruff
and Pyright passed. Only named tests ran, using existing disposable-database fixtures.
The supplied backend acceptance passed all 23 tests after correcting the field-message
precedence exposed by its initial run.

## Durable Picture First copies — fab-fmcms-22

DES-ALL-1 tests use the existing fresh migrated temporary database and anonymous
TestClient; no real database, server filesystem copy or browser credentials:

- `db/migrations/test_picture_first_page_copies.py`: upgrade/downgrade/re-upgrade,
  columns, unique site/path key and cascading foreign key.
- `models/test_picture_first_page_copy.py`: actual uniqueness and site-delete cascade,
  including SQLite installations whose connections do not enable foreign_keys.
- `services/test_picture_first_copies.py`: SHA-256, UTC date, changed replacement,
  trigger-observed non-rewrite, restarted session and concurrent tenant-scoped upserts.
- `api/endpoints/internal/test_picture_first_copies.py`: both internal methods,
  registered domains, forwarded hosts, tenant isolation, unknown hosts/designs,
  strict body/query validation, unsafe/encoded paths, UTF-8 size limit and no /api route.

Run these four named files plus `db/test_migrate.py` with pytest. Focused Ruff and
Pyright accompany them; the four supplied acceptance checks run once at the end.
No full backend suite or PostgreSQL server is required for this stage's SQLite proof.

## Saved-copy imports — fab-fmcms-19, 2026-12-12

Requirement: [IMP-SAV-1](../app/services/site_import/site-import.md#imp-sav-1).
Usage and acquisition format: [site import](../app/services/site_import/README.md).

Written tests:

- `services/site_import/test_saved.py`: exact FixtureFetcher plan equivalence and raw
  body/header behavior, source discovery, optional-page notes and essential failures,
  bytes/types/query normalization, local/download caching and caller-specific limits,
  absent folders/manifests, malformed manifests, unsafe/symlink/missing/unreadable files,
  and propagation of programming errors.
- `utils/scripts/test_import_squarespace_saved.py`: exclusive CLI sources, fresh diagnostic
  workspaces, read-only snapshots, saved HTML/CSS colors and design flags, real saved/live
  apply equivalence, outline reuse, and all-failure preflight before fresh/replace on a
  populated site. Also explicitly retains live missing-image/document best-effort behavior.
- `support/helpers/site_import_saved.py`: temporary runs built from the existing made-up
  Squarespace fixture helper. Network requests are denied; intentional binary fallback is
  faked. No provider, real import folder or real database is used.

Executed evidence (separate from static inspection):

- Focused new tests: 45 passed. Existing named fetch/writer/CLI regressions: 40 passed.
- Backend gate, `cd backend && python -m pytest -q`: 2252 passed, 3 existing PostgreSQL-only
  skips (no PostgreSQL test URL), 45 subtests passed. These skips are not acceptance evidence.
- Backend lint/type gate, `ruff check .` and `pyright`: clean, zero type errors.
- Frontend check gate, in a temporary writable copy using preinstalled dependencies:
  `npm run check` (zero errors) and `npm run build` passed. No frontend files were edited.
- Frontend tests gate: documented design-suite command, 136 passed, none skipped;
  the six additional named page/editor/settings regression files also passed (9 tests).

Static inspection confirms mapping, writer, media address generation, redirects and
live/folder acquisition behavior were not changed. The new CLI gate runs before clearing,
replacement, writer, redirects, style guide or design updates. Cached acquisition is proven
by removing the temporary source assets at the writer boundary in the successful apply test.

Independent acceptance: `node /fas/acceptance/run.mjs reader` passed (8 tests).
`node /fas/acceptance/run.mjs apply` reached 9 passing tests (including Current/hash/history
and destructive preflight) and one failure described below. Its follow-on regressions were
run separately (the 40 named tests above), not credited as a passing acceptance command.

Independent acceptance limitation: `/fas/acceptance/proof.py` compares `Media.slug` verbatim
between two imports, including an untitled gallery image. Existing
`app/services/media/images/uploads.py` uses a new UUID-based file key as that image's slug
on each upload. Thus even two live imports differ. The repository equivalence test asserts
that this slug equals the generated file key and normalizes only that random identity;
all titled slugs, content, bytes, ordering, pages, documents and redirects are compared.
A separate temporary diagnostic using the unchanged acceptance helper also executed two
live imports and confirmed that the sole difference was this untitled image's random slug
(1 diagnostic test passed). The immutable acceptance test cannot pass that assertion without
normalization or an out-of-scope change to media-address semantics. Its source and fixtures
were not edited.

Documentation tooling limitation: FAS generates the clause index and preserves Built
history, but its source analyzer recognizes only JS/TS files under the adopted frontend
source root. Its Current-clause checker reports the actual Python implementation paths
as "not a source file". No unrelated frontend declaration or Policy exemption is substituted
for the truthful Python implementation citations. Supporting Python citations (and the
backend source root) requires an operator/tooling change outside this contract's scope.
