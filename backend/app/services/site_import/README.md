---
kind: readme
domain: IMP
status: current
---

# Site import

**Status:** Current (IMP-SAV-1); page fidelity, Picture First and SEO clauses remain Planned.
**Spec:** [Moving a site into FaberMax](site-import.md)
The command is [import_squarespace.py](../../utils/scripts/import_squarespace.py).

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| [site-import.md](site-import.md) | Requirements and implementation/test evidence |
| `fetch.py` | Fetcher protocol, HTTP acquisition and limits |
| `saved.py` | Read-only saved raw pages, manifest assets, in-memory file cache and source discovery |
| `workspace.py` | Separate run workspaces and saved plans/outlines |
| `preview.py` | Import summaries |
| `html_blocks.py` | Source HTML content extraction |
| `squarespace/` | Existing Squarespace reader |
| `folder/` | Artist-owned file imports |
| `apply/` | Existing mapping, outlines and writer |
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
on each call. Live/folder imports retain their best-effort behavior. Saved colors
use saved HTML and stylesheets, honoring `--keep-design` and `--family-colors`.

## Verification

Synthetic fixtures and temporary databases only; no provider or real source:

```bash
cd backend
python -m pytest -q tests/services/site_import/test_saved.py tests/utils/scripts/test_import_squarespace_saved.py
python -m pytest -q tests/services/site_import/test_fetch.py tests/services/site_import/apply/test_writer.py tests/utils/scripts/test_import_squarespace.py
```

See [backend tests](../../../tests/README.md) for executed gate results and
independent acceptance limitations. The helpers are in
`backend/tests/support/helpers/site_import_saved.py`, built on the existing
made-up Squarespace fixtures. Raw/network errors remain import errors, while
programming errors are not swallowed.
