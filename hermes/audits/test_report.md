# Backend Test Audit

## Executive Summary

The backend tests are useful as manual HTTP contract smoke flows, but they are not yet a reliable backend test suite. They document the expected `ok/data/meta/error` envelope well and cover several CMS API happy paths, but they depend on a running server, seeded admin credentials, mutable persistent data, ordered execution, and local JSON state files. That makes them weak for fresh-machine/VPS reproducibility and risky as a guardrail before building the intent engine.

Confirmed scope audited: `backend/tests/`, `backend/tests/api/`, helper/state files imported by those tests, and required backend config files including `backend/app/requirements.txt`, `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/db/session.py`, `backend/app/db/init_db.py`, and `backend/app/utils/scripts/create_admin_user.py`. I did not run the HTTP flows because they mutate live backend state and no isolated test server/database setup is defined in the test suite.

## What Looks Good

- `backend/tests/api/_helpers.py` centralizes envelope assertions for success, error, list, and page shapes. This is the strongest part of the suite.
- The tests consistently verify that API responses do not fall back to FastAPI's default `detail` wrapper.
- CMS pages and assets have multi-step admin/public flows that exercise create/read/update, public visibility, and delete behavior.
- Footer, header nav, and site settings flows verify that admin updates are visible through public API endpoints.
- Orion tests already assert capabilities, summary, proposal, and apply shapes for site settings, site profile, and contact page flows.
- The tests are readable as scripts and often print "AGENT CHECK" messages that explain the contract being validated.

## Main Risks

- The suite is not self-contained. Tests call `BASE` over HTTP, defaulting to `http://localhost:4000`, and require an already running backend.
- The suite is stateful and order-dependent. Assets and CMS page delete tests require state files written by earlier CRU scripts.
- Several flows mutate real persistent site settings, footer, header nav, site profile, pages, and media without restoring original state.
- `requests` is imported by nearly every HTTP test but is not listed in `backend/app/requirements.txt`.
- Login setup is duplicated and inconsistent: some tests use `ADMIN_USERNAME`/`ADMIN_PASSWORD`, while many hard-code `admin`/`password`.
- Test commands in comments are often stale relative to the current package layout, making them hostile to future agents.
- Coverage is contract-heavy but validation-light: request validation, authorization failures, edge cases, and media file behavior are thin.

## Folder Structure Review

Current structure is domain-oriented under `backend/tests/api/`, which is a practical starting point:

- `backend/tests/api/admin/assets/`
- `backend/tests/api/admin/cms_pages/`
- `backend/tests/api/admin/cms_templates/`
- `backend/tests/api/admin/footer/`
- `backend/tests/api/admin/header_nav/`
- `backend/tests/api/admin/site_settings/`
- `backend/tests/api/admin/admin_auth/`
- `backend/tests/api/orion/`

The main structure problem is semantic drift. Public tests for pages and assets live under `backend/tests/api/admin/.../public/`, even though they exercise `/api/public/v1/...`. That makes admin/public separation harder to scan.

There are also committed/generated artifacts inside the test tree: `__pycache__` entries and `.assets_state.json` / `.cms_pages_state.json` were present during audit. The state JSON files are part of the flow design, but they should not be treated as stable source artifacts.

## Naming Review

Naming is understandable but inconsistent:

- Files like `test_assets_cru.py`, `test_assets_d.py`, and `test_cms_pages_cru.py` communicate flow order only if the reader already knows the convention.
- Flow wrappers like `assets_flow.py` and `cms_pages_flow.py` help, but their comments reference stale module paths such as `python3 -m tests.api.assets.assets_flow`.
- Domain names vary between folder and endpoint language: `site_settings` tests validate `admin.site` / `public.site`; `cms_pages` tests validate `admin.pages` / `public.pages`.

Recommended naming direction: keep the current scripts, but make names more explicit when touched, for example `admin_assets_create_read_update_flow.py`, `admin_assets_delete_flow.py`, and `public_assets_contract_flow.py`.

## Helper Function Review

`backend/tests/api/_helpers.py` is valuable and should remain small. It confirms exact envelope keys, metadata shape, error shape, list shape, and `data.page` shape.

Confirmed gaps:

- Login helpers are duplicated across most files instead of shared. Examples: `backend/tests/api/admin/footer/footer_flow.py`, `backend/tests/api/admin/header_nav/header_nav_flow.py`, `backend/tests/api/admin/site_settings/site_settings_flow.py`, `backend/tests/api/admin/assets/admin/test_assets_cru.py`, and Orion flows.
- Entity contract helpers are duplicated. Asset contract keys are repeated in admin and public asset tests; page contract keys are repeated in admin and public page tests.
- Shared state helpers write JSON beside tests: `backend/tests/api/admin/assets/assets_state.py` and `backend/tests/api/admin/cms_pages/cms_pages_state.py`. This is simple but brittle for parallel runs, interrupted runs, and clean checkouts.
- The helper assertions usually check required keys but often allow extra response keys, except the top-level envelope and auth user object. That is a reasonable smoke-test compromise, but it is not a strict API schema.

## Contract Coverage Review

The suite gives useful coverage for:

- Top-level envelope shape through `assert_api_success` and `assert_api_error`.
- `data.items` plus `meta.count` for lists.
- `data.page` for CMS pages.
- `data.asset` for asset detail responses.
- Admin/public read-after-write for footer, header nav, and site settings.
- Orion capability/summary/proposal/apply response shapes.

Important contract gaps:

- Request error contracts are thin. There are few checks for invalid payloads, missing required fields, invalid enum values, malformed JSON, duplicate paths, invalid upload types, oversized upload, or invalid IDs/file keys.
- Public routes are mostly checked for happy-path visibility. They do not consistently assert that admin-only fields are excluded or that public endpoints reject admin-only mutations.
- The tests do not define a single machine-readable contract fixture for request/response bodies. Future agents must infer shape from Python assertions spread across many files.
- Tests do not verify response headers, cookie security attributes, cache behavior, or media/static file serving.

## Admin/Public Separation Review

Admin/public separation is partially covered:

- CMS pages public list verifies only published pages are exposed and hidden pages return `PUBLIC_PAGE_NOT_FOUND`.
- Public assets verify deleted assets are not exposed and featured assets are published/featured.
- Footer, header nav, and site settings verify public reads reflect admin updates.

Confirmed weaknesses:

- Public tests are nested under `backend/tests/api/admin/.../public/`, which obscures ownership.
- Admin auth requirements are checked for Orion capabilities, but not broadly for admin CMS pages/assets/footer/header/site endpoints.
- There are no confirmed tests that public endpoints reject write methods or that unauthenticated admin writes fail consistently.

## Auth And Setup Review

Auth coverage is useful but too narrow.

`backend/tests/api/admin/admin_auth/admin_auth_flow.py` checks login, `/me`, logout, `/me` after logout, and bad password. It also verifies `data.user` shape and session cookie presence.

Setup risks:

- The auth flow hard-codes `admin` / `password`.
- Some asset and CMS page CRU tests read `ADMIN_USERNAME` and `ADMIN_PASSWORD`, but delete, footer, header nav, site settings, and Orion tests hard-code credentials.
- `backend/app/utils/scripts/create_admin_user.py` defaults to `admin` / `password`, but test comments do not consistently tell a fresh runner to execute it.
- `backend/tests/api/admin/assets/admin/test_assets_cru.py` defaults `ADMIN_PASSWORD` to `admin`, while many other flows use `password`. That is a confirmed inconsistency.

## Agent-Friendliness Review

The tests are partially agent-friendly because they print explicit "AGENT CHECK" statements and encode many response shapes in plain Python assertions.

They are not yet friendly enough for autonomous future agents because:

- There is no top-level backend test runner or manifest explaining sequence, prerequisites, and side effects.
- Stale comments point to wrong module paths.
- Scripts are not discoverable by standard test tooling. Files named `*_flow.py` will not be collected by pytest, and there is no pytest config or unittest harness.
- Tests mutate durable content without cleanup in several flows, so a future agent cannot safely run "all backend tests" without knowing the blast radius.
- The request/response shapes are spread across local constants rather than centralized fixtures or schema helpers.

## Reproducibility Review

Fresh-machine/VPS reproducibility is the suite's biggest weakness.

Confirmed reproducibility blockers:

- No backend test requirements file includes `requests`, even though tests import it.
- The suite assumes a running backend at `BASE`, defaulting to `http://localhost:4000`.
- The suite assumes an admin user exists and that its password matches test expectations.
- Tests use the default SQLite data path unless the runner manually sets `DATA_DIR` / `DB_PATH`.
- State files under `backend/tests/api/admin/assets/.assets_state.json` and `backend/tests/api/admin/cms_pages/.cms_pages_state.json` can be left behind or missing depending on interrupted flow order.
- Several flows permanently change persisted CMS settings and pages. `backend/tests/api/orion/contact_page_flow.py` creates `/orion-contact-test` and does not delete it.

I could not verify an official documented backend test command because no backend README, pytest config, tox config, setup config, or pyproject test config was found in the audited backend config surface.

## Missing Test Coverage

- Assets: invalid file type, oversized upload, missing file, slug/path uniqueness, media file existence, thumbnail generation, public media URL accessibility, deletion cleanup semantics, pagination/filtering/sorting.
- `cms_pages`: duplicate paths, invalid paths, invalid templates, partial update edge cases, content normalization for each template, navigation ordering, unpublished admin visibility after update, public method restrictions.
- `site_settings`: invalid theme shapes, null handling, logo path validation, restore behavior, public field filtering.
- `header_nav`: invalid enum values, null color handling, public read-only enforcement, restore behavior.
- Auth: missing credentials, inactive user, cookie flags, session expiry, CSRF assumptions if applicable, unauthenticated access for every admin write endpoint.
- Media: static `/media` serving, uploaded file path correctness, thumbnail path correctness, missing media behavior.
- Templates: all template default content and normalization behavior, not only images template and page template list/get.
- Orion backend flows: negative payloads, invalid proposal apply, apply target mismatch, cleanup after page creation, model-enabled deterministic strategy, and more detailed intent flow assertions.

## Recommended First 5 Improvements

1. File path: `backend/tests/api/_helpers.py`
   Current issue: Login setup is duplicated and credential defaults diverge across tests.
   Why it matters: Auth drift makes fresh runs fail for reasons unrelated to API contracts.
   Suggested improvement: Add a shared `get_base_url()` and `login_admin()` helper that reads `BASE`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` consistently; update tests only when they are otherwise touched.
   Risk level: low

2. File path: `backend/app/requirements.txt`
   Current issue: Tests import `requests`, but `requests` is not declared.
   Why it matters: A fresh VPS can install backend requirements successfully and still be unable to run backend tests.
   Suggested improvement: Add a separate backend test requirements file or document/install `requests` as a test dependency. Prefer a small `backend/tests/requirements.txt` if application runtime dependencies should stay minimal.
   Risk level: low

3. File path: `backend/tests/api/admin/assets/assets_flow.py` and `backend/tests/api/admin/cms_pages/cms_pages_flow.py`
   Current issue: Ordered CRU/public/delete flows rely on local state files and stale run comments.
   Why it matters: Future agents need one reliable command and clear sequence; interrupted runs leave stale state.
   Suggested improvement: Fix module path comments and add a small non-destructive runner/README that lists prerequisites, exact commands, side effects, and cleanup expectations.
   Risk level: low

4. File path: `backend/tests/api/admin/footer/footer_flow.py`, `backend/tests/api/admin/header_nav/header_nav_flow.py`, `backend/tests/api/admin/site_settings/site_settings_flow.py`
   Current issue: These flows overwrite persistent singleton settings and do not restore original values.
   Why it matters: Tests can pollute developer/VPS data and make later failures order-dependent.
   Suggested improvement: Capture original response bodies and restore them in `finally` blocks, or clearly mark these as manual destructive smoke flows until restoration is added.
   Risk level: medium

5. File path: `backend/tests/api/admin/admin_auth/admin_auth_flow.py` plus representative admin endpoint flows
   Current issue: Auth coverage checks the auth endpoints but not unauthenticated access across admin CMS assets/pages/settings/header/footer endpoints.
   Why it matters: API contract protection before the intent engine must include admin boundary enforcement, not just successful admin calls.
   Suggested improvement: Add small unauthenticated checks for one read and one write per admin resource, expecting the standard `ADMIN_AUTH_UNAUTHORIZED` envelope.
   Risk level: medium

## Do Not Change Yet

- Do not switch wholesale to pytest before deciding whether these scripts are intended as manual smoke flows or CI tests. Pytest would improve discovery, fixtures, setup/teardown, and reporting, but it also requires a deliberate isolated app/database fixture design.
- Do not rewrite all response contract assertions into a schema framework yet. The current helper style is understandable and cheap to extend.
- Do not broaden tests into frontend, Docker, or deployment behavior as part of this cleanup. Keep the immediate focus on backend API contracts and reproducible backend setup.
- Do not add model-enabled Orion tests until there is a deterministic fake/stub strategy. Current disabled/not-configured assertions are safer for local and VPS runs.

## Suggested Follow-Up Audit Tasks

- Audit backend app endpoints against the existing test coverage matrix to identify exact missing admin/public routes.
- Audit `.gitignore` and repository state for generated `__pycache__` and test state JSON files.
- Create a backend-only reproducibility checklist: install deps, set `DATA_DIR`, start server, seed admin, run flows, cleanup.
- Decide whether these tests should become CI-safe. If yes, design isolated SQLite `DATA_DIR`/`DB_PATH` and cleanup before adding more coverage.
- Review Orion flows specifically for intent-engine readiness once the intent engine API shape is proposed.
