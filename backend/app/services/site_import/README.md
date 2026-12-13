---
kind: readme
domain: IMP
status: current
---

# Site import

**Status:** Saved-copy import (IMP-SAV-1) and Picture First page fidelity (IMP-PAG-1/2/3) are built with focused checks passing, except the known visible-gallery navigation blocker R3-001 described below. Their clauses remain Planned because the FAS docs tool cannot cite Python yet. IMP-PF-1 (draw-before-save) and IMP-SEO-1/2 remain Planned and unimplemented.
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
and redirects after the uploader returns each picture's actual stored slug.

Forms and unsupported parts are listed by old page path at the end of preview/apply
and in not-moved.json beside the new plan.json. Source runs remain read-only. Picture
First live imports also acquire all final-spec assets before mutation and reuse cached
bytes. This is drawable-content mapping, not IMP-PF-1's draw-before-save gate or SEO.

## Review findings

R3-002 is fixed: Home/slideshow equivalence ignores the omission record's page address,
while retaining reports under both original addresses when the alias merges.
R3-003 is fixed: unsupported gallery-item description parts retain their surrounding
words and are reported with gallery, item and part identity in saved reports and summaries.

R3-001 remains blocked: a visible gallery's menu parent/order cannot currently be
independent of its collection parent/order. CmsPage has only nav_parent_id and nav_order;
both menu levels and the Picture First collection renderer consume those fields.
Clearing the gallery's menu parent or replacing its order would break collection
parentage/order. A complete fix needs an approved independent persisted representation
and corresponding menu/renderer changes, outside this import-only scope (which excludes
model migrations and frontend changes). The live/saved CLI regression in
backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py is marked
strict xfail for this unresolved finding, not counted as passing evidence.

## Verification

Synthetic fixtures and temporary databases only; no provider or real source:

```bash
cd backend
python -m pytest -q tests/services/site_import/test_picture_first.py tests/utils/scripts/test_import_squarespace_picture_first.py tests/utils/scripts/test_import_squarespace_picture_first_findings.py
python -m pytest -q tests/services/site_import/test_saved.py tests/utils/scripts/test_import_squarespace_saved.py
python -m pytest -q tests/services/site_import/test_fetch.py tests/services/site_import/apply/test_writer.py tests/utils/scripts/test_import_squarespace.py
```

See [backend tests](../../../tests/README.md) for executed gate results and
independent acceptance limitations. The helpers are in
`backend/tests/support/helpers/site_import_saved.py`, built on the existing
made-up Squarespace fixtures. Raw/network errors remain import errors, while
programming errors are not swallowed.
