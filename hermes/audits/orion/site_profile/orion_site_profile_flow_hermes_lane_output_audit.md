# Orion Site Profile Flow Audit (Hermes Human-Test Lane)

## What I ran

From:
- `/home/aaron/workspace/repos/joycerobins/backend`

Against the running Hermes human-test environment at:
- `http://localhost:4080`

Command:

```bash
BASE=http://localhost:4080 PYTHONPATH=backend python3 -m tests.api.orion.site_profile.orion_site_profile_flow
```

## Environment status before running

Verified healthy enough to attempt the flow:
- `make hermes-human-test` environment was up
- `docker compose -f docker-compose.hermes.yml ps` showed:
  - `joycerobins-hermes-backend` up
  - `joycerobins-hermes-frontend` up
  - `joycerobins-hermes-caddy` up
- `http://localhost:4080` returned `200`
- `http://localhost:4080/admin` returned `200`

So this was not a “site is down” failure.

## Actual result

The flow did not get past step 1.

It failed immediately during admin login in:
- `backend/tests/api/orion/site_profile/00_get_context.py`

Observed output:

```text
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/home/aaron/workspace/repos/joycerobins/backend/tests/api/orion/site_profile/orion_site_profile_flow.py", line 36, in <module>
    main()
  File "/home/aaron/workspace/repos/joycerobins/backend/tests/api/orion/site_profile/orion_site_profile_flow.py", line 30, in main
    run_step(step)
  File "/home/aaron/workspace/repos/joycerobins/backend/tests/api/orion/site_profile/orion_site_profile_flow.py", line 23, in run_step
    module.main()
  File "/home/aaron/workspace/repos/joycerobins/backend/tests/api/orion/site_profile/00_get_context.py", line 25, in main
    session = login_admin(base=BASE, timeout=TIMEOUT)
  File "/home/aaron/workspace/repos/joycerobins/backend/tests/api/_helpers.py", line 48, in login_admin
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"
AssertionError: Login failed: 401 -> {"ok":false,"data":null,"meta":{"resource":"admin.auth","action":"login","count":null},"error":{"code":"ADMIN_AUTH_UNAUTHORIZED","message":"Unauthorized"}}

--- ORION SITE PROFILE FLOW 1/4: 00_get_context ---

--- ADMIN LOGIN ---
{
  "data": null,
  "error": {
    "code": "ADMIN_AUTH_UNAUTHORIZED",
    "message": "Unauthorized"
  },
  "meta": {
    "action": "login",
    "count": null,
    "resource": "admin.auth"
  },
  "ok": false
}
```

## What this means

Short version:
- The script does not currently work in the Hermes human-test lane as run.
- It is not failing on Orion `site_profile` contract assertions yet.
- It is failing before any Orion endpoint call because admin login fails.

So the current result is:
- not a `site_profile` flow failure
- not a backend route failure
- not a proposal/apply failure
- a test-lane credential mismatch

## Likely cause

The most likely cause is that the Hermes human-test environment is using an admin password that does not match the test script defaults.

Relevant facts:
- `backend/tests/api/_helpers.py` defaults to:
  - `ADMIN_USERNAME=admin`
  - `ADMIN_PASSWORD=test-password`
- `scripts/dev-hermes-human-test.sh` can load env values from:
  - `.env.vps-dev`
  - `.env.keys`
- `docker-compose.hermes.yml` also honors env-provided admin credentials
- `backend/app/utils/scripts/create_admin_user.py` updates the existing admin user to the configured env password on startup

That means this Hermes lane is probably valid, but the flow script is assuming the wrong login password for this lane.

## Important interpretation

This run does not tell us whether:
- `GET /api/orion/v1/site-profile/context` works correctly
- `POST /api/orion/v1/site-profile/decide` works correctly
- `POST /api/orion/v1/site-profile/post-proposal` works correctly
- `POST /api/orion/v1/site-profile/apply` works correctly

It only proves that, in the current Hermes human-test environment, the flow cannot authenticate with its default credentials.

## Audit of the output quality

The output is actually useful and fairly clean.

Good:
1. Failure happens early and loudly.
2. The failing step is obvious: `00_get_context`.
3. The failure point is obvious: `login_admin(...)`.
4. The backend returned the expected API envelope shape even on error:
   - `ok/data/meta/error`
5. The error is specific:
   - `ADMIN_AUTH_UNAUTHORIZED`

Weakness:
1. The flow is too brittle for the Hermes lane because it assumes default credentials instead of clearly documenting or printing which env credential source it expects.
2. The output does not distinguish:
   - “backend unavailable”
   - “wrong base URL”
   - “wrong credentials”
   except by traceback reading.
3. The flow does not print the effective `BASE` and `ADMIN_USERNAME` before login, which would make diagnosis faster.

## Conclusion

Will `backend/tests/api/orion/site_profile/orion_site_profile_flow.py` work in the Hermes human-test lane right now?

Answer:
- No, not as currently run.
- It fails immediately on admin authentication.

My opinion of the output:
- The output is clear enough to diagnose the problem quickly.
- The current blocker is environmental/auth-related, not a direct Orion `site_profile` contract failure.
- I would not treat this as evidence against the `site_profile` flow itself.
- I would treat it as evidence that the Hermes lane and the Orion contract script are not yet aligned on admin credentials.

## Smallest fix paths

### Best immediate fix
Run the flow with the same admin password that the Hermes human-test environment was started with.

That means exporting the correct `ADMIN_PASSWORD` before running the script.

### Better long-term fix
Make the Hermes human-test lane and backend Orion flow scripts use one explicit shared test credential contract.

Small improvements worth doing:
1. Print the effective `BASE` and `ADMIN_USERNAME` at flow start.
2. Document Hermes-lane credential expectations in the Orion test folder README.
3. Optionally add a Hermes-specific wrapper command for Orion contract flows, so they do not silently assume `test-password`.

## Bottom line

Current verdict:
- Hermes human-test environment: up
- Orion site_profile flow script: not currently runnable there with default test credentials
- Failure class: auth mismatch before Orion flow execution
