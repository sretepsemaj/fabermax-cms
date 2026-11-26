---
kind: reference
domain: none
status: current
---

# Header Edit Contract

## Current Surface

Backend:

- `backend/app/models/header_nav.py`
- `backend/app/schemas/header_nav.py`
- `backend/app/services/header_nav/`
- `backend/app/api/endpoints/admin/header_nav.py`
- `backend/app/api/endpoints/public/header_nav.py`

Frontend:

- `frontend/src/features/headerNav/core/`
- `frontend/src/features/headerNav/admin/`
- `frontend/src/features/headerNav/public/`

## Tier 1 Header Tasks

Allowed:

- Switch existing layout presets.
- Update colors, spacing, sticky behavior, logo height, font settings, and border settings.
- Update visible admin UI translations.
- Update nav item labels/content through existing contracts.

Checks:

- Existing enum values only.
- Admin/public API response envelope still uses `ok`, `data`, `meta`, and `error`.
- Public content labels remain owner-authored.

## Tier 2 Header Tasks

Allowed:

- Refine public header layout inside `frontend/src/features/headerNav/public/`.
- Refine admin controls inside `frontend/src/features/headerNav/admin/`.
- Improve responsive behavior without backend changes.

Checks:

- No backend contract changes.
- Desktop and mobile layout reviewed.
- No admin-only logic imported into public rendering.

## Tier 3 Header Tasks

Allowed:

- Add a new supported setting or preset across model, schema, service, API, frontend, and tests.

Required:

- Compatibility note in run log.
- Updated schema/types on both backend and frontend.
- API flow test or equivalent contract test.
