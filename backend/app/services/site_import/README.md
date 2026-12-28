---
kind: readme
domain: IMP
status: current
---

# Site import

**Routing today (DES-ONE-1):** Live and saved Squarespace sources use the Picture First import path regardless of historical target design. Folder input is a separate import format. The earlier Classic comparison runs below describe their original releases, not selectable designs. The local migration demo also produces Picture First snapshots with local picture dimensions and strict export checking.

**Status:** Saved-copy import (IMP-SAV-1), Picture First page fidelity (IMP-PAG-1/2/3/4/5/6) and draw-before-save (IMP-PF-1) are built with focused checks passing. Their clauses remain Planned because the FAS docs tool cannot cite Python yet. R3-001 is the explicit gallery menu-place limit below. IMP-SEO-1/2 are implemented and remain Planned for the same documentation-tool limitation.
**Spec:** [Moving a site into FaberMax](site-import.md)
The command is [import_squarespace.py](../../utils/scripts/import_squarespace.py).

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| [site-import.md](site-import.md) | Requirements and implementation/test evidence |
| `fetch.py` | Fetcher protocol, HTTP acquisition and limits |
| `acquired.py` | Picture First live preflight binary cache |
| `saved.py` | Read-only saved raw pages, manifest assets, in-memory file cache and source discovery |
| `workspace.py` | Separate run workspaces and saved plans/outlines |
| `preview.py` | Import summaries |
| `look_read.py` | Named role findings and catalogue-only font choices |
| `look_page.py` | Visible header, title, image and role-bearing elements |
| `look_css.py` | Bounded static selector, cascade, inheritance and variable reader |
| [font_lookalikes.json](font_lookalikes.json) | Import-only substitutions from named source families to catalogue keys |
| `look.py` | Nonmutating look proposals, reports, checked snapshots and validated presentation-only writes |
| `html_blocks.py` | Source HTML content extraction |
| `seo_words.py` | Plain meaningful source SEO and equivalent-field selection |
| [squarespace/](squarespace/README.md) | Classic reader plus explicit Picture First fidelity HTML, navigation, shop adaptation and source identities |
| `folder/` | Artist-owned file imports |
| [apply/](apply/README.md) | Classic/starter/outline mapping, Picture First source-led mapping and shared validated writer |
| `apply/prepared.py` | Read-only upload/page preparation, reserved identities and their persistence |
| `apply/descriptions.py` | Source-priority picture descriptions and page/part review advice |
| `apply/text_chunks.py` | Paragraph-first plain splitting with indivisible link tokens, named unsplittable errors and adjacent picture spill; retained legacy rich-text utility |
| `apply/plain_text.py` | Plain paragraphs, strict sentence links, label comparisons and import-owned reserved-identity rewriting |
| `apply/collection_header.py` | Collection/gallery sentence prose and separate acquired document links |
| `squarespace/fidelity_structure.py` | Layout/content classification and source structure |
| `apply/seo.py` | Factual bounded draft SEO, collisions, defaults and retained-source summary |
| `apply/drawing.py` | Prospective visitor snapshot, real checker and picture-first-check.json |
| `apply/visibility.py` | Compare imported words and resolved images to each route's HTML |
| `colors/` | Old-site palette recovery |
| `web/` | Public web address checks |

DES-GAL-3 address allocation: apply/prepared.py shares media/_paths.py's reserved gallery
slug `all`. Read-only preparation chooses the normal next suffix using surviving same-tenant,
same-namespace rows and earlier batch reservations; fresh/replacement/deleted-row semantics
are retained. This does not rewrite existing rows or change acquisition, redirects or imports
beyond allocating that reserved address. Executed evidence: backend/tests/services/media/
test_gallery_all.py covers batch/survivor and fresh preparation without database mutation.

## Shops and Home doorways — fab-fmcms-34

Picture First reads shops as ordered galleries through the existing product reader. An actual
source collection hub wins unchanged; otherwise --collection names a new parent and occupies
the first gallery's previous menu position. Shop banners and new-collection numeric slug suffixes
are removed without changing raw archives. Empty shops also require a collection; refusal precedes
fresh/replace work. Prices are positive strings, trailing inch sizes have their own field, and
no stock state is mapped. Missing gallery/product titles have numbered, page-specific review advice.

Home's genuine displayed copies become aliases, including /thanks. The fab-fmcms-39 mapping
below replaces the earlier own-photo/outside-story mapping. Classic and Mary's source-hub
results, shared schema/writer, renderer and drawing gate remain unchanged.

Focused test files: backend/tests/services/site_import/test_picture_first_shop.py;
backend/tests/utils/scripts/test_import_squarespace_shop.py. Their synthetic fixture is
backend/tests/support/helpers/site_import_shop.py; no real database or network is used.
Executed: the two new test files passed (37 tests); existing test_picture_first.py,
test_fidelity_corrections.py, test_import_squarespace_fidelity.py and
test_import_squarespace_picture_first_findings.py passed. The supplied acceptance commands
node /fas/acceptance/run.mjs shop and node /fas/acceptance/run.mjs compat each ran once and
passed (7 and 73 tests respectively). Compatibility compares complete reader/mapper results,
persisted semantics and printed output to frozen base functions for Mary-like Picture First
and Classic imports, normalizing only generated identities. Focused Ruff and Pyright passed.
Git metadata was unavailable; pre-edit copies were preserved outside the worktree instead.
The four fixed full checks remain FAS's responsibility; no whole suite was run here.

## Doorways, grids and the old look — fab-fmcms-39

Named combined or split click instructions become one doorways section: each door keeps its
first source picture and description, a title-case doorway name and an ordinary safe link.
Internal targets resolve to replacement pages; only shop-joined galleries use the collection.
Outside targets go directly outside, with only http changed to https, no redirect following or
manufactured page/menu entry. Extra pictures, captions and unplaceable words are reported with
source page/part identity. Shop and shop-joined galleries open as grid; hubs and other galleries
keep their existing modes. The visibility checker excludes only top-level opens_as configuration.

Picture First imports read the actual home and bounded own sheets through the colour reader's
existing acquisition policy. No builder/font sheets, binaries or template code are installed.
Role colours use the existing readable palette builder. Font roles use catalogue names/aliases;
unavailable families choose a deterministic category alternative (Georgia, system sans or the
listed display alternative), explained in the report. Sole declared families are an explicitly
reported fallback; continuous header values use nearest existing discrete settings. Missing or
ambiguous findings retain safe values and say why. Unmatched logos are reported, not acquired.

look-report.json and printed found/proposed values accompany each new Picture First run.
The proposed identity, palette, fonts and header enter the real all-page/picture gate before
any fresh/replace/content/look writes. Application uses the checked media reservations and
validated settings/header services; unrelated settings are not normalized or overwritten.

`--look-only --from <url>` or `--look-only --saved <run>` reads only home/own CSS on an existing
site. It previews unless `--apply`; content/destructive flags are refused. Historical design values do not prevent a look preview. A minimal saved source needs source_url metadata, home HTML and required own
sheets. Missing saved resources refuse without network fallback or settings changes. No page,
media, redirect, menu, SEO, organizer or whole-site gate work runs in look-only mode.

Focused evidence: tests/utils/scripts/test_import_squarespace_look.py and
 test_import_squarespace_look_compat.py, the changed shop tests and visibility tests. The frozen
pre-edit Python sources in backend/tests/fixtures/import-look-base identify full commit
33ef4912b58d478aae84672ffa43018550ba70a4 and hashes; ordinary Python subprocesses restore them
into disposable copies and compare reader/mapper, persisted pages/media/redirects/menu and
actual image bytes. Only explicit Picture First look fields differ; Classic settings also match.
No frontend, export, header implementation or drawing schema was changed.

Executed focused evidence: the final shop/look/colour-reader group passed 81 tests; the
frozen-base comparison passed all four live/saved Mary/Classic cases. Named existing
Mary/Classic, saved, fidelity, findings, settings and gate regressions were executed; the
retained no-extra-fetcher gate assertion passed after lazy stylesheet acquisition was fixed.
Focused Ruff and Pyright passed. The FAS docs check passed.

All four supplied acceptance commands ran once. Joyce passed (4 tests), compatibility
passed (1 doorway test plus 26 compatibility/regression tests), and clause history passed.
Look acceptance had 5 passes and 2 failures: its immutable
/fas/acceptance/fixture.py unchanged_except_look masks permitted changes only in tables
site_config and site_configs, whereas SiteConfig.__tablename__ is site_config_settings.
Thus both look-only apply cases fail solely because required presentation changes remain
unmasked by that helper. Repository tests compare the actual model table and preserve all
other rows/fields/files. This is a named acceptance blocker for IMP-LOOK-3 verification,
not a passing acceptance result. No acceptance file, table name, schema or migration was
changed to bypass it. The four fixed post-commit full checks remain FAS's responsibility.

## Header identity and observed fonts — fab-fmcms-45

Only a title or logo in the visible masthead counts. The innermost named title keeps its
written case unless the source explicitly transforms it. A words-only title clears a prior
logo; a real image uses the existing media matcher without acquisition. Without a header
title, the proposal reports its fallback: document title, available store name, then address.
An id-based masthead bounded apart from the page content can contain a separate tagline;
only the named brand supplies the title. A page-wide `#header` does not outrank its nested masthead.
Layout comes from the container
that arranges both branding and menu; flex styles on the links alone are not evidence.

The earlier sole-face fallback is superseded. The reader matches static top-level rules
and inline declarations against the role elements, not selector names or loaded faces.
It supports type, class, id, simple attributes, `:root`, compounds, child and descendant
selectors. Conditional rules and unsupported selectors do not establish a font reading.
Page-wide navigation tweaks do not exclude the page's paragraphs or headings. A `font`
shorthand competes with the longhands at its own cascade position, including inline and after
variable substitution; an unreadable shorthand is not evidence for the previous family.
An unused variable or `@font-face` isn't evidence; absent or conflicting families are reported.

Catalogue names, stacks and aliases win. The importer-only table then pairs Proxima Nova
(including Typekit's `proxima-nova`) with Montserrat for its geometric sans lettering,
Futura with Jost for its geometric forms, and Adobe Garamond Pro with Cormorant Garamond
for its old-style serif forms. Other unlisted faces use the existing category fallback.
Every report gives the family found, catalogue key set, and reason, without installing fonts.

## Saved runs

```bash
python backend/app/utils/scripts/import_squarespace.py --site demo --saved /path/to/run
python backend/app/utils/scripts/import_squarespace.py --site demo --saved /path/to/run --apply
```

Exactly one of `--from`, `--folder`, and `--saved` is accepted. Saved mode uses
`plan.json` only to discover `source_url`, falling back to a raw sitemap header.
Raw pages are reread through the normal reader and mapping; the new plan is
written to a new run workspace. The saved folder is never updated.

A raw record is `raw/<first 16 hex digits of SHA256(URL)>.txt`, with its exact
URL on the first line and its unmodified body afterwards. Pictures are listed
in `pictures/manifest.json` under `downloaded`; documents in
`documents/manifest.json` under `documents`. Entries need only `source` and
`file` (relative to that manifest's folder). Binary lookup ignores query strings;
HTTP file fallback retains the requested query and is allowed only for an
unlisted address. Missing or unsafe indexed files fail without replacement.

Saved apply acquires every final-spec image/document before clearing, replacing,
writing pages/files, redirects or design. It reports all failures and leaves the
site unchanged. Successful bytes are cached for the writer, with limits checked
on each call. Folder imports retain their separate file-acquisition workflow. Live and saved Squarespace imports both preflight assets and derive the source look; the saved route uses saved HTML and stylesheets.

## Picture First pages

Every live or saved Squarespace source uses the Picture First mapper. It wins over starters and optional outlines; no provider is called and no starter pages or dressing are injected. Preview uses a detached default configuration if this tenant has not yet saved settings. Folder inputs still use the folder reader and recipe planner; generated landing pages use photos and a site link.

Source Home photos, galleries (including empty ones), content, documents and contact
use only the existing drawable write fields and normal CMS validation. Content keeps
four pictures at most, retaining later pictures' words as text. The source home's main
navigation supplies labels and order; gallery structural parentage never enables a
hidden menu entry. A linked-image hub supplies the collection address/name and gallery
order, without Classic suffix cleanup. Exact source identities resolve internal links
and redirects using each picture's reserved, checked and then stored slug.

Forms and unsupported parts are listed by old page path at the end of preview/apply
and in not-moved.json beside the new plan.json. Source runs remain read-only. Picture
First live and saved imports acquire all final-spec assets before mutation and reuse cached
bytes. Before clear/replace, uploads, documents, pages, redirects or design writes, import-owned
preparation reserves file paths/slugs, decodes image dimensions and serializes prospective pages
with normal CMS helpers and the site's actual settings. The export service invokes the real
Picture First checker with --include-html; visitor rendering and normal export output are unchanged.
The gate compares imported text (including unknown value fields) and resolved image paths to
route HTML, including slideshow data rendered by the visitor. It preserves owner-facing drawing
errors and section metadata, checks every page and eligible picture route, and refuses on lost
content, absent HTML, invalid protocol, process failure or timeout. Heading/picture pairs stay
together and document-link groups use the source page heading to meet existing drawing rules.

Every completed check writes picture-first-check.json beside plan.json, with an issues array
(empty on success). Preview acquires and checks too, explicitly saying whether --apply would be
refused; content rejection still returns 0 for a completed preview, while operational errors
return 1. Apply rejection returns 1 before destructive work, even with --fresh or --replace.
No rollback-based staging, target-site files or rows are used to check a prospective import.
Those earlier checks cover fidelity and the drawing gate; the SEO-focused checks below cover the additional draft metadata and private review state.

## Sentence links and code refusal — fab-fmcms-31

Picture First words are now plain paragraphs, not HTML. Inline nondocument anchors keep
sentence position as `[words](address)`; undrawable targets keep their labels and get a
page/part report. Internal tokens are rewritten inside site_import after reserved item
slugs exist, using the existing identity service without modifying redirects. Collection
and gallery introductions use the same conversion. Documents remain acquired and listed;
words around them remain in order. Home mapping and picture descriptions are unchanged.

Plain field limits exclude obsolete wrappers, prefer paragraph boundaries and preserve
whole link tokens during oversized-paragraph fallback. Rewriting is followed by another
length check; unsplittable tokens fail with a named page/section report. Pictures without
short adjacent prose use empty bodies, never fake HTML. The four-picture cap remains.

The real pre-save visitor/export checker now rejects visible escaped code and unconverted
drawable tokens with `Code shown as words:`, retaining page/section/part identity. Actual
anchor labels count as prose, not their URLs. Invalid/partial tokens remain literal, and
unknown imported fields remain inspected. Head/style/script and anchor attributes do not
count as visible words. The all-before-mutation gate is unchanged.

Executed: backend/tests/services/site_import/apply/test_plain_text.py;
backend/tests/services/site_import/test_sentence_import.py;
backend/tests/services/site_import/apply/test_visibility.py;
backend/tests/services/site_import/test_picture_first.py;
backend/tests/services/site_import/test_fidelity_corrections.py;
backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py;
backend/tests/utils/scripts/test_import_squarespace_fidelity.py;
backend/tests/utils/scripts/test_import_squarespace_picture_first.py;
backend/tests/utils/scripts/test_import_squarespace.py. These focused tests passed offline,
including synthetic live/saved imports, actual drawing and exact refusal-state preservation.

## Saved-copy fidelity corrections — fab-fmcms-30

Layout, moved-image, spacer and divider wrappers do not create omission failures; real
unsupported descendants still do. Missing picture descriptions use source title, nearby
section heading or numbered page/site words. Generated descriptions are advice records in
not-moved.json (`description written, please check`, with page, part and actual text), not
`not moved:` failures. They are prepared before drawing and persisted unchanged, without
inventing Home captions. Long prose uses paragraph-first bounded rich-text chunks, with
sentence/whole-word fallback for oversized paragraphs and adjacent pictured-text spill.
The four-story-picture limit and draw-before-save checker are unchanged.

The original fab-fmcms-30 representation kept collection captions in page_header.intro
and non-cover links in page_header.links. fab-fmcms-31 above replaces nondocument links
with inline tokens while retaining the document list. Documents use the existing acquisition and rewriting helpers. Classic
imports retain their separate mapping and link shapes.

Executed focused evidence: backend/tests/services/site_import/test_fidelity_corrections.py;
backend/tests/utils/scripts/test_import_squarespace_fidelity.py;
backend/tests/services/site_import/test_picture_first.py;
backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py;
backend/tests/utils/scripts/test_import_squarespace_picture_first.py;
backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py;
backend/tests/utils/scripts/test_import_squarespace.py;
backend/tests/schemas/page_content/test_collection_links.py;
backend/tests/schemas/page_content/test_media.py. These use synthetic/fake-network sources
and temporary databases, including actual live/saved preview/apply and the real checker.
Git metadata still points to an unavailable external worktree; it was not altered.

All three supplied fab-fmcms-30 acceptance commands ran once. Collection drawing/editor
acceptance passed (including actual action payload persistence, strict backend validation,
five-screen browser checks, frozen base comparison and unchanged fingerprints). Clause
history/Astro acceptance passed with zero errors and warnings. Import acceptance reported
16 passed and two failures: both live/saved cases passed their real CLI preview/apply,
checker, ordered descriptions/reports/text, omission and persisted hub/document assertions,
then failed at the additional redraw call. Its read-only test_import.py line 140 uses
Path(__file__).resolve().parents[5]/frontend, resolving outside the copied worktree to
/tmp/<acceptance-run>/frontend instead of /tmp/<acceptance-run>/work/frontend. The resulting
FileNotFoundError is an acceptance-path blocker, not recorded as a pass. Acceptance files
and the export service were not modified or bypassed. The four fixed full checks remain
FAS's post-commit responsibility; missing external Git metadata prevents a local commit.

## SEO and private review — fab-fmcms-28

Picture First live/saved imports carry source SEO through the plan and spec. Before drawing,
prepare_seo builds factual bounded page titles/descriptions, reserves surviving titles and
proposes site defaults. The checked snapshot and saved SEO agree; previews and failed gates
leave defaults, metadata and review marks unchanged. Classic, folder and starter mappings
retain their existing behavior. Preview/apply print page and retained-source SEO counts.

Imported pages are marked for review only after the gate succeeds. A successful admin save
clears the private flag only for an actual SEO title/description change or seo_checked: true.
Comparison trims both sides and equates empty/whitespace with None; same-value full-form,
content-only and unrelated saves retain the mark. Only private admin list/detail projections
carry it; marked-page editors offer an initially unticked acknowledgement in the existing form.
Picture metadata is computed at drawing time for all Picture First
pictures, including later additions, using the routed published gallery title and first material.

Focused verification: backend/tests/services/site_import/apply/test_seo.py;
backend/tests/utils/scripts/test_import_squarespace_seo.py;
backend/tests/api/endpoints/admin/cms_pages/test_seo_review.py;
backend/tests/db/test_seo_review_migration.py;
frontend/tests/features/pages/public/pictureFirst-seo.test.mjs;
frontend/tests/features/pages/admin/seo-list.test.mjs.
These checks run offline with temporary migrated databases and real drawing/Chromium; picture
compatibility removes only the permitted head tags against the prior head formula, not body,
styles, scripts or other metadata. Existing goldens are unchanged.

### Review-state follow-up — fab-fmcms-29

Executed focused verification: backend/tests/api/endpoints/admin/cms_pages/test_seo_review.py,
test_read.py, test_update.py and test_update_content.py; backend/tests/db/migrations/test_picture_first_page_copies.py;
backend/tests/db/test_seo_review_migration.py; backend/tests/utils/scripts/test_import_squarespace_seo.py;
frontend/tests/features/pages/admin/seo-review-editor.test.mjs and seo-list.test.mjs.
These cover real HTTP updates, unchanged/changed/cleared metadata, transient acknowledgement,
validation rollback, tenant scoping, private editor detail and public/internal/export separation,
actual compiled editor/action behavior, and migration 0018's own parent with 0019 present.
Ruff followed by root Pyright passed. Astro check in a disposable copy reported zero errors
and zero warnings (28 hints). Import/generation behavior and production migrations/models were
not changed; static review confirms only the two existing creation test calls gained their
intended optional metadata arguments. The four fixed full checks remain FAS's post-commit checks;
no whole suite was run during this stage. Git metadata still points outside the container.

### Earlier executed validation and acceptance blocker — fab-fmcms-28

The focused SEO tests above pass, as do the named existing import/gate, admin read/update,
migration and public/internal projection checks. Focused Ruff and Pyright pass; Astro check
reports zero errors and zero warnings. Existing complete-document fingerprints pass unchanged.

All three supplied fab-fmcms-28 acceptance commands ran once. admin-docs passed, including
Chromium labels, final clause hashes/history and Astro check. Backend acceptance reported
20 passed and three failures during fixture creation: /fas/acceptance/test_seo.py creates
Sentinel and Migration page with content={"sections": []}, omitting the required
schema="page.sections.v1". Picture acceptance passed its picture cases, then failed at its
non-picture reference assertion: /fas/acceptance/frontend.mjs supplies /about sections without
that same required schema, so the existing mapper returns classic instead of page. The
immutable fixtures need the schema field; accepting those invalid shapes would change the
validation and non-picture drawing behavior this contract explicitly preserves. Acceptance
files were not edited or bypassed. These two commands are not recorded as passing.

Git inspection/commit and baseline-commit execution remain unavailable because /work/.git
points to a missing external worktree directory; Git metadata was not changed. FAS retains
responsibility for the four fixed full checks; no whole suite was run during implementation.

## Review findings

R3-002 is fixed: Home/slideshow equivalence ignores the omission record's page address,
while retaining reports under both original addresses when the alias merges.
R3-003 is fixed: unsupported gallery-item description parts retain their surrounding
words and are reported with gallery, item and part identity in saved reports and summaries.

R3-001 is a decided limit: a gallery that was in the old main menu stays under its collection,
in collection order. Each such gallery gets one source-page/menu-part not-moved record:
`menu place not moved: this gallery was in the old menu; it is listed under <collection page name>`.
Preview and apply print/save this for live and saved sources. There are no independent menu
parent/order fields or renderer changes. The live/saved tests in
backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py now pass normally,
asserting this report and preserved structural parentage/order.

## Verification

Synthetic fixtures and temporary databases only; no provider or real source:

```bash
cd backend
python -m pytest -q tests/services/site_import/test_picture_first.py tests/utils/scripts/test_import_squarespace_picture_first.py tests/utils/scripts/test_import_squarespace_picture_first_findings.py tests/utils/scripts/test_import_squarespace_picture_first_gate.py
python -m pytest -q tests/services/site_import/test_saved.py tests/utils/scripts/test_import_squarespace_saved.py
python -m pytest -q tests/services/site_import/test_fetch.py tests/services/site_import/apply/test_writer.py tests/utils/scripts/test_import_squarespace.py
```

See [backend tests](../../../tests/README.md) for executed gate results and
independent acceptance limitations. The helpers are in
`backend/tests/support/helpers/site_import_saved.py`, built on the existing
made-up Squarespace fixtures. Raw/network errors remain import errors, while
programming errors are not swallowed.
