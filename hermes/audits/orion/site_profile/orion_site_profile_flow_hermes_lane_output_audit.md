# Orion Site Profile Flow Hermes-Lane Output Audit

## Environment
- Repo: `/home/aaron/workspace/repos/joycerobins`
- Branch: `feature/orion-site-profile-audit-fix`
- Environment started with: `make hermes-human-test`
- Public base used for the run: `http://localhost:4080`
- Explicit credentials used for the rerun:
  - `ADMIN_USERNAME=admin`
  - `ADMIN_PASSWORD=[REDACTED]`

## Why This Rerun Was Needed
The prior Hermes-lane failure was real, but it turned out not to be an Orion flow bug.

The actual problem was stale backend data in the Hermes Docker volume:
- old persistent volume: `joycerobins_hermes_backend_data`
- previous failure: `sqlite3.OperationalError: no such column: site_profiles.media_vocabulary_json`

To clear that state, the Hermes stack was fully stopped, the backend data volume was removed, and Hermes was started again from a clean volume so a fresh DB could be created.

## Reset Performed Before This Run
1. Stopped Hermes containers
2. Removed the persisted backend Docker volume:
   - `joycerobins_hermes_backend_data`
3. Restarted Hermes with:
   - `ADMIN_USERNAME=admin ADMIN_PASSWORD=[REDACTED] make hermes-human-test`
4. Verified:
   - `http://localhost:4080` -> `200`
   - `http://localhost:4080/admin` -> `200`

Important note:
- The Hermes human-test lane is not using a repo-local `backend/data/test` folder.
- It uses the Docker volume declared in `docker-compose.hermes.yml`:
  - `hermes_backend_data:/app/data`

So deleting the volume, not a repo folder, was the effective stale-DB reset.

## Command Run
From `/home/aaron/workspace/repos/joycerobins/backend`:

```bash
BASE=http://localhost:4080 ADMIN_USERNAME=admin ADMIN_PASSWORD=[REDACTED] PYTHONPATH=backend python3 -m tests.api.orion.site_profile.orion_site_profile_flow
```

I captured the full output to a local temp file during the run so the audit could be based on the complete transcript rather than truncated terminal output.

## Final Result
The flow completed successfully.

Exit status:
- `EXIT_CODE=0`

Final script output ended with:

```text
--- ORION SITE PROFILE APPLY PASSED ---
--- ORION SITE PROFILE CONTRACT FLOW PASSED ---
```

## Step-by-Step Outcome
All four stages passed in the Hermes lane after the clean DB reset:

1. `00_get_context`
   - passed
2. `01_post_decide`
   - passed
3. `02_post_post_proposal`
   - passed
4. `03_post_apply`
   - passed

## What The Output Proved
The run now demonstrates the full staged Site Profile contract working end-to-end in Hermes.

Specifically, the output showed:

### 1. Context contract is working
The run printed:
- `AGENT CHECK: orion site profile context uses ok/data/meta/error`
- `AGENT CHECK: orion site profile context exposes staged summary and proposal shapes`

Meaning:
- `GET /api/orion/v1/site-profile/context` returned the expected envelope
- the staged summary/proposal contract is exposed correctly to the client/test harness

### 2. Decide contract is working
The run printed:
- `AGENT CHECK: decide response shape is stable for a site_type content turn`
- `AGENT CHECK: decide can classify a card question turn`
- `AGENT CHECK: decide response shape is stable for a save-like turn`

Meaning:
- `POST /api/orion/v1/site-profile/decide` handled three turn types successfully:
  - content/update-like input
  - card question input
  - save-like input
- the returned decision shape was stable across those cases

### 3. Post-proposal contract is working
The run printed:
- `AGENT CHECK: post-proposal returns summary and proposal shapes`
- `AGENT CHECK: no site profile persistence occurs before apply`
- `AGENT CHECK: wrote Orion site profile state to /home/aaron/workspace/repos/joycerobins/backend/tests/api/orion/site_profile/.orion_site_profile_state.json`

Meaning:
- `POST /api/orion/v1/site-profile/post-proposal` successfully generated staged draft/proposal data
- the script successfully verified the key staged-flow rule:
  - no backend persistence before final apply
- the flow state file for the final apply step was written successfully

### 4. Apply contract is working
The run printed:
- `AGENT CHECK: apply persists the final site profile proposal`
- `AGENT CHECK: admin and public site profile reflect the applied proposal`

Meaning:
- `POST /api/orion/v1/site-profile/apply` persisted the final proposal successfully
- both admin and public read paths reflected the applied profile

### 5. The test cleaned up after itself
The output includes:
- `--- ORION RESTORE ORIGINAL SITE PROFILE AFTER APPLY TEST ---`

And the restore call succeeded.

Meaning:
- the test did not leave the Hermes site profile permanently mutated after validation
- it restored the original site profile at the end of the apply test

## Concrete Output Details
The successful output was not just a shallow “200 everywhere” run. It contained meaningful staged results.

### Site Type proposal result
The site-type stage resolved to a concrete profile direction for the test message:
- inferred `site_type`: `services site`
- inferred `business_type`: `electrician`
- inferred audience: `potential customers`
- proposal `profile_key`: `electrician_services_site`

This is a good sign that the staged collector is producing domain-specific proposal data, not just placeholder structure.

### Starter Pages proposal result
The starter-pages stage produced a concrete default page set:
- `Home` -> `home`
- `About` -> `content`
- `Services` -> `content`
- `Projects` -> `content`
- `Contact` -> `contact`

Enabled templates included:
- `home`
- `content`
- `images`
- `contact`

This matches the intended staged contract well:
- human-facing page titles
- valid template keys
- a coherent starter structure for the inferred business/site type

### Media proposal result
The media stage produced concrete media vocabulary:
- roles:
  - `hero_image`
  - `profile_image`
  - `service_image`
  - `project_image`
- collections:
  - `projects`
  - `services`

This is exactly the kind of output the staged Site Profile flow is supposed to generate before final apply.

## Backend Evidence From The Clean Run
Backend logs during the successful run showed the expected endpoints all returning `200 OK`, including:
- `POST /api/admin/v1/auth/login`
- `GET /api/orion/v1/site-profile/context`
- `POST /api/orion/v1/site-profile/decide`
- `GET /api/admin/v1/site-profile`
- `POST /api/orion/v1/site-profile/post-proposal`
- `POST /api/orion/v1/site-profile/apply`
- `GET /api/public/v1/site-profile`
- `POST /api/admin/v1/site-profile` (restore)

This matters because the earlier failing run died on `GET /api/admin/v1/site-profile`. After the stale-volume reset, that same route worked normally, which confirms the previous failure was environmental/schema-related rather than a stable code-path failure in the flow itself.

## Interpretation
Current practical conclusion:
- the Orion `site_profile` contract flow does work in the Hermes human-test lane
- the previous failure was caused by stale persisted Hermes backend data, not by the staged Orion flow itself
- with a fresh backend volume, the full staged path validated successfully:
  - context
  - decide
  - post-proposal
  - apply
  - admin/public readback
  - cleanup restore

## What This Means For Trust In The Flow
This run is strong evidence that the current `site_profile` staged contract is functioning as intended in Hermes when the runtime is clean.

What this run specifically validates:
- card-oriented staged context is reachable from Hermes
- decision routing is stable for basic update/question/save turns
- proposals can be built card-by-card without persisting early
- final apply persists successfully
- admin and public site-profile reads align after apply
- the test harness can restore state after validation

## Remaining Operational Caveat
The major remaining caveat is operational, not functional:
- Hermes human-test uses a persistent Docker volume for backend data
- when the schema changes, that volume can become stale and produce misleading failures

So for future Hermes-lane validation of schema-sensitive work, the team should remember:
- if a route suddenly fails with missing-column errors, suspect stale Docker volume state first
- resetting `joycerobins_hermes_backend_data` may be required before concluding the feature is broken

## Bottom Line
Updated verdict after the clean-volume rerun:
- Yes, `backend/tests/api/orion/site_profile/orion_site_profile_flow.py` now works in the Hermes human-test environment.
- The full flow passed end-to-end.
- The previous Hermes failure was caused by stale persisted backend DB state.
- The current successful output is a valid end-to-end confirmation of the staged Orion `site_profile` contract in Hermes.
