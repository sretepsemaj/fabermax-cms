# Orion Site Profile Flow Hermes-Lane Output Audit

## Environment
- Repo: `/home/aaron/workspace/repos/joycerobins`
- Branch: `feature/orion-site-profile-audit-fix`
- Environment started with: `make hermes-human-test`
- Public base used for the flow run: `http://localhost:4080`
- Explicit test credentials used for this rerun:
  - `ADMIN_USERNAME=admin`
  - `ADMIN_PASSWORD=[REDACTED]`

## Command Run
From `/home/aaron/workspace/repos/joycerobins/backend`:

```bash
BASE=http://localhost:4080 ADMIN_USERNAME=admin ADMIN_PASSWORD=[REDACTED] PYTHONPATH=backend python3 -m tests.api.orion.site_profile.orion_site_profile_flow
```

## Result
The flow works further than the first attempt, but it still does not complete successfully in the Hermes human-test lane.

Status:
- Step 1 (`00_get_context`): passed
- Step 2 (`01_post_decide`): passed
- Step 3 (`02_post_post_proposal`): failed before proposal assertions completed
- Step 4 (`03_post_apply`): never reached

So the provided credentials fixed the login problem, but exposed a deeper backend/runtime problem.

## What Changed From The First Attempt
First attempt outcome:
- immediate `401 ADMIN_AUTH_UNAUTHORIZED` on admin login

Second attempt outcome with correct credentials:
- admin login succeeds
- Orion `GET /context` succeeds
- Orion `POST /decide` succeeds
- flow then fails on a backend `500 Internal Server Error`

That means the original auth failure was real, but not the root reason this flow is currently unusable in Hermes.

## Observed Successful Portions
The following endpoints successfully responded in the Hermes lane during this rerun:

1. `POST /api/admin/v1/auth/login`
2. `GET /api/orion/v1/site-profile/context`
3. `POST /api/orion/v1/site-profile/decide`

This is meaningful because it shows:
- the Orion `site_profile` context contract is reachable through Hermes/Caddy
- the decide endpoint is functioning at least for the tested turns
- the Hermes lane can execute the early staged-collection contract when authenticated correctly

## Exact Failure Point
The failing request was:
- `GET /api/admin/v1/site-profile`

The flow fails inside:
- `backend/tests/api/orion/site_profile/02_post_post_proposal.py:67`
- specifically at:
  - `original_profile = get_admin_site_profile(session)`

That helper calls:
- `GET {BASE}/api/admin/v1/site-profile`

The server returned:
- `500 Internal Server Error`

The test traceback ended with:

```text
AssertionError: 500 -> Internal Server Error
```

## Backend Log Evidence
Backend container logs show the real cause is a database/schema mismatch:

```text
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such column: site_profiles.media_vocabulary_json
```

The failing SQL was selecting fields from `site_profiles`, including:
- `site_profiles.media_vocabulary_json`
- `site_profiles.localization_json`
- `site_profiles.enabled_templates_json`
- `site_profiles.default_pages_json`
- `site_profiles.template_defaults_json`
- `site_profiles.setup_questions_json`
- `site_profiles.metadata_json`

The important part is this:
- the running Hermes database does not have at least `site_profiles.media_vocabulary_json`
- the backend code expects that column to exist
- therefore any route that reads the admin site profile row can 500 immediately

## Interpretation
This is not primarily an Orion endpoint bug.

It is a runtime environment/data-schema problem in the Hermes human-test lane.

More specifically:
- Orion staged endpoints are partly working
- the test flow’s pre/post persistence check depends on the admin site-profile API
- that admin site-profile API currently crashes because the running DB schema is behind the model code

So the current Hermes lane is not yet trustworthy for validating the full Orion `site_profile` flow end-to-end.

## Why The Flow Stops In Step 3
`02_post_post_proposal.py` does an important safety check before exercising the proposal path deeply:
- fetch current saved admin site profile
- later confirm post-proposal did not persist anything before apply

That is the right test behavior.

But because `GET /api/admin/v1/site-profile` crashes, the test never gets to finish its post-proposal assertions.

So at the moment, we cannot honestly claim the Hermes lane validates:
- no persistence before apply
- final proposal integrity across all cards
- final apply behavior

## What This Means About Current Hermes Readiness
Current practical status of the Hermes lane for this flow:

- Auth path: working with the correct credentials
- Orion context path: working
- Orion decide path: working for tested messages
- Admin site-profile persistence read path: broken in current runtime
- End-to-end staged flow validation: blocked

## Most Likely Root Cause
Most likely cause:
- Hermes human-test DB was created or preserved before the latest `site_profiles` schema changes
- the containerized backend code now expects newer columns than the current SQLite database contains

This looks like one of these situations:
1. migrations for the Hermes lane were not applied
2. the Hermes lane uses a persisted DB volume/file with an older schema
3. startup does not rebuild/reset this DB when schema changes

## Recommendation
Before using Hermes as the validation lane for Orion `site_profile`, fix the DB/schema alignment first.

Smallest likely next step:
1. inspect how the Hermes human-test backend initializes its DB
2. verify whether migrations are supposed to run automatically
3. either:
   - run the missing migration(s), or
   - reset/recreate the Hermes test DB so the current schema is used
4. rerun:
   - `backend/tests/api/orion/site_profile/orion_site_profile_flow.py`

## Bottom Line
Updated verdict:
- The script now authenticates and partially works in Hermes with the correct credentials.
- It still does not complete successfully.
- The current blocking issue is a backend DB/schema mismatch, not login and not yet a demonstrated Orion contract failure.

## Files Directly Involved
- `backend/tests/api/orion/site_profile/orion_site_profile_flow.py`
- `backend/tests/api/orion/site_profile/02_post_post_proposal.py`
- `backend/tests/api/_helpers.py`
- `backend/app/api/endpoints/admin/site_profile.py`
- `backend/app/services/site_profile/queries.py`
- `backend/app/services/site_profile/commands.py`

## Final Assessment
If the question is "does the Orion site-profile flow work in the Hermes human-test environment now?"

Answer:
- Not fully.
- It gets through login and the early Orion steps now.
- It is currently blocked by a Hermes backend schema/runtime issue when reading the saved admin site profile.
