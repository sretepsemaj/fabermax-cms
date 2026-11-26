---
kind: reference
domain: none
status: current
---

# Page Edit Contract

## Current Surface

Backend:

- `backend/app/models/cms_pages.py`
- `backend/app/schemas/cms_pages.py`
- `backend/app/services/cms_pages/`
- `backend/app/cms/templates/`
- `backend/app/api/endpoints/admin/cms_pages.py`
- `backend/app/api/endpoints/public/cms_pages.py`
- `backend/tests/api/cms_pages/`

Frontend:

- `frontend/src/pages/[...path].astro`
- `frontend/src/pages/[collection]/[category]/index.astro`
- `frontend/src/pages/[collection]/[category]/[slug].astro`
- shared layout in `frontend/src/layouts/`

## Tier 1 Page Tasks

Allowed:

- Owner-authored page content changes through existing page contracts.
- Existing template/preset choices.
- Metadata/content fields already present in schema.

Checks:

- Public content is not translated unless the owner asks.
- Slugs, route identifiers, and JSON keys stay stable.

## Tier 2 Page Tasks

Allowed:

- Scoped frontend rendering changes for existing page data.
- Template visual refinements without backend contract changes.

Checks:

- No new page schema fields.
- Public routes still resolve.
- Existing page tests or smoke checks pass.

## Tier 3 Page Tasks

Allowed:

- New template fields.
- New page templates.
- New API-visible page capabilities.

Required:

- Backend schema/service updates.
- Frontend renderer support.
- Public/admin tests or flow checks.
- Migration/default plan for existing pages.
