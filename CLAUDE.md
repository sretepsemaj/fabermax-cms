---
kind: reference
domain: none
status: current
---

# FaberMax CMS

Multi-site website builder. FastAPI and SQLAlchemy backend in `backend/app`,
Astro admin and site pages in `frontend/`, Orion agent contracts in `orion/`.
Plans: `orion/workflows/site-tenancy-plan.md` (Phase 8 left) and
`orion/workflows/migration-plan.md` (moving sites off subscription builders).

## Commands

Run from the repo root unless noted.

- `make test`: run the backend pytest suite. No server needed.
- `make migration m="describe the change"`: generate an Alembic migration after
  changing a model. Review the generated file before committing.
- `.venv/bin/ruff check .` and `.venv/bin/pyright`: must both pass.
- `make main`: run backend and frontend locally.
- `cd frontend && npm run build`: verify the frontend builds.
- `cd frontend && npm run check`: type-check the frontend, `.astro` files
  included. Must show 0 errors.

## Modularity

- One concern per module. Add code to the domain folder it belongs to, for
  example `services/footer/`, never to a shared catch-all file.
- Keep files small. When a file grows past about 300 lines or takes on a
  second concern, split it by concern.
- Domain layers: `models/` tables, `schemas/` API shapes, `services/<domain>/`
  logic, `api/endpoints/<admin|public|orion>/<domain>.py` HTTP only.
- Endpoints stay thin: parse input, call one service, wrap the response.
- Services return plain dicts or schema objects; they never import from `api/`.
- Orion reaches data only through domain services, never through the database.
- The backend is the source of truth for validation. The frontend never fixes
  up data the backend accepted.
- Public pages are designed for three screens, phone, tablet and laptop, defined
  once in `backend/app/cms/screens.py` (copy: `frontend/src/styles/screens.mjs`).
  Name a screen, `@media (--laptop)`; never write a width. `tests/cms/test_screens.py`
  checks it.

## Tests

- pytest only.
- Test paths mirror `app/` paths: `app/api/endpoints/admin/footer.py` is
  tested in `tests/api/endpoints/admin/test_footer.py`.
- When a module's tests outgrow one file, the file becomes a folder named
  after the module, with one file per route: `app/api/endpoints/admin/media.py`
  is tested in `tests/api/endpoints/admin/media/test_upload.py`,
  `test_read.py`, `test_save.py`, `test_delete.py`.
- Shared test helpers live in `tests/support/`, never copied between tests:
  `contracts/` for response shapes, `payloads/` for request data and seeding,
  `helpers/` for URLs and small functions shared by a split folder.
- Every test gets a fresh temporary database from `tests/conftest.py`. Tests
  never touch `backend/data/app.db`.
- Each test checks one behavior and is named for it, for example
  `test_put_footer_requires_admin`.

## Database migrations

- The schema is versioned with Alembic in `backend/app/db/migrations/`. The app
  migrates to the latest revision on startup (`app/db/migrate.py`).
- Every model change ships with its migration in the same commit;
  `tests/db/test_migrate.py` fails when they disagree.
- Never point the alembic CLI at `backend/data/app.db`; `make migration` uses a
  throwaway database.
- Back up real data before a migration that changes or moves existing rows.

## Data rules

- System language is English: JSON keys, enum values, columns, routes.
  Only human-visible admin copy is translated.
- `snake_case` everywhere in the backend and the API.
- Request schemas are strict (`extra="forbid"`, fixed choices); read schemas
  never reject stored data. Read schemas with fixed choices inherit
  `StoredChoicesFallback` (`app/schemas/_read.py`), and input limits belong on
  request schemas only.
- Once sites exist, every query on content is filtered by `site_id`, and any
  cache key includes `site_id`.

## Git

- Never commit to `main`. Work on a branch; a human reviews before merge.
- Commit subjects are `type: message`, for example `fix: ...`, `docs: ...`,
  `refactor: ...`. Never use a parenthesized scope.
