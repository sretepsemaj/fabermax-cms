# Environment Cleanup Review

## Executive Summary

The new environment setup is materially clearer than the previous state described in `hermes/audits/config_environment_report.md`. The repo now has an explicit split between:

- backend/server examples
- frontend examples
- local host development
- VPS dev / staging-like Compose deployment
- production
- secrets-only keys file

That is a real improvement in both clarity and safety.

The strongest gains are:

- local host dev is now explicitly modeled around `.env.local` plus `frontend/.env.local` and `make main` (`.env.local.example:1-30`, `frontend/.env.local.example:1-15`, `Makefile:1-4`, `scripts/dev-backend-local.sh:6-21`)
- VPS dev now has a tracked Compose workflow instead of the previously missing dev Compose file (`docker-compose.vps-dev.yml:1-50`)
- frontend/public env is now separated from backend/secrets env (`.env.keys.example:1-15`, `frontend/.env*.example`)
- the browser API lane and SSR API lane are documented much more clearly (`frontend/.env.example:15-22`, `frontend/.env.local.example:8-15`, `frontend/.env.vps-dev.example:8-15`, `frontend/.env.prod.example:8-15`)

However, the setup is not fully cleaned up yet. The main remaining risks are:

- production Compose does not currently load `.env.keys`, while local and VPS dev do (`scripts/dev-backend-local.sh:11-18`, `docker-compose.vps-dev.yml:22-24`, `docker-compose.yml:23-24,38-41`)
- backend runtime path resolution is still duplicated across multiple Python files (`backend/app/core/config.py:25`, `backend/app/db/session.py:10-20`, `backend/app/main.py:20-23`)
- Astro still carries localhost proxy fallbacks in code, which is acceptable for local dev but still means code-level defaults remain dev-biased (`frontend/astro.config.mjs:6,31-37,45-51`)
- backend CORS still falls back to localhost and allows any HTTP IP address origin by regex, which is broader than the tighter env-based setup suggests (`backend/app/main.py:38-49`)
- the future production path for Raspberry Pi behind Cloudflare is plausible, but the current `Caddyfile` is still an HTTP origin config with `auto_https off`, so the Cloudflare/origin trust model needs to be treated as deliberate, not assumed (`Caddyfile:1-35`)

Bottom line: this cleanup is a good step forward and is likely to work for local Mac dev and VPS dev with fewer surprises than before. It is safer than the previous setup, but production readiness on a Pi behind Cloudflare still needs a small final pass around secrets loading, CORS strictness, and documented HTTPS/origin expectations.

## What Improved

1. Mode separation is now explicit.
   - Previous audit finding: the repo mixed local, Compose, VPS, and production concepts without naming them cleanly (`hermes/audits/config_environment_report.md:5-20`).
   - Improvement now: dedicated tracked examples exist for local, VPS dev, and production on both backend and frontend sides (`.env.local.example`, `.env.vps-dev.example`, `.env.prod.example`, `frontend/.env.local.example`, `frontend/.env.vps-dev.example`, `frontend/.env.prod.example`).

2. Secrets are now separated from non-secret config.
   - Previous audit concern: examples and runtime contracts were blurry.
   - Improvement now: `.env.keys.example` isolates secret-only backend values and explicitly says it must never be passed to frontend services (`.env.keys.example:1-15`).

3. VPS dev Compose is now source-controlled.
   - Previous audit finding: a dev Compose workflow was referenced but missing (`hermes/audits/config_environment_report.md:16,74-76,127-146`).
   - Improvement now: `docker-compose.vps-dev.yml` exists and clearly models the VPS dev topology (`docker-compose.vps-dev.yml:1-50`).

4. Frontend API lane naming is much clearer.
   - Previous audit concern: browser, SSR, and dev-proxy lanes drifted (`hermes/audits/config_environment_report.md:78-83,216-238`).
   - Improvement now: the examples clearly distinguish:
     - `PUBLIC_API_BASE_URL` for browser `/api`
     - `API_BASE_URL` for SSR
     - `API_PROXY_TARGET` for dev proxy only
     (`frontend/.env.example:15-22`)

5. Hard-coded Astro hostnames were replaced by env-driven hosts.
   - Previous audit finding: Astro allowed hosts/domains were hard-coded (`hermes/audits/config_environment_report.md:84-89,265-269`).
   - Improvement now: `frontend/astro.config.mjs` derives `allowedHosts` from `ASTRO_ALLOWED_HOSTS` (`frontend/astro.config.mjs:6-19,27-29,41-42`).

6. Local backend startup is now codified.
   - This helps the exact workflow you described for Mac host development.
   - `make main` routes to `scripts/dev-backend-local.sh`, which requires `.env.local` and `.env.keys` before starting Uvicorn (`Makefile:1-4`, `scripts/dev-backend-local.sh:6-21`).

## Remaining Risks

1. Production Compose is not loading the secret env file.
   - `docker-compose.vps-dev.yml` loads both `.env.vps-dev` and `.env.keys` for the backend (`docker-compose.vps-dev.yml:22-24`).
   - Local backend startup also loads both `.env.local` and `.env.keys` (`scripts/dev-backend-local.sh:16-18`).
   - But `docker-compose.yml` only loads `.env.prod` and does not load `.env.keys` (`docker-compose.yml:23-27`).
   - This creates an inconsistent secrets contract across modes.

2. Backend data path ownership is still duplicated.
   - `backend/app/core/config.py` defaults `DATA_DIR` to `data` (`backend/app/core/config.py:25`).
   - `backend/app/db/session.py` derives `DATA_DIR`, creates it, then derives `DB_PATH` and `DATABASE_URL` fallback (`backend/app/db/session.py:10-20`).
   - `backend/app/main.py` separately derives `DATA_DIR` and `MEDIA_DIR` (`backend/app/main.py:20-23`).
   - The env examples now explain the intended paths better, but the runtime implementation is still split.

3. Localhost remains embedded in code defaults.
   - `frontend/astro.config.mjs` still falls back to `localhost` values if env is missing (`frontend/astro.config.mjs:6,32,36,46,50`).
   - `backend/app/main.py` still falls back to `http://localhost:3000` if `CORS_ORIGINS` is unset (`backend/app/main.py:38-41`).
   - This is fine for local Mac dev, but it means accidental missing env on VPS/prod can silently revert to local assumptions.

4. Backend CORS is still more permissive than the new mode examples suggest.
   - The explicit examples push mode-specific `CORS_ORIGINS`, which is good (`.env.local.example:13-15`, `.env.vps-dev.example:13-15`, `.env.prod.example:13-15`).
   - But runtime still allows any `http://<ip>` origin by regex (`backend/app/main.py:43-49`).
   - That is broader than a strict same-origin or exact-host contract.

5. Production reverse proxy assumptions are still under-documented.
   - `Caddyfile` listens on `:80` with `auto_https off` (`Caddyfile:1-5`).
   - This can be valid behind Cloudflare if Cloudflare is the TLS terminator and the Pi origin is intentionally HTTP-only.
   - But it is not production-safe if the origin is directly exposed or if operators assume end-to-end HTTPS without documenting it.

6. Compose still uses `depends_on` without readiness checks.
   - Both Compose files use `depends_on` only (`docker-compose.vps-dev.yml:12-14,42-43`, `docker-compose.yml:13-15,42-43`).
   - This is usually good enough for iterative dev, but not deterministic first-boot behavior.

## Local Mac Dev Review

Overall judgment: much clearer and likely to work.

What now looks correct for local Mac host development:

- backend host mode is explicit: copy `.env.local.example` to `.env.local` and `.env.keys.example` to `.env.keys` (`.env.local.example:1-30`, `.env.keys.example:1-15`)
- `make main` clearly starts the backend outside containers (`Makefile:1-4`, `scripts/dev-backend-local.sh:21`)
- frontend local mode is explicit: `frontend/.env.local.example` sets:
  - `PUBLIC_SITE_URL=http://localhost:3000`
  - `PUBLIC_API_BASE_URL=/api`
  - `API_BASE_URL=http://localhost:4000/api/`
  - `API_PROXY_TARGET=http://localhost:4000`
  (`frontend/.env.local.example:4-15`)
- Astro dev/preview proxy matches the local mode expectations and routes `/api` and `/media` to the host backend (`frontend/astro.config.mjs:27-53`)
- backend CORS example matches the frontend origin (`.env.local.example:13-15`)
- local data path is intentionally repo-local and separate from VPS/prod container paths (`.env.local.example:7-10`)

What still deserves caution:

- `scripts/dev-backend-local.sh` supports `${API_PORT:-4000}` (`scripts/dev-backend-local.sh:21`), but `API_PORT` is not documented in `.env.local.example`. That means the script implies configurability while the rest of the local frontend config assumes fixed port 4000.
- backend `main.py` still has a localhost CORS fallback and IP-origin regex, so local mode works even with incomplete env. That is convenient, but it weakens the “env files define the contract” story.

For the stated Mac workflow, this is a substantial improvement over the earlier audit.

## VPS Dev Review

Overall judgment: much clearer and likely to work for Hermes testing, with one important secrets caveat.

What now looks correct for VPS dev:

- there is a dedicated Compose file instead of implicit/stale dev references (`docker-compose.vps-dev.yml:1-50`)
- backend VPS dev env is explicit and container-correct:
  - `ENV=vps-dev`
  - `DATA_DIR=/app/data`
  - `DB_PATH=/app/data/app.db`
  - `DATABASE_URL=sqlite:////app/data/app.db`
  (`.env.vps-dev.example:5-10`)
- frontend VPS dev env is explicit and matches the intended lane split:
  - browser uses `/api`
  - SSR uses `http://backend:4000/api/`
  (`frontend/.env.vps-dev.example:8-15`)
- Compose backend loads both config and secret files in VPS dev (`docker-compose.vps-dev.yml:22-24`)
- frontend Compose does not receive `.env.keys`, which is correct (`docker-compose.vps-dev.yml:38-41`)
- Caddy routes `/api` and `/media` to backend and all other traffic to frontend, matching the desired browser same-origin flow (`Caddyfile:5-34`)

Main caveats for VPS dev:

- `CORS_ORIGINS` in `.env.vps-dev.example` is only a placeholder (`http://vps-dev-host`) and must be replaced correctly or admin/browser flows may fail (`.env.vps-dev.example:13-15`)
- `PUBLIC_SITE_URL` and `ASTRO_ALLOWED_HOSTS` in `frontend/.env.vps-dev.example` are also placeholders and must match the real VPS dev hostname (`frontend/.env.vps-dev.example:4-6`)
- there are no healthchecks, so fast first boots or restarts may race (`docker-compose.vps-dev.yml:12-14,42-43`)
- `Caddyfile` is shared between VPS dev and production and is host-agnostic. That keeps the file simple, but it also means hostname policy is handled entirely by env values and deployment shape rather than proxy config.

Compared with the previous audit, VPS dev is now much less ambiguous.

## Production/Pi Future Review

Overall judgment: directionally good, but not yet fully hardened.

What looks promising for future production on a Raspberry Pi behind Cloudflare:

- production env examples now clearly describe a production lane (`.env.prod.example:1-29`, `frontend/.env.prod.example:1-15`)
- browser API is still same-origin `/api`, which is exactly what you want behind Cloudflare (`frontend/.env.prod.example:8-10`)
- frontend SSR inside Compose still uses internal service DNS `http://backend:4000/api/`, which is correct (`frontend/.env.prod.example:11-12`, `docker-compose.yml:40-41`)
- production backend examples set `ADMIN_SESSION_COOKIE_SECURE=true` and a canonical HTTPS origin placeholder (`.env.prod.example:13-18`)

What is still risky for a Pi/Cloudflare production path:

- production Compose backend does not load `.env.keys`, unlike local and VPS dev (`docker-compose.yml:23-27` vs `docker-compose.vps-dev.yml:22-24`)
- `Caddyfile` is HTTP-only with `auto_https off` (`Caddyfile:1-5`)
- if the Pi is truly behind Cloudflare and only Cloudflare-facing HTTPS matters, that may be acceptable operationally
- if the origin can be reached directly on the network, there is no in-file protection enforcing HTTPS at the origin layer
- backend CORS runtime still has the permissive IP regex (`backend/app/main.py:43-49`), which is not ideal for a canonical production host model

For future production on Raspberry Pi behind Cloudflare, the current setup is plausible but should not be treated as fully complete until the Cloudflare/origin model and production secrets loading are explicitly finalized.

## Secrets Handling Review

Overall judgment: significantly safer than before, with one production inconsistency.

What is good:

- secret-bearing values are now separated into `.env.keys.example` (`.env.keys.example:1-15`)
- the template explicitly says the file is machine-local and must never be passed to frontend services (`.env.keys.example:1-6`)
- local backend startup enforces presence of `.env.keys` before boot (`scripts/dev-backend-local.sh:11-18`)
- VPS dev backend Compose loads `.env.keys` while frontend does not (`docker-compose.vps-dev.yml:22-24,38-41`)
- frontend example files contain no backend secret placeholders, which is the right boundary (`frontend/.env.example:1-23`, `frontend/.env.local.example:1-15`, `frontend/.env.vps-dev.example:1-15`, `frontend/.env.prod.example:1-15`)

Remaining issue:

- production Compose currently breaks the otherwise consistent rule by not loading `.env.keys` (`docker-compose.yml:23-27`)

That mismatch matters because it creates a hidden difference between “dev/staging-like” and “production” backend boot behavior.

Real ignored env files mentioned by name only:

- `.env.local`
- `.env.vps-dev`
- `.env.prod`
- `.env.keys`
- `frontend/.env.local`
- `frontend/.env.vps-dev`
- `frontend/.env.prod`

## Frontend/Backend Boundary Review

Overall judgment: much improved.

What is now clearly right:

- frontend examples only contain public/site/API-routing values, not backend secrets (`frontend/.env*.example`)
- browser API lane is consistently `/api` across all frontend examples (`frontend/.env.example:15-16`, `frontend/.env.local.example:8-9`, `frontend/.env.vps-dev.example:8-9`, `frontend/.env.prod.example:8-9`)
- Compose SSR lane is consistently `http://backend:4000/api/` for VPS dev and production (`frontend/.env.vps-dev.example:11-12`, `frontend/.env.prod.example:11-12`, `docker-compose.vps-dev.yml:40-41`, `docker-compose.yml:40-41`)
- local host SSR lane uses `http://localhost:4000/api/`, which matches the stated Mac workflow (`frontend/.env.local.example:11-12`)

What is still imperfect:

- `frontend/astro.config.mjs` still has code-level localhost fallback for dev proxying even when `API_PROXY_TARGET` is blank (`frontend/astro.config.mjs:31-37,45-51`)
- the root/frontend boundary is now cleaner in examples, but runtime path/data ownership in backend Python is still split across files (`backend/app/core/config.py:25`, `backend/app/db/session.py:10-20`, `backend/app/main.py:20-23`)

This is a strong improvement relative to the earlier overlap flagged in `hermes/audits/config_environment_report.md:97-104,190-214`.

## Docker Compose Review

Overall judgment: Compose setup is clearer and validated syntactically, but still has a few operational gaps.

Verification performed:

- `docker compose -f docker-compose.vps-dev.yml config --quiet` -> success
- `docker compose -f docker-compose.yml config --quiet` -> success

What looks good:

- both Compose files are syntactically valid
- both use the same network topology: Caddy -> frontend/backend (`docker-compose.vps-dev.yml:1-50`, `docker-compose.yml:1-49`)
- both mount backend runtime data at `/app/data` using named volumes (`docker-compose.vps-dev.yml:27-30,47-50`, `docker-compose.yml:27-29,47-49`)
- both inject `API_BASE_URL=http://backend:4000/api/` into the frontend container (`docker-compose.vps-dev.yml:40-41`, `docker-compose.yml:40-41`)
- VPS dev Compose now explicitly includes backend secrets via `.env.keys` (`docker-compose.vps-dev.yml:22-24`)

Remaining Compose issues:

- production Compose lacks `.env.keys` for backend secrets (`docker-compose.yml:23-27`)
- `depends_on` does not guarantee readiness (`docker-compose.vps-dev.yml:12-14,42-43`, `docker-compose.yml:13-15,42-43`)
- `Caddyfile` is reused as-is for both VPS dev and production, which is simple but leaves origin/TLS semantics implicit (`Caddyfile:1-35`)

## Test Workflow Impact

The new env cleanup should help backend testing, but the test workflow concerns in `hermes/audits/test_report.md` are not solved yet.

What improved for tests:

- local backend startup now has a defined env contract, which is better than the ad hoc prior state (`scripts/dev-backend-local.sh:6-21`)
- local data path is explicitly repo-local (`.env.local.example:7-10`)
- VPS dev has a named Compose environment that better matches a staging-like backend runtime (`docker-compose.vps-dev.yml:1-50`)

What remains risky based on the prior test audit:

- tests still default to `http://localhost:4000` and assume a running backend (`hermes/audits/test_report.md:20-27,127-136`)
- the tests are stateful and mutate durable data (`hermes/audits/test_report.md:21-26,131-145`)
- VPS dev uses a named persistent backend volume, so running destructive smoke flows there can still pollute Hermes test data (`docker-compose.vps-dev.yml:28-30,47-50`; compare `hermes/audits/test_report.md:170-173`)

So the env cleanup improves setup clarity, but it does not yet make the backend smoke tests safe or reproducible by itself.

## Recommended Next 5 Changes

1. File path: `docker-compose.yml`
   - Current issue: production backend loads `.env.prod` but not `.env.keys`, while local and VPS dev both load their secret file.
   - Why it matters: production will have a different secret-loading contract than the other modes, which is easy to miss and can break admin auth or Orion behavior at deploy time.
   - Suggested improvement: make production backend secret loading explicit and consistent with the pattern already used by local and VPS dev.
   - Risk level: high

2. File path: `backend/app/main.py`
   - Current issue: CORS still falls back to `http://localhost:3000` and allows any HTTP IP address origin by regex.
   - Why it matters: the new env examples suggest mode-specific exact origins, but runtime is still more permissive than that documented contract.
   - Suggested improvement: tighten the fallback behavior so production/VPS modes rely on explicit `CORS_ORIGINS`, and document whether the IP regex is truly required for local-only workflows.
   - Risk level: medium

3. File path: `backend/app/core/config.py`, `backend/app/db/session.py`, `backend/app/main.py`
   - Current issue: `DATA_DIR`, `DB_PATH`, and related media/database path resolution are still duplicated.
   - Why it matters: the new examples clarified the intended env values, but the runtime implementation can still drift between local and container modes.
   - Suggested improvement: centralize backend path resolution so all runtime code derives data/media/database paths from one shared config source.
   - Risk level: medium

4. File path: `scripts/dev-backend-local.sh` and `.env.local.example`
   - Current issue: the script supports `API_PORT`, but the local env example does not document it, while the frontend local example assumes backend port 4000.
   - Why it matters: this creates a small but real local-dev drift where backend port can change without the frontend contract changing with it.
   - Suggested improvement: either document `API_PORT` explicitly in the local backend example or intentionally standardize local backend on port 4000 and remove the implicit override path.
   - Risk level: low

5. File path: `Caddyfile` and `frontend/.env.prod.example`
   - Current issue: future Pi production behind Cloudflare depends on an implicit HTTP-origin model because `Caddyfile` is `:80` with `auto_https off`.
   - Why it matters: this may be fine operationally, but only if the deployment intentionally relies on Cloudflare for browser HTTPS and keeps origin exposure controlled.
   - Suggested improvement: document the intended Cloudflare/origin trust model clearly, including whether direct origin access is allowed, whether Cloudflare terminates TLS, and whether the origin should ever serve HTTPS itself.
   - Risk level: medium

## Do Not Change Yet

- Do not collapse `PUBLIC_API_BASE_URL`, `API_BASE_URL`, and `API_PROXY_TARGET` into one variable. The current lane separation is one of the best improvements in this cleanup.
- Do not move frontend secrets into frontend env files. The current boundary is correct: frontend should not receive backend secrets.
- Do not switch production away from SQLite solely as part of this environment cleanup. The current main issue is contract consistency, not database engine choice.
- Do not add more hard-coded hostnames into code. The env-driven `ASTRO_ALLOWED_HOSTS` direction is better than the previous hard-coded host list.
- Do not treat the new VPS dev Compose workflow as a safe automated test harness yet. The test audit still shows destructive/stateful behavior.

## Final Verdict

Yes: the new environment setup is clearer, safer, and more likely to work than the previous configuration.

Per target environment:

1. Mac local host development
   - Verdict: good
   - Reason: the workflow is now explicit, host-native, and aligned with your intended `make main` + `npm run dev` flow.

2. VPS dev / Hermes testing
   - Verdict: good with caution
   - Reason: the new tracked `docker-compose.vps-dev.yml` is a major improvement and should work, but Hermes/testing use still needs care because tests remain stateful and the stack has no readiness checks.

3. Future production on Raspberry Pi behind Cloudflare
   - Verdict: promising but not fully hardened
   - Reason: the env examples and SSR/browser API split are right, but production secrets loading and the Cloudflare/origin HTTPS story still need one more explicit pass.

Overall: this cleanup meaningfully resolves the biggest clarity problems from `hermes/audits/config_environment_report.md`, especially around mode naming, frontend/backend boundary, and the missing VPS dev workflow. It is a successful cleanup pass, but not the final production-hardening pass.