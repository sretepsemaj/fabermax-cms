---
kind: reference
domain: none
status: current
---

# Footer Edit Contract

## Current Surface

Backend:

- `backend/app/models/footer.py`
- `backend/app/schemas/footer.py`
- `backend/app/services/footer/`
- `backend/app/api/endpoints/admin/footer.py`
- `backend/app/api/endpoints/public/footer.py`
- `backend/tests/api/footer/footer_flow.py`

Frontend:

- `frontend/src/features/footer/core/`
- `frontend/src/features/footer/admin/`
- `frontend/src/features/footer/public/`

## Tier 1 Footer Tasks

Allowed:

- Switch existing layout presets: `minimal`, `brand-links-copyright`, `columns`, `centered`.
- Update existing content JSON fields: `tagline`, `custom_links`, `social_links`, `copyright`.
- Toggle visibility settings.
- Update colors, border settings, logo height, link layout, and content width.
- Update visible admin UI translations.

Checks:

- Do not rename `content_json` keys.
- Do not translate enum values such as `generated`, `custom`, or `hidden`.
- Run or preserve the footer API flow contract when backend behavior changes.

## Tier 2 Footer Tasks

Allowed:

- Improve `CmsFooter.astro` layout and responsiveness.
- Improve `deriveFooterStyles` if the existing contract is preserved.
- Improve admin form layout using existing fields.

Checks:

- No new backend fields.
- No new enum values.
- Public content remains site-owner text.
- Mobile and desktop footer reviewed.

## Tier 3 Footer Tasks

Allowed:

- Add new footer settings across database model, schema, service normalization, admin API, public API, frontend types, admin UI, public renderer, and tests.

Required:

- Update `backend/tests/api/footer/footer_flow.py`.
- Note migration/backfill plan.
- Note default behavior for existing sites.
