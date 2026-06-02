# Backend API Contract Tests

These tests are HTTP contract scripts for the FastAPI backend. They are not a
full CI suite yet. Their job is to prove that each endpoint returns a stable
shape that humans, frontend code, and future agents can rely on.

Every covered endpoint should make these basics predictable:

- top-level `ok/data/meta/error`
- stable `meta.resource`
- stable `meta.action`
- predictable success payload keys
- predictable error envelopes

## Test Backend

Use two separate backend lanes:

| Lane | Command | Port | Data |
| --- | --- | --- | --- |
| Local development | `make main` | `4000` | `.env.local` and `.env.keys` |
| Isolated tests | `make test-main` | `4010` | `backend/data/test/test.db` |

The test scripts default to `http://localhost:4010` through
`tests.api._helpers.get_base_url()`. This keeps contract tests away from the
normal local development database unless `BASE` is explicitly set.

From the repo root:

```bash
make test-main
```

This resets the test DB, clears test media, seeds `admin / test-password`, and
starts Uvicorn on `http://localhost:4010`.

## Coverage Map

| Domain | Admin Flow | Public Flow | Resource(s) | Notes |
| --- | --- | --- | --- | --- |
| Auth | `admin_auth_flow` | none | `admin.auth` | login cookie, me, logout, unauthorized |
| Site config | `site_config_flow` | included | `admin.site_config`, `public.site_config` | singleton update, public reflect, restore |
| Header nav | `header_nav_flow` | included | `admin.header_nav`, `public.header_nav` | singleton update, public reflect, restore |
| Footer | `footer_flow` | included | `admin.footer`, `public.footer` | singleton update, public reflect, restore |
| CMS pages | `cms_pages_flow` | included | `admin.pages`, `public.pages` | create, read, patch, visibility, delete |
| CMS templates | `cms_templates_flow` | none | `admin.page_templates` | read-only list/get contract |
| Assets | `assets_flow` | included | `admin.assets`, `public.assets` | upload, publish, media cleanup, delete |

## Known Gaps

This baseline covers the standardized domain folders listed above. Admin
`site_profile`, admin `i18n`, and Orion workflows should get their own design
pass before being treated as covered by this contract suite.

Run a flow from `backend/`:

```bash
python3 -m tests.api.admin.admin_auth.admin_auth_flow
python3 -m tests.api.admin.site_config.site_config_flow
python3 -m tests.api.admin.header_nav.header_nav_flow
python3 -m tests.api.admin.footer.footer_flow
python3 -m tests.api.admin.cms_pages.cms_pages_flow
python3 -m tests.api.admin.cms_templates.cms_templates_flow
python3 -m tests.api.admin.assets.assets_flow
```

## Domain READMEs

Each admin domain folder has a `README.md` that explains:

- what the domain proves
- which endpoints are covered
- which response shape matters
- which numbered scripts run in order
- whether a state file is used
- whether the flow mutates the test DB or filesystem

Read the domain README before changing a test. The README is the briefing for
future agents and maintainers.

## Standard Layout

Use this structure when adding or revising a domain:

```text
backend/tests/api/admin/<domain>/
  00_<method>_<operation>.py
  01_<method>_<operation>.py
  <domain>_flow.py
  <domain>_state.py
  <domain>_contract.py
  README.md

backend/tests/api/public/<domain>/
  test_<operation>.py
  <domain>_public_flow.py
  contract.py
```

Not every domain needs every file. Read-only domains may only have list/get
scripts. Singleton domains usually get original state, update, verify public
reflection, and restore.

## State Files

Some flows write temporary state files so later scripts can use IDs, file keys,
or session cookies created by earlier scripts.

State files are ignored by Git and should be removed by successful flows:

```text
backend/tests/api/admin/admin_auth/.admin_auth_state.json
backend/tests/api/admin/assets/.assets_state.json
backend/tests/api/admin/cms_pages/.cms_pages_state.json
backend/tests/api/admin/footer/.footer_state.json
backend/tests/api/admin/header_nav/.header_nav_state.json
backend/tests/api/admin/site_config/.site_config_state.json
```

If a flow crashes, deleting the state file and rerunning from the first step is
usually the simplest recovery path.

## Important Rules

- Do not run destructive endpoint tests against production.
- Prefer `make test-main` before running backend API tests.
- Keep tests small enough to run one endpoint at a time.
- Keep flows as importers of endpoint scripts, not duplicate logic.
- Use admin endpoint tests to create the state that public endpoint tests read.
- Clean up test-created records and generated media at the end of each flow.

## Manual Test DB Prep

`backend/tests/scripts/prepare_test_db.py` creates and seeds the test DB. It does
not start the backend.

Usually use:

```bash
make test-main
```

Only run the prepare script directly when debugging:

```bash
cd backend
python3 tests/scripts/prepare_test_db.py --reset
```

If you run the prepare script by itself, the backend will not use that DB unless
Uvicorn is started with matching `DATA_DIR`, `DB_PATH`, and `DATABASE_URL`.
