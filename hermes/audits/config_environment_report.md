# Config Environment Audit

## Executive Summary

This repo currently mixes four different runtime ideas without naming them cleanly: local host development, Docker Compose development, VPS development, and production. The biggest drift is that frontend dev proxying, Astro SSR runtime API access, browser API access, backend CORS, and backend data-path defaults are each configured by different variables or hard-coded fallbacks.

The project should use one explicit contract per mode:

- local host dev: frontend on the host talks to backend on the host
- Docker Compose dev: browser stays same-origin through the frontend/proxy, while Astro SSR talks to the backend service over the Compose network
- VPS dev: same topology as production, but with dev hostnames and dev data
- production: same topology as VPS dev, but with canonical public hostname and production secrets/data

Right now, those mode boundaries drift because:

- `docker-compose.dev.yml` is referenced in comments and ignored in `.gitignore`, but is not present in the repo (`backend/app/main.py:1`, `backend/app/Dockerfile:1-2`, `.gitignore:52-53`)
- frontend dev proxy fallback uses `http://localhost:4000`, while Compose SSR uses `http://backend:4000/api/` (`frontend/astro.config.mjs:28-49`, `docker-compose.yml:41`, `frontend/src/lib/api.ts:20-34`)
- backend CORS falls back to only `http://localhost:3000`, even though other files assume custom LAN/VPS hosts (`backend/app/main.py:40-48`, `frontend/astro.config.mjs:14-17,27,40`)
- backend data paths are defined in multiple places with slightly different defaults (`backend/app/core/config.py:25`, `backend/app/db/session.py:10-20`, `backend/app/main.py:22-25`)
- root and frontend env examples overlap in purpose, especially around `PUBLIC_SITE_URL` and `PUBLIC_API_BASE_URL` (`.env.example:3-11`, `frontend/.env.example:1-14`)

Ignored env files detected by name only:

- `.env.prod`
- `frontend/.env.prod`

## Current Modes

### 1. Local host dev

Inferred shape:

- backend runs directly on host port 4000
- frontend runs directly on host port 3000
- Astro dev server proxies `/api` and `/media` to `process.env.API_PROXY_TARGET || http://localhost:4000` (`frontend/astro.config.mjs:28-49`)
- backend CORS fallback allows `http://localhost:3000` if `CORS_ORIGINS` is unset (`backend/app/main.py:40-48`)

This mode is partly implemented, but only for plain localhost. It does not cleanly cover custom local hostnames without extra manual edits.

### 2. Docker Compose dev

Inferred intended shape:

- frontend and backend run in containers
- Astro SSR should call backend over container DNS using `http://backend:4000/api/` (`docker-compose.yml:41`, `frontend/.env.example:12-14`, `frontend/src/lib/api.ts:20-29`)
- browser should stay same-origin and use `/api` (`frontend/.env.example:8-10`, `frontend/src/lib/api.ts:32-34`)
- optional reverse proxy would route `/api` and `/media` to backend and everything else to frontend, similar to `Caddyfile:5-34`

But there is no checked-in `docker-compose.dev.yml`, even though comments suggest that file is the dev entrypoint (`backend/app/main.py:1`, `backend/app/Dockerfile:1-2`). So Compose dev is conceptually present but operationally under-defined in version control.

### 3. VPS dev

Inferred intended shape:

- likely same service topology as production
- likely public HTTP through Caddy
- likely non-production hostname(s)

This mode is not explicitly modeled in the scoped files. Instead, some hostnames are hard-coded into Astro security config (`frontend/astro.config.mjs:14-17,27,40`), while CORS is environment-driven (`backend/app/main.py:40-48`) and Caddy is hostname-agnostic because it listens on `:80` (`Caddyfile:5`). The result is a mode that probably works only after manual env and hostname adjustment.

### 4. Production

Implemented shape:

- Caddy listens on port 80 and reverse proxies `/api/*` and `/media/*` to backend and everything else to frontend (`Caddyfile:5-34`)
- backend runs in Compose with `DATA_DIR=/app/data` and a named volume mounted at `/app/data` (`docker-compose.yml:25-31,47-48`)
- frontend runs in Compose and receives runtime `API_BASE_URL=http://backend:4000/api/` for SSR (`docker-compose.yml:38-45`)
- frontend env example says browser API should stay same-origin via `/api` and SSR should use backend service DNS (`frontend/.env.example:8-14`)

Production has the clearest topology, but the examples and code still carry dev-only assumptions that blur the contract.

## Main Confusions

1. `docker-compose.dev.yml` is missing but referenced.
   - Evidence: comments in `backend/app/main.py:1` and `backend/app/Dockerfile:1-2`; ignored in `.gitignore:52-53`; file not present in repo.
   - Impact: there is no source-controlled definition of Compose development, so dev instructions and real behavior can drift.

2. Two different frontend API-routing systems exist.
   - Astro dev/preview proxy uses `API_PROXY_TARGET || http://localhost:4000` (`frontend/astro.config.mjs:28-49`).
   - SSR runtime API client prefers `API_BASE_URL`, but falls back to `API_PROXY_TARGET` in SSR (`frontend/src/lib/api.ts:20-29`).
   - Browser runtime uses `PUBLIC_API_BASE_URL`, defaulting to `/api` (`frontend/src/lib/api.ts:32-34`).
   - Impact: local dev, Compose dev, and production each depend on different variables and fallbacks.

3. CORS and host allowlists are managed in different places with different assumptions.
   - backend CORS is env-driven with localhost fallback (`backend/app/main.py:40-48`)
   - Astro allowed domains are hard-coded (`frontend/astro.config.mjs:12-18`)
   - Vite dev/preview allowed hosts are hard-coded (`frontend/astro.config.mjs:25-27,39-41`)
   - Caddy accepts any host on `:80` (`Caddyfile:5`)
   - Impact: adding a new LAN hostname or VPS hostname can require edits in multiple unrelated places.

4. `DATA_DIR` / `DB_PATH` / `DATABASE_URL` ownership is unclear.
   - `backend/app/core/config.py:25` defaults `DATA_DIR` to the relative string `data`
   - `backend/app/db/session.py:10-20` resolves `DATA_DIR` from env or `PROJECT_ROOT/data`, then resolves `DB_PATH`, then falls back to SQLite from `DB_PATH`
   - `backend/app/main.py:22-25` separately computes `DATA_DIR` and `MEDIA_DIR`
   - Impact: data storage rules are duplicated instead of centralized.

5. Root env example and frontend env example overlap.
   - root `.env.example` contains `PUBLIC_SITE_URL` and `PUBLIC_API_BASE_URL` (`.env.example:5-6`)
   - frontend `.env.example` also contains `PUBLIC_SITE_URL`, `PUBLIC_API_BASE_URL`, and `API_BASE_URL` (`frontend/.env.example:6-14`)
   - Impact: it is unclear which file owns frontend public env, and which file should be copied for which mode.

6. Root `.env.example` includes keys not evidenced in the scoped runtime code.
   - Examples: `ADMIN_TOKEN`, `PUBLIC_ENV`, `API_PORT`, `LOG_LEVEL` (`.env.example:1-11`)
   - Impact: examples look broader than the current runtime contract, which makes env setup less trustworthy.

## Local Host Dev Recommendation

Recommended contract:

- backend runs on host at `http://localhost:4000`
- frontend runs on host at `http://localhost:3000`
- browser requests should use same-origin `/api`
- Astro dev server proxies `/api` and `/media` to `http://localhost:4000`
- backend `CORS_ORIGINS` should include only the local frontend origin(s) used for host dev
- backend data should live in a clearly local-only path, separate from Compose/VPS data

Recommended variable behavior for this mode:

- frontend public API: `PUBLIC_API_BASE_URL=/api`
- frontend SSR API: do not require `API_BASE_URL` for pure host dev if Astro dev proxy already handles browser traffic and server-side fetches consistently; otherwise set `API_BASE_URL=http://localhost:4000/api/`
- Astro dev proxy target: `API_PROXY_TARGET=http://localhost:4000`
- backend `CORS_ORIGINS=http://localhost:3000`
- backend local data path: either explicit `DATA_DIR=backend/data` for local-only use, or a documented local dev data directory outside production/VPS paths

Important rule: local host dev should be the only mode allowed to depend on `localhost` defaults.

## Docker Compose Dev Recommendation

Recommended contract:

- use a checked-in `docker-compose.dev.yml`
- frontend/browser should still use same-origin `/api`
- Astro SSR inside the frontend container should call `http://backend:4000/api/`
- if a proxy container is used in dev, route browser traffic through it; if not, document direct frontend port access clearly
- backend data should use a dev-only named volume or dev-only bind mount, not production data

Recommended variable behavior for this mode:

- `PUBLIC_API_BASE_URL=/api`
- `API_BASE_URL=http://backend:4000/api/`
- no `localhost` inside container runtime config
- `CORS_ORIGINS` should match the actual browser origin used in Compose dev, not generic localhost unless that is truly the browser entrypoint
- `DATA_DIR=/app/data`
- `DATABASE_URL` optional for SQLite if it intentionally falls back to `/app/data/app.db`; otherwise define it explicitly for clarity

Important rule: in Compose dev, `backend` service DNS should be the only SSR target. `localhost` should never mean “the backend container.”

## VPS Dev Recommendation

Recommended contract:

- topology should match production as closely as possible: reverse proxy in front, frontend SSR service behind it, backend service behind it
- use a dedicated dev/staging hostname
- use separate VPS dev data volume/database from production
- keep browser API same-origin through the proxy
- keep frontend SSR API internal to the server/container network

Recommended variable behavior for this mode:

- `PUBLIC_SITE_URL` = VPS dev public origin
- `PUBLIC_API_BASE_URL=/api`
- `API_BASE_URL=http://backend:4000/api/` if using Compose on the VPS
- `CORS_ORIGINS` should match the VPS dev public origin exactly
- `DATA_DIR=/app/data` with isolated dev volume
- if a non-SQLite database is introduced later, define it explicitly here and in production, but not in local host dev unless necessary

Important rule: VPS dev should be a deployment rehearsal, not a partially customized local mode.

## Production Recommendation

Recommended contract:

- browser always calls same-origin `/api`
- Caddy owns public routing: `/api` and `/media` to backend, everything else to frontend
- Astro SSR always calls internal backend URL, not public URL
- backend CORS should allow only canonical public origin(s)
- backend data and database paths should be explicit and volume-backed

Recommended variable behavior for this mode:

- `PUBLIC_SITE_URL` = canonical production site origin
- `PUBLIC_API_BASE_URL=/api`
- `API_BASE_URL=http://backend:4000/api/`
- `CORS_ORIGINS` = canonical production browser origin(s)
- `DATA_DIR=/app/data`
- `DB_PATH=/app/data/app.db` only if SQLite remains the production database strategy

Important rule: production should not rely on dev-only hard-coded domains, preview hosts, or localhost fallbacks.

## Env File Naming Plan

Current state is confusing because root and frontend examples overlap, while production env files are ignored and named as if they are the main contract.

Recommended naming plan:

- root backend/shared example: `.env.example`
  - backend/runtime variables only
  - examples: `CORS_ORIGINS`, `DATA_DIR`, `DB_PATH`, `DATABASE_URL`, backend-only feature flags, secrets placeholders
- frontend example: `frontend/.env.example`
  - frontend variables only
  - examples: `PUBLIC_SITE_URL`, `PUBLIC_API_BASE_URL`, `API_BASE_URL`, optionally `API_PROXY_TARGET` with a clear “dev only” comment
- optional mode-specific examples, tracked:
  - `.env.dev.example`
  - `.env.vps.example`
  - `.env.prod.example`
  - `frontend/.env.dev.example`
  - `frontend/.env.prod.example`

If the team wants fewer files, the simpler plan is:

- keep `.env.example` for backend/shared runtime only
- keep `frontend/.env.example` for frontend only
- never duplicate `PUBLIC_*` variables in the root example
- document real copied target filenames separately

## Frontend API URL Rules

Use exactly these rules:

1. Browser code should use `PUBLIC_API_BASE_URL`.
   - default should be `/api`
   - this keeps browser traffic same-origin in Compose, VPS dev, and production

2. Astro SSR should use `API_BASE_URL`.
   - in Compose/VPS/prod with container DNS: `http://backend:4000/api/`
   - in pure host dev: `http://localhost:4000/api/` if SSR needs direct backend access

3. `API_PROXY_TARGET` should be dev-server-only.
   - it belongs to Astro/Vite dev proxying, not to long-term runtime API resolution
   - current drift: `frontend/src/lib/api.ts:20-23` treats `API_PROXY_TARGET` as an SSR runtime fallback

4. Do not use `PUBLIC_SITE_URL` as an API transport variable.
   - it is for canonical/public site origin, metadata, links, and absolute URL generation

5. One source of truth per lane:
   - browser lane: `PUBLIC_API_BASE_URL`
   - SSR lane: `API_BASE_URL`
   - dev proxy lane: `API_PROXY_TARGET`

## Backend Data/Database Rules

Use exactly these rules:

1. `DATA_DIR` should be the single root for runtime-generated backend state.
   - media and SQLite path should derive from it unless there is a documented reason not to

2. `DB_PATH` should only matter for SQLite.
   - if `DATABASE_URL` is unset, fallback can become `sqlite:///${DB_PATH}`
   - if `DATABASE_URL` is set to a non-SQLite database, `DB_PATH` becomes irrelevant

3. Centralize path resolution.
   - current drift exists because `backend/app/core/config.py`, `backend/app/db/session.py`, and `backend/app/main.py` each compute related paths separately

4. Make mode intent explicit.
   - local host dev may use a repo-local dev path
   - Compose/VPS/prod should use `/app/data` with mounted storage

5. Keep runtime state out of the image contract.
   - current Compose production path is directionally correct because it mounts `/app/data` as a volume (`docker-compose.yml:27-29`)

## First 5 Safe Changes

These are safe because they are clarifying and contract-defining, not architectural rewrites.

1. Add a tracked `docker-compose.dev.yml` or remove all references to it until it exists.
2. Remove frontend `PUBLIC_*` variables from root `.env.example`, leaving them only in `frontend/.env.example`.
3. Document `API_PROXY_TARGET` as dev-only and stop using it as an SSR runtime fallback in `frontend/src/lib/api.ts`.
4. Centralize backend `DATA_DIR` / `DB_PATH` resolution so `main.py`, `session.py`, and storage helpers share one contract.
5. Replace hard-coded Astro allowed host/domain entries with a documented env-driven or mode-driven approach, or at minimum define which hosts belong to local host dev vs VPS dev.

## Do Not Change Yet

1. Do not change database technology yet.
   - The immediate problem is path/ownership clarity, not SQLite itself.

2. Do not broaden CORS blindly.
   - First define exact browser origins for each mode; then set `CORS_ORIGINS` accordingly.

3. Do not collapse SSR API and browser API variables into one value.
   - They serve different network lanes.

4. Do not make production depend on `localhost` or Astro dev proxy behavior.
   - Those belong only to local host development.

5. Do not keep adding mode-specific one-off hostnames into code without first defining the canonical environment matrix.
   - The current hard-coded hostnames in `frontend/astro.config.mjs` are already a sign of drift.
