# Docker Reproducibility and Deployment Drift Audit

## Scope

Read-only audit of deployment and Docker reproducibility drift in this repository.

Reviewed areas:

- Docker build contexts, Dockerfiles, and dockerignore files
- docker-compose service wiring, bind mounts, named volumes, and env files
- Caddy routing and reverse proxy paths
- backend runtime configuration and mounted runtime data
- Astro SSR frontend API resolution and proxy assumptions
- ignored files that are referenced by deployment workflows
- deployment documentation coverage

Architecture rules applied:

- snake_case contracts
- backend is source of truth
- thin endpoints
- plain dict services
- Astro SSR frontend
- minimal JS
- templates own content meaning
- assets do not own URLs

## Executive Summary

The repository has a working local Compose shape, but production reproducibility currently depends on untracked local files and undocumented operator knowledge.

Highest-risk drift:

1. `docker-compose.yml` requires ignored env files: `.env.prod` and `frontend/.env.prod`.
2. backend Docker ignore rules are in `backend/app/.dockerignore`, but the Compose build context is `./backend`, so those ignore rules are not applied to the backend build context.
3. the backend Dockerfile comments reference `docker-compose.dev.yml`, but that file is not present and is explicitly ignored.
4. Caddy, Compose, Astro, and backend CORS each define overlapping host/proxy assumptions separately.
5. runtime state is stored only in the `backend_data` named volume, with no tracked seed/restore/admin-bootstrap deployment procedure.
6. deployment documentation is effectively absent; `.gitignore` ignores `*.md` except under `hermes/`, which discourages tracking operational docs.

## Findings

### Critical

#### 1. Compose depends on ignored env files required at runtime

Evidence:

- `docker-compose.yml:23-24` loads root `.env.prod` for the backend.
- `docker-compose.yml:38-39` loads `frontend/.env.prod` for the frontend.
- `.gitignore:16-19` ignores `.env*` while only allowing `.env.example` and `frontend/.env.example`.
- `git status --ignored --short` reports both `.env.prod` and `frontend/.env.prod` as ignored.
- No `frontend/.env.example` exists.

Impact:

A fresh clone cannot reproduce the Compose deployment without manually reconstructing ignored files. This is deployment drift because the Compose contract references files that are intentionally not versioned and not fully represented by examples.

Drift details:

- `.env.example` includes keys such as `ADMIN_TOKEN`, `API_PORT`, and `LOG_LEVEL` that are not used by the inspected runtime paths.
- `.env.prod` contains deployed backend keys not present in `.env.example`, including `ENV`, `DATA_DIR`, `ADMIN_SESSION_TTL_DAYS`, `ADMIN_SESSION_COOKIE_SECURE`, `ADMIN_SESSION_COOKIE_SAMESITE`, `ADMIN_SESSION_COOKIE_NAME`, `SECRET_KEY`, `CONTENT_CACHE_ENABLED`, and `CONTENT_CACHE_TTL_SECONDS`.
- `frontend/.env.prod` contains `API_BASE_URL`, but no tracked `frontend/.env.example` exists.

Recommendation:

Track non-secret example files for every env file that Compose requires:

- root backend example for `docker-compose.yml` backend env_file
- frontend example for `docker-compose.yml` frontend env_file

Keep secrets blank, but document all required and optional keys. Compose should either reference tracked example-compatible names in docs or deployment docs should explicitly instruct operators to copy examples into `.env.prod` files.

#### 2. Backend `.dockerignore` is in the wrong directory for the configured build context

Evidence:

- `docker-compose.yml:18-20` sets backend build context to `./backend` and Dockerfile to `app/Dockerfile`.
- Docker only applies `.dockerignore` from the build context root.
- The repository has `backend/app/.dockerignore`, but no `backend/.dockerignore`.
- `backend/app/.dockerignore:9-10` tries to ignore `.env` and `.env.*`.
- `backend/app/.dockerignore:16-17` tries to ignore `tmp`.
- `.gitignore:37-43` shows backend runtime data paths under `backend/data/...`, but those paths are outside `backend/app`.

Impact:

The backend build context can send unintended files from `backend/` to Docker even though the in-tree `.dockerignore` suggests those files are excluded. The image currently only copies `app`, so this is mostly context leakage and build-cache drift today, but it becomes a reproducibility/security risk as soon as a future Dockerfile copies more broadly.

Recommendation:

Move or duplicate backend Docker ignore rules to `backend/.dockerignore`, and include explicit excludes for:

- `data/`
- `tests/`
- `__pycache__/`
- `.pytest_cache/`
- local env files
- generated media/content

Keep `backend/app/.dockerignore` only if there is also a Docker build path whose context root is `backend/app`.

#### 3. Development Compose workflow referenced by Dockerfile is missing and ignored

Evidence:

- `backend/app/Dockerfile:1-2` comments reference `docker compose -f docker-compose.dev.yml up --build backend` and `down`.
- `backend/app/main.py:1` repeats the same dev Compose reference.
- `.gitignore:52-53` explicitly ignores `docker-compose.dev.yml`.
- No `docker-compose.dev.yml` was found in the repository.

Impact:

The repository documents a workflow that cannot be reproduced from a clean checkout. New operators or agents may follow comments into a missing file and infer local-only behavior that is not captured in version control.

Recommendation:

Either track `docker-compose.dev.yml` if it is part of the supported workflow, or remove the comments and document the supported dev/prod Compose commands in a tracked deployment document.

### High

#### 4. Proxy and host rules are split across Caddy, Astro, Compose, and backend CORS

Evidence:

- `Caddyfile:6-14` routes `/api/*` to `backend:4000`.
- `Caddyfile:16-24` routes `/media/*` to `backend:4000`.
- `Caddyfile:26-34` routes all other traffic to `frontend:3000`.
- `docker-compose.yml:41` sets frontend `API_BASE_URL=http://backend:4000/api/`.
- `frontend/.env.prod:5-6` sets both `PUBLIC_API_BASE_URL=/api` and `API_BASE_URL=http://backend:4000/api/`.
- `frontend/astro.config.mjs:29-35` and `43-49` proxy `/api` and `/media` to `API_PROXY_TARGET || http://localhost:4000` for dev/preview.
- `backend/app/main.py:40-48` uses `CORS_ORIGINS` with fallback `http://localhost:3000` and an IP-address regex.
- `.env.prod:6` hard-codes CORS hosts: `http://joycerobins.jrserver,http://jrserver.local,http://10.0.0.253`.
- `frontend/astro.config.mjs:14-17`, `27`, and `40` allow `jrserver.local` and `aaronmac.local`, but not `joycerobins.jrserver` or `10.0.0.253`.
- `frontend/.env.prod:4` sets `PUBLIC_SITE_URL=http://joycerobins.jrserver`.

Impact:

The public hostname set, allowed Astro hostnames, backend CORS origins, and Caddy public entrypoint can drift independently. A deployment may be reachable through Caddy but rejected by Astro host/origin checks or backend CORS, depending on host used.

Recommendation:

Define a single tracked deployment contract for public hosts and derive or document the required values for:

- Caddy site labels/listeners
- Astro `security.allowedDomains` / Vite `allowedHosts`
- backend `CORS_ORIGINS`
- frontend `PUBLIC_SITE_URL`
- frontend SSR `API_BASE_URL`

For production behind Caddy, prefer same-origin browser API URLs (`/api`) and container-internal SSR API URLs (`http://backend:4000/api/`) as explicit separate contracts.

#### 5. Runtime data is mounted, ignored, and not reproducibly seeded

Evidence:

- `docker-compose.yml:28-29` mounts `backend_data:/app/data`.
- `backend/app/main.py:23-27` creates and serves `/app/data/media` at `/media`.
- `backend/app/db/session.py:11-20` defaults the database to `DATA_DIR/app.db` if `DATABASE_URL` is not set.
- `.env.prod:4-5` sets `DATA_DIR=/app/data` and `DATABASE_URL=sqlite:////app/data/app.db`.
- `.gitignore:37-43` and `64-65` ignore generated backend content/media and database files.
- `backend/app/db/init_db.py:11-29` creates tables and performs one SQLite column migration, but does not seed content, media, site settings, or admin users.
- `backend/app/utils/scripts/create_admin_user.py:33-38` defaults to username `admin` and password `password` if no env or argv is supplied.

Impact:

A fresh Compose deployment starts with an empty persistent volume and no documented, tracked way to restore content, media, or create a secure admin user. Existing deployments may work because local named volumes already contain state, which is not reproducible from source.

Architecture note:

This aligns with assets not owning URLs only if backend state is treated as the source of truth and has an explicit backup/restore/seed path. Currently the backend is source of truth at runtime, but the deployment contract for recreating that source is missing.

Recommendation:

Document and/or track a deployment bootstrap process covering:

- database creation/migration expectations
- admin user creation command with required env values
- media/content restore procedure
- named-volume backup and restore
- what data is intentionally excluded from images

Avoid relying on local named volumes as implicit deployment state.

#### 6. Caddyfile is bind-mounted from the working tree

Evidence:

- `docker-compose.yml:9-12` bind-mounts `./Caddyfile:/etc/caddy/Caddyfile:ro` while Caddy data/config use named volumes.

Impact:

The deployment depends on the host checkout layout and the presence of `Caddyfile` beside `docker-compose.yml`. This is acceptable for a single-host Compose deployment, but it is not image-reproducible and should be explicitly documented as a host bind-mount dependency.

Recommendation:

Document this as an intentional bind mount, or build a small Caddy image that copies the Caddyfile when immutable deployments are desired.

### Medium

#### 7. Frontend image bakes build-time public env while Compose also supplies runtime env

Evidence:

- `frontend/Dockerfile:20-21` copies the frontend source and runs `npm run build` during image build.
- `docker-compose.yml:38-41` supplies `frontend/.env.prod` and `API_BASE_URL` at runtime.
- `frontend/src/lib/api.ts:20-34` uses runtime `process.env.API_BASE_URL` only in SSR, but uses `import.meta.env.PUBLIC_API_BASE_URL` as a public env fallback.

Impact:

Any `PUBLIC_*` values used by Astro can be build-time values, while `API_BASE_URL` is runtime-only. Rebuilding the same source with different local `.env` files can produce different frontend artifacts. The current Dockerfile excludes `.env.*` via `frontend/.dockerignore:12-13`, which helps, but it also means build-time public env values must be passed deliberately as build args or avoided.

Recommendation:

Document which frontend values are build-time public config and which are runtime SSR config. For this app shape, keep browser-facing API paths same-origin (`/api`) where possible and avoid environment-specific public URLs baked into the image unless they are intentional.

#### 8. Backend and frontend image dependencies are mostly pinned, but base images are floating

Evidence:

- `backend/app/requirements.txt:1-16` pins Python dependencies exactly.
- `frontend/package-lock.json` exists and `frontend/Dockerfile:5-6` / `17-18` use `npm ci`.
- `backend/app/Dockerfile:3` uses `python:3.12-slim` without a patch or digest pin.
- `frontend/Dockerfile:1`, `13`, and `24` use `node:20-alpine` without a patch or digest pin.
- `docker-compose.yml:4` uses `caddy:2-alpine` without a patch or digest pin.

Impact:

Rebuilding later can pull different Python, Node, Alpine, or Caddy patch versions even with application dependencies pinned. This is normal for convenience but not fully reproducible.

Recommendation:

For reproducible deployment builds, pin base images to specific tags or digests, and document the update process.

#### 9. Frontend production stage carries full `node_modules` from build stage

Evidence:

- `frontend/Dockerfile:32-34` copies `package.json`, `node_modules`, and `dist` from the build stage into the production image.
- `frontend/package.json:18-20` has dev dependencies such as `@types/node` and `typescript`.

Impact:

The runtime image includes all dependencies installed by `npm ci`, including dev dependencies. This increases image size and expands the runtime surface. It is reproducible because it uses the lockfile, but it is not a minimal production artifact.

Recommendation:

If the Astro standalone output does not require full dev dependencies, prune dev dependencies after build or use a production dependency install in the final stage. Verify against Astro SSR standalone requirements before changing.

#### 10. Media URL contract is duplicated between backend and frontend helpers

Evidence:

- `backend/app/core/config.py:27` defines `MEDIA_URL_PREFIX` with default `/media`.
- `backend/app/services/assets/commands.py:72-73` stores generated URLs using `MEDIA_URL_PREFIX`.
- `backend/app/services/assets/images/uploads.py:86-87` stores generated URLs using `MEDIA_URL_PREFIX`.
- `frontend/src/features/assets/images/core/paths.ts:3-20` hard-codes `/media/assets/images/` and path-normalization variants.
- `Caddyfile:16-24` routes `/media/*` to backend.

Impact:

The backend is intended to be the source of truth for asset URLs, but the frontend also embeds assumptions about `/media/assets/images/`. If `MEDIA_URL_PREFIX` changes, frontend normalization and Caddy routing can drift.

Recommendation:

Keep backend-returned `file_path` and `thumb_path` as the canonical asset URLs. Frontend helpers should normalize only legacy/relative values if needed, with comments documenting the backend-owned contract. Any change to `MEDIA_URL_PREFIX` must update Caddy routing and frontend legacy normalization together.

### Low

#### 11. Compose startup order is not readiness-aware

Evidence:

- `docker-compose.yml:13-15` and `42-43` use `depends_on` without health checks.
- backend exposes `/health` at `backend/app/main.py:30-32`.

Impact:

Caddy and frontend can start before backend is ready. Docker restart policies may hide this in steady state, but first boot behavior is less deterministic.

Recommendation:

Add health checks and readiness-aware `depends_on` conditions if startup ordering matters for deployment validation.

#### 12. Deployment documentation is missing and Markdown is broadly ignored

Evidence:

- No README or deployment guide is tracked.
- `.gitignore:49-50` ignores `*.md` globally.
- `.gitignore:69-72` only re-allows `hermes/` markdown.
- The only tracked markdown found is `hermes/HERMES_RULES.md`.

Impact:

Operational knowledge is not captured in the repository. This increases non-reproducible workflows and makes deployment dependent on local memory.

Recommendation:

Allow and track deployment documentation, for example:

- `README.md`
- `docs/deployment.md`
- `docs/docker.md`
- `frontend/.env.example`
- backend/production env example

At minimum, document the exact Compose command, required env files, first-run admin setup, data backup/restore, public hostnames, and Caddy routing expectations.

## Focus Area Checklist

| Focus area | Status | Notes |
|---|---:|---|
| Docker COPY assumptions | Drift found | backend `.dockerignore` is not applied to `./backend` context; frontend copies full source and full build `node_modules`. |
| Ignored files required at runtime | Drift found | `.env.prod` and `frontend/.env.prod` are ignored but required by Compose. |
| localhost assumptions | Drift found | Astro dev/preview defaults to `http://localhost:4000`; backend CORS fallback is `http://localhost:3000`; tests default to localhost. |
| proxy/Caddy routing mismatches | Drift found | Caddy, Astro allowed hosts, CORS origins, and public site URL are independently configured and currently not aligned. |
| environment variable drift | Drift found | example/prod/runtime keys differ; no frontend env example exists. |
| bind mount dependencies | Drift found | Caddyfile is a host bind mount; runtime data is a named volume. |
| non-reproducible workflows | Drift found | missing ignored `docker-compose.dev.yml`; runtime state/admin bootstrap not reproducible from source. |
| missing deployment documentation | Drift found | no tracked README/deployment docs; markdown broadly ignored. |

## Recommended Remediation Order

1. Add tracked env examples matching Compose-required env files.
2. Add `backend/.dockerignore` for the actual backend build context.
3. Decide whether `docker-compose.dev.yml` is supported; track it or remove references.
4. Write deployment docs covering env setup, Compose command, hosts, Caddy routing, and first-run bootstrap.
5. Align host/origin contracts across Caddy, Astro, backend CORS, and frontend public site URL.
6. Document or automate backend volume backup/restore and admin user creation.
7. Pin base images more tightly if deployment reproducibility requires byte-for-byte rebuild confidence.
8. Review whether frontend runtime image can avoid copying dev dependencies.

## Verification Performed

Read-only checks performed:

- inspected `docker-compose.yml`
- inspected `Caddyfile`
- inspected backend and frontend Dockerfiles
- inspected backend and frontend dockerignore files
- inspected env example/prod files present in the working tree
- inspected `.gitignore`
- inspected backend runtime config, DB session, static media mount, and admin user script
- inspected frontend Astro config and API resolution helper
- checked tracked and ignored files with `git status --ignored --short` and `git ls-files`

No packages were installed. No commits or pushes were made. The only file created by this task is this audit report.
