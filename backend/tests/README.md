---
kind: reference
domain: none
status: current
---

# Backend tests

pytest, run from the repo root:

```bash
make test            # SQLite, a fresh temporary database per test
make test-postgres   # the same suite on Postgres (fabermax_cms_test)
```

No server is needed; tests call the app directly. They never touch
`backend/data/app.db`.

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
