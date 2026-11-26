---
kind: spec
domain: MED
status: planned
appendix: none
---

# Picture details

**Status:** Planned (implementation delivered; Python/Astro declaration indexing is not supported by the documentation checker). Governing spec for the `MED` domain
([registry](../../../../architecture.md#domain-code-registry)), covering the picture details kept
in `backend/app/services/media/`.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Details](#details) | MED-SIZE-1, MED-SQS-1 | 2 Planned (built, focused checks passing; indexing gap) |

## Details

### MED-SIZE-1

**A picture has a size, kept as written.**
A picture MUST have an optional Size, kept as free display text exactly as typed, edited in the
admin picture card beside Price and shown on the picture's public page when set.

*Why:* an artist states size in her own words, such as "19 x 26 inches (image size)".

Status: Planned · Partial evidence: implementation and focused checks passing.
Implemented in `backend/app/models/media.py`, `backend/app/schemas/media.py`,
`frontend/src/features/media/images/admin/components/edit/LibraryFields.astro`,
`frontend/src/features/media/images/public/components/PieceDetail.astro`
Focused verification: `backend/tests/services/media/test_piece_details.py`,
`backend/tests/services/media/test_size_migration.py`, `frontend/src/features/media/tests/size.cjs`
(API, migration and frontend mapping/wiring checks; rendering reviewed).

### MED-SQS-1

**A site's picture details can be recovered from Squarespace.**
A script MUST fill a site's pictures' size, price, medium and notes from saved Squarespace gallery
pages, exactly as written there, matching each by category and title; without `--apply` it MUST
change nothing and report what it would change, and it MUST report every item it cannot match.

*Why:* the import from Squarespace lost every price and size; her own words must come back intact.

Status: Planned · Partial evidence: implementation and focused checks passing.
Implemented in `backend/app/utils/scripts/set_piece_details_from_squarespace.py`,
`backend/app/services/media/squarespace_details.py`, `backend/app/services/media/squarespace_recovery.py`
Focused verification: `backend/tests/services/media/test_piece_details.py`,
`backend/tests/services/media/test_squarespace_details.py` (isolated galleries, dry-run,
application, matching isolation and injected flush rollback).

## Recovery use

Run `python backend/app/utils/scripts/set_piece_details_from_squarespace.py --site SLUG --folder DIRECTORY`
against saved gallery JSON. Inspect the JSON report before adding `--apply`; application commits
all matched changes together. No site is created and no network requests are made.

Focused checks: from `backend/`, run pytest on the three test files above; from the root,
run `node frontend/src/features/media/tests/size.cjs`. The frontend script checks real normalization,
image mapping and export reading plus conditional component/save wiring, not browser layout.
