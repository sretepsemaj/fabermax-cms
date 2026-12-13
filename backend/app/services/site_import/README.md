---
kind: readme
domain: IMP
status: current
---

# Site import

**Status:** Saved-copy import (IMP-SAV-1), Picture First page fidelity (IMP-PAG-1/2/3) and draw-before-save (IMP-PF-1) are built with focused checks passing. Their clauses remain Planned because the FAS docs tool cannot cite Python yet. R3-001 is the explicit gallery menu-place limit below. IMP-SEO-1/2 remain Planned and unimplemented.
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
| `html_blocks.py` | Source HTML content extraction |
| `squarespace/` | Classic reader plus explicit Picture First fidelity HTML, navigation and source identities |
| `folder/` | Artist-owned file imports |
| `apply/` | Classic/starter/outline mapping, Picture First source-led mapping and shared validated writer |
| `apply/prepared.py` | Read-only upload/page preparation, reserved identities and their persistence |
| `apply/drawing.py` | Prospective visitor snapshot, real checker and picture-first-check.json |
| `apply/visibility.py` | Compare imported words and resolved images to each route's HTML |
| `colors/` | Old-site palette recovery |
| `web/` | Public web address checks |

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
on each call. Classic live/folder imports retain their best-effort behavior. Saved colors
use saved HTML and stylesheets, honoring `--keep-design` and `--family-colors`.

## Picture First pages

The actual target site's identity.page_design selects the Picture First mapper for
Squarespace live and saved sources. It wins over starters and optional outlines;
no provider is called and no starter pages or dressing are injected. Folder imports
and Classic reader/mapping behavior remain unchanged.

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
These checks do not implement SEO.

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
