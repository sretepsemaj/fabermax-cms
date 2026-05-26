# Docker Reproducibility Remediation Plan

## Purpose

This plan prioritizes remediation work from `hermes/audits/docker_reproducibility_audit.md`.

Goal: make Docker and deployment workflows reproducible from a fresh checkout while preserving the project architecture rules:

- backend is source of truth
- snake_case contracts
- thin endpoints
- plain dict services
- Astro SSR frontend
- minimal JS
- templates own content meaning
- assets do not own URLs

## Overall Remediation Strategy

Fix the reproducibility contract before optimizing images.

Recommended sequence:

1. Make required runtime configuration discoverable and reproducible.
2. Fix Docker build-context hygiene.
3. Remove or track missing workflow references.
4. Document deployment and runtime-state bootstrap.
5. Align host/proxy/origin contracts.
6. Stabilize runtime volume operations.
7. Add readiness checks.
8. Tighten image reproducibility and size.

## Priority Overview

| Order | Category | Item | Risk | Effort | Impact |
|---:|---|---|---|---|---|
| 1 | Critical immediate fixes | Add tracked env examples for Compose-required env files | Critical | Low | Very high |
| 2 | Critical immediate fixes | Add `backend/.dockerignore` for actual build context | Critical | Low | High |
| 3 | Critical immediate fixes | Resolve missing `docker-compose.dev.yml` references | High | Low | High |
| 4 | Critical immediate fixes | Add minimal deployment runbook | High | Medium | Very high |
| 5 | Recommended stabilization work | Align host, CORS, Astro, Caddy, and API URL contracts | High | Medium | High |
| 6 | Recommended stabilization work | Document backend data volume bootstrap, backup, and restore | High | Medium | High |
| 7 | Recommended stabilization work | Make admin bootstrap safe and explicit | High | Medium | High |
| 8 | Recommended stabilization work | Clarify frontend build-time vs runtime env contract | Medium | Low | Medium |
| 9 | Future improvements | Add health checks and readiness-aware startup | Medium | Medium | Medium |
| 10 | Future improvements | Formalize media URL ownership contract | Medium | Medium | Medium |
| 11 | Optional optimizations | Pin base images by patch version or digest | Medium | Low-Medium | Medium |
| 12 | Optional optimizations | Reduce frontend runtime dependencies/image size | Low-Medium | Medium | Low-Medium |
| 13 | Optional optimizations | Consider immutable Caddy image instead of bind mount | Low | Medium | Low-Medium |

---

# Critical Immediate Fixes

These should be addressed first because they directly block clean-checkout deployment or make Docker behavior misleading.

## 1. Add tracked env examples for Compose-required env files

Audit source finding:

- Finding 1: Compose depends on ignored env files required at runtime.

Files likely involved:

- `.env.example`
- `frontend/.env.example`
- optionally `docs/deployment.md` or `hermes/audits/` until docs markdown is unignored
- no secrets should be committed

Risk:

- A fresh clone cannot run `docker compose up --build` because required env files are ignored and not fully represented by tracked examples.
- Operators may reconstruct env files differently, causing backend/frontend/API drift.
- Missing frontend env example makes Astro SSR/browser API behavior implicit.

Effort:

- Low.
- Mostly documentation/example-file work.
- Requires deciding names and defaults, not code architecture changes.

Likely impact:

- Very high.
- Converts hidden local deployment state into a visible contract.
- Reduces agent/operator guesswork immediately.

Recommended remediation:

1. Update root `.env.example` so it reflects backend production runtime keys actually used by Compose and backend code.
2. Create `frontend/.env.example` with frontend runtime/build-time keys.
3. Keep secrets blank or with obvious placeholder values.
4. Include comments that distinguish:
   - backend-only secrets
   - backend runtime config
   - frontend public build-time config
   - frontend SSR runtime config
5. Make sure `.gitignore` allows `frontend/.env.example` as intended.

Exact remediation order:

1. Inventory final backend keys:
   - `ENV`
   - `DATA_DIR`
   - `DATABASE_URL`
   - `CORS_ORIGINS`
   - `ADMIN_SESSION_TTL_DAYS`
   - `ADMIN_SESSION_COOKIE_SECURE`
   - `ADMIN_SESSION_COOKIE_SAMESITE`
   - `ADMIN_SESSION_COOKIE_NAME`
   - `ADMIN_SESSION_PEPPER`
   - `CONTENT_CACHE_ENABLED`
   - `CONTENT_CACHE_TTL_SECONDS`
   - `MEDIA_URL_PREFIX`
   - `OPENAI_API_KEY`
   - `ORION_MODEL_PROVIDER`
   - `ORION_MODEL_NAME`
   - `ORION_MODEL_ENABLED`
   - `ORION_MODEL_MAX_OUTPUT_TOKENS`
   - `ORION_MODEL_TIMEOUT_SECONDS`
2. Remove or mark stale keys in `.env.example`:
   - `ADMIN_TOKEN`
   - `API_PORT`
   - `LOG_LEVEL`
   - `SECRET_KEY` if unused by code
3. Add `frontend/.env.example` with:
   - `PUBLIC_ENV`
   - `PUBLIC_SITE_URL`
   - `PUBLIC_API_BASE_URL=/api`
   - `API_BASE_URL=http://backend:4000/api/`
   - optional `API_PROXY_TARGET=http://localhost:4000` for local preview/dev docs only
4. Document copy commands:
   - `cp .env.example .env.prod`
   - `cp frontend/.env.example frontend/.env.prod`
5. Verify no secret values are committed.

Dependencies:

- None.

Do before:

- host/proxy alignment
- deployment docs
- any Compose behavior changes

## 2. Add `backend/.dockerignore` for the actual backend build context

Audit source finding:

- Finding 2: backend `.dockerignore` is in the wrong directory for the configured build context.

Files likely involved:

- create `backend/.dockerignore`
- optionally keep or remove `backend/app/.dockerignore` after deciding whether `backend/app` is ever used as a context

Risk:

- Docker currently ignores `backend/app/.dockerignore` when building with context `./backend`.
- Unintended backend files can be sent to Docker build context.
- Future broad `COPY` instructions could accidentally include local data, tests, caches, or env files.

Effort:

- Low.
- Mostly moving/copying existing ignore rules and adding backend-context paths.

Likely impact:

- High.
- Makes Docker context behavior match developer intent.
- Reduces security and reproducibility drift.

Recommended remediation:

Create `backend/.dockerignore` that is rooted at `backend/`, not `backend/app/`.

Recommended contents should exclude at least:

- `.git`
- `.gitignore`
- `.env`
- `.env.*`
- `data/`
- `tests/`
- `__pycache__/`
- `*.pyc`
- `.pytest_cache/`
- `.mypy_cache/`
- `.venv/`
- `.vscode/`
- `.idea/`
- `.DS_Store`
- `tmp/`

Exact remediation order:

1. Add `backend/.dockerignore` using backend-context-relative paths.
2. Compare with `backend/app/.dockerignore`.
3. Decide if `backend/app/.dockerignore` is still useful:
   - keep it only if direct builds from `backend/app` are supported
   - otherwise remove it in a separate cleanup step after confirming no workflow uses it
4. Run a non-destructive Docker build-context check in a later implementation phase if allowed.

Dependencies:

- None.

Do before:

- Dockerfile COPY changes
- image optimization

## 3. Resolve missing `docker-compose.dev.yml` references

Audit source finding:

- Finding 3: Development Compose workflow referenced by Dockerfile is missing and ignored.

Files likely involved:

- `backend/app/Dockerfile`
- `backend/app/main.py`
- `.gitignore`
- optionally `docker-compose.dev.yml`
- deployment docs/runbook

Risk:

- Comments direct operators and agents to a workflow that does not exist in the repository.
- `.gitignore` explicitly ignores the missing file, reinforcing non-reproducible local-only workflows.
- Future fixes may target the wrong Compose file.

Effort:

- Low.
- Requires a product decision: supported dev Compose file or remove stale references.

Likely impact:

- High.
- Eliminates a false deployment path.
- Improves clean-checkout reliability.

Recommended remediation:

Choose one path:

Preferred if dev Compose is supported:

1. Track `docker-compose.dev.yml`.
2. Remove its ignore rule from `.gitignore`.
3. Document how dev Compose differs from production Compose.

Preferred if dev Compose is not supported:

1. Remove comments referencing `docker-compose.dev.yml`.
2. Keep only supported commands in deployment docs.
3. Remove the `.gitignore` rule if it is no longer needed.

Exact remediation order:

1. Decide whether dev Compose is part of the project contract.
2. If yes, add the file and docs first, then update comments to point to docs.
3. If no, remove comments in `backend/app/Dockerfile` and `backend/app/main.py`.
4. Update `.gitignore` accordingly.
5. Verify no remaining tracked text references `docker-compose.dev.yml` unless the file is tracked.

Dependencies:

- None.

Do before:

- final deployment documentation

## 4. Add minimal deployment runbook

Audit source findings:

- Finding 12: Deployment documentation is missing and Markdown is broadly ignored.
- Also supports findings 1, 3, 5, and 6.

Files likely involved:

- preferred: `docs/deployment.md` and `.gitignore` update to allow docs markdown
- acceptable interim: `hermes/audits/deployment_runbook.md` if general markdown remains ignored
- `README.md` later if broad docs are desired

Risk:

- Deployment depends on local memory.
- Operators do not have a tracked source for required env files, Compose command, public hosts, data restore, admin setup, or Caddy routing.
- Future audits will keep rediscovering the same drift.

Effort:

- Medium.
- Requires writing and validating exact commands but not necessarily changing app code.

Likely impact:

- Very high.
- Turns hidden operational assumptions into a reproducible process.
- Gives future implementation agents a source of truth.

Recommended remediation:

Add a deployment runbook covering:

1. prerequisites
2. env file creation from examples
3. required hostnames and DNS/local network expectations
4. Compose build/start/stop commands
5. first-run database behavior
6. admin user creation
7. media/content restore
8. Caddy routing and bind-mount expectations
9. verification URLs:
   - frontend root
   - backend `/health`
   - `/api/...` through Caddy
   - `/media/...` through Caddy when sample media exists
10. backup/restore commands for named volumes

Exact remediation order:

1. First finish env examples.
2. Decide docs location and `.gitignore` policy for markdown docs.
3. Add minimal deployment runbook.
4. Keep it procedural and explicit; avoid broad architecture commentary.
5. Include a short troubleshooting section for host/CORS/Astro allowed-host mismatches.
6. Cross-link from `README.md` later if/when a README is allowed.

Dependencies:

- Item 1 should come first.
- Item 3 should be decided before finalizing command references.

Do before:

- runtime-state stabilization work
- optional image optimizations

---

# Recommended Stabilization Work

These items should follow the critical fixes. They reduce deployment drift and make the system stable across hostnames, volumes, and SSR behavior.

## 5. Align host, CORS, Astro, Caddy, and API URL contracts

Audit source finding:

- Finding 4: Proxy and host rules are split across Caddy, Astro, Compose, and backend CORS.

Files likely involved:

- `Caddyfile`
- `docker-compose.yml`
- `.env.example`
- `.env.prod` in deployment only, not committed with secrets
- `frontend/.env.example`
- `frontend/astro.config.mjs`
- deployment docs

Risk:

- App may be reachable through Caddy but rejected by Astro host/origin checks.
- Backend CORS origins may not match public site URLs.
- Browser API requests and SSR API requests may use different assumptions.
- Host-specific local values can leak into production behavior.

Effort:

- Medium.
- Requires deciding canonical hostnames and separating browser same-origin API from container-internal SSR API.

Likely impact:

- High.
- Reduces deployment surprises and makes proxy behavior predictable.

Recommended remediation:

Define one host contract and apply it consistently:

- public site hostnames
- internal Docker service names
- browser API base URL
- SSR API base URL
- CORS origins
- Astro allowed hosts/domains
- Caddy routes

Recommended conventions:

- Browser/public API URL: `/api`
- Browser/public media URL: `/media`
- Frontend SSR API URL inside Compose: `http://backend:4000/api/`
- Backend media URL prefix: `/media`
- Caddy public routing:
  - `/api/*` to `backend:4000`
  - `/media/*` to `backend:4000`
  - everything else to `frontend:3000`

Exact remediation order:

1. List canonical public hostnames, e.g. `joycerobins.jrserver`, `jrserver.local`, and/or IP host.
2. Update env examples to include those as placeholders, not hidden local values.
3. Update `frontend/astro.config.mjs` allowed hosts/domains to match the deployment contract.
4. Update backend `CORS_ORIGINS` examples to match public site origins.
5. Confirm `PUBLIC_SITE_URL` matches the canonical public site URL.
6. Keep `API_BASE_URL=http://backend:4000/api/` for SSR in Compose.
7. Keep `PUBLIC_API_BASE_URL=/api` for browser/same-origin behavior.
8. Document local dev `API_PROXY_TARGET=http://localhost:4000` separately from production.
9. Verify all docs and examples use the same host set.

Dependencies:

- Item 1 should come first.
- Item 4 should be in progress or complete.

Do before:

- adding deployment validation checks

## 6. Document backend data volume bootstrap, backup, and restore

Audit source finding:

- Finding 5: Runtime data is mounted, ignored, and not reproducibly seeded.

Files likely involved:

- deployment docs
- possibly scripts later, but initial remediation can be docs-only
- possibly `backend/app/utils/scripts/` later if adding safe helper scripts

Risk:

- Fresh deployment has empty DB/media.
- Existing deployments rely on named volume state that cannot be recreated from source.
- Media/content restore procedure is undefined.
- Backend is source of truth at runtime, but the source-of-truth data lifecycle is undocumented.

Effort:

- Medium.
- Documentation is low effort; validated backup/restore scripts are medium.

Likely impact:

- High.
- Makes recovery and migration reproducible.
- Protects backend source-of-truth data.

Recommended remediation:

Document the data lifecycle explicitly:

- named volume: `backend_data`
- in-container path: `/app/data`
- database path: `/app/data/app.db`
- media path: `/app/data/media`
- what is generated and intentionally ignored
- backup command for the named volume
- restore command for the named volume
- first-run expectations when no volume exists

Exact remediation order:

1. Document what `backend_data` contains.
2. Document first-run behavior: DB tables are created automatically, but content/admin/media are not seeded.
3. Add backup procedure for the named volume.
4. Add restore procedure for the named volume.
5. Add deployment verification after restore.
6. Only after docs exist, consider adding helper scripts for backup/restore.

Dependencies:

- Item 4 should come first or be updated together.

Do before:

- any production migration or host move

## 7. Make admin bootstrap safe and explicit

Audit source finding:

- Finding 5: Runtime data is mounted, ignored, and not reproducibly seeded.

Files likely involved:

- deployment docs
- `backend/app/utils/scripts/create_admin_user.py` in a later implementation phase
- env examples

Risk:

- The admin bootstrap script defaults to `admin` / `password` if env or args are omitted.
- A fresh deployment can create insecure credentials if the script is run carelessly.
- No runbook explains secure first-run admin creation.

Effort:

- Medium.
- Docs-only mitigation is low effort; changing script behavior requires code/test updates.

Likely impact:

- High.
- Reduces security risk during first deployment.
- Makes first-run state reproducible.

Recommended remediation:

Immediate docs remediation:

1. Document that `ADMIN_USERNAME` and `ADMIN_PASSWORD` must be set when creating an admin user.
2. Document the exact Compose exec command to create/update the admin.
3. Warn against relying on defaults.

Follow-up code remediation:

1. Change `create_admin_user.py` so production mode refuses default `password`.
2. Require explicit password via env or arg when `ENV=prod` or `ENV=production`.
3. Add a clear error message.
4. Add tests or at least a manual verification command.

Exact remediation order:

1. Add docs warning first.
2. Add env example entries for `ADMIN_USERNAME` and `ADMIN_PASSWORD` if they are part of bootstrap flow, marked as bootstrap-only and not necessarily service runtime env.
3. Update script behavior in a separate code change.
4. Verify secure failure when password is missing in production mode.

Dependencies:

- Item 6 should be documented alongside this.

Do before:

- handing deployment to another operator

## 8. Clarify frontend build-time vs runtime env contract

Audit source finding:

- Finding 7: Frontend image bakes build-time public env while Compose also supplies runtime env.

Files likely involved:

- `frontend/.env.example`
- deployment docs
- possibly `frontend/Dockerfile` later if build args are desired
- `frontend/src/lib/api.ts` only if behavior changes are needed

Risk:

- `PUBLIC_*` values may be baked at build time by Astro.
- Runtime `env_file` values can create a false sense that public browser config changes without rebuild.
- Rebuilding with local env differences can produce different artifacts.

Effort:

- Low for docs/examples.
- Medium if changing Dockerfile to use explicit build args.

Likely impact:

- Medium.
- Reduces surprise around Astro SSR/public env behavior.

Recommended remediation:

Document and enforce a two-lane env model:

- build-time public lane:
  - `PUBLIC_ENV`
  - `PUBLIC_SITE_URL`
  - `PUBLIC_API_BASE_URL`
- runtime SSR lane:
  - `API_BASE_URL`
  - optional `API_PROXY_TARGET` only for dev/preview

Recommended defaults:

- `PUBLIC_API_BASE_URL=/api`
- `API_BASE_URL=http://backend:4000/api/`

Exact remediation order:

1. Add comments in `frontend/.env.example` explaining build-time vs runtime.
2. Document whether changing `PUBLIC_*` values requires rebuilding the frontend image.
3. Keep browser API same-origin where possible to avoid environment-specific rebuilds.
4. Only add Docker build args if a real deployment need appears.

Dependencies:

- Item 1 should come first.
- Item 5 should define canonical hosts first if `PUBLIC_SITE_URL` is used.

Do before:

- any frontend image promotion/reuse workflow

---

# Future Improvements

These are useful but should wait until the deployment contract is visible and stable.

## 9. Add health checks and readiness-aware startup

Audit source finding:

- Finding 11: Compose startup order is not readiness-aware.

Files likely involved:

- `docker-compose.yml`
- possibly backend health endpoint if `/health` needs expansion

Risk:

- `depends_on` controls start order, not readiness.
- Frontend or Caddy may start before backend is ready.
- First boot can produce transient errors that look like routing/config problems.

Effort:

- Medium.
- Compose health checks are straightforward, but readiness behavior depends on Compose version and desired compatibility.

Likely impact:

- Medium.
- Better startup determinism and easier deployment verification.

Recommended remediation:

1. Add a backend healthcheck using `/health`.
2. Consider frontend healthcheck if there is a stable endpoint.
3. Use readiness-aware `depends_on` only if supported by the target Compose environment.
4. Document expected startup status checks.

Exact remediation order:

1. Verify `/health` returns success in container context.
2. Add backend healthcheck.
3. Add frontend healthcheck if useful.
4. Add Caddy dependency/readiness behavior if supported.
5. Update deployment docs with `docker compose ps` expectations.

Dependencies:

- Item 4 deployment docs should exist first.
- Item 5 host/proxy contract should be mostly aligned.

## 10. Formalize media URL ownership contract

Audit source finding:

- Finding 10: Media URL contract is duplicated between backend and frontend helpers.

Files likely involved:

- backend asset services
- frontend asset path helpers
- deployment docs or architecture docs
- tests in a later implementation phase

Risk:

- Backend stores URLs using `MEDIA_URL_PREFIX`.
- Frontend also hard-codes `/media/assets/images/` normalization behavior.
- A future media prefix change could break Caddy routing or frontend rendering.

Effort:

- Medium.
- Mostly documentation and contract tests unless changing implementation.

Likely impact:

- Medium.
- Protects backend-as-source-of-truth and assets-do-not-own-URLs architecture rules.

Recommended remediation:

Backend should remain source of truth for asset URLs:

- backend returns canonical `file_path` and `thumb_path`
- frontend renders backend-provided URLs directly
- frontend normalization exists only for legacy/relative values
- Caddy route `/media/*` must match backend `MEDIA_URL_PREFIX`

Exact remediation order:

1. Document the media URL contract.
2. Add comments near frontend normalization explaining legacy-only behavior.
3. Add backend/frontend contract tests if test infrastructure supports it.
4. If `MEDIA_URL_PREFIX` becomes configurable in deployment, document required Caddy updates.

Dependencies:

- Item 5 should define `/media` routing first.
- Item 6 should define backend data/media lifecycle first.

---

# Optional Optimizations

These improve reproducibility or efficiency but should not block the core remediation work.

## 11. Pin base images by patch version or digest

Audit source finding:

- Finding 8: Backend and frontend image dependencies are mostly pinned, but base images are floating.

Files likely involved:

- `backend/app/Dockerfile`
- `frontend/Dockerfile`
- `docker-compose.yml`
- deployment docs

Risk:

- `python:3.12-slim`, `node:20-alpine`, and `caddy:2-alpine` can change over time.
- Rebuilds can pull different OS/runtime patches without source changes.
- Debugging image drift becomes harder.

Effort:

- Low to medium.
- Pinning tags is low effort; digest pinning requires update discipline.

Likely impact:

- Medium.
- Improves reproducibility but increases maintenance responsibility.

Recommended remediation:

Choose a pinning policy:

- moderate: pin patch tags where available
- strict: pin digests and update deliberately

Exact remediation order:

1. Decide whether convenience or strict reproducibility matters more.
2. Pin `python`, `node`, and `caddy` images consistently.
3. Document how and when to update pins.
4. Rebuild and smoke-test after each pin update.

Dependencies:

- Should wait until critical Docker/env/docs drift is fixed.

## 12. Reduce frontend runtime dependencies/image size

Audit source finding:

- Finding 9: Frontend production stage carries full `node_modules` from build stage.

Files likely involved:

- `frontend/Dockerfile`
- `frontend/package.json`
- deployment verification docs

Risk:

- Runtime image includes dev dependencies.
- Larger image and broader dependency surface than necessary.
- Optimization changes can break Astro SSR if standalone output still expects dependencies.

Effort:

- Medium.
- Needs verification against Astro SSR standalone output.

Likely impact:

- Low to medium.
- Better image size/security posture, but does not solve clean-checkout reproducibility by itself.

Recommended remediation:

1. Confirm what `@astrojs/node` standalone output requires at runtime.
2. Test pruning dev dependencies after build.
3. If safe, adjust final stage to include only production/runtime dependencies and `dist`.
4. Keep the change separate from functional deployment fixes.

Exact remediation order:

1. Complete env/docs/build-context fixes first.
2. Create a test branch for image-size optimization.
3. Measure image size before change.
4. Apply prune/runtime dependency change.
5. Build and smoke-test SSR routes, API fetches, and static assets.
6. Measure image size after change.

Dependencies:

- Item 8 should be clarified first.
- Item 9 health/smoke checks make this safer.

## 13. Consider immutable Caddy image instead of bind mount

Audit source finding:

- Finding 6: Caddyfile is bind-mounted from the working tree.

Files likely involved:

- `Caddyfile`
- `docker-compose.yml`
- optional new Caddy Dockerfile
- deployment docs

Risk:

- Bind mount depends on host checkout layout.
- Caddy config can drift independently of built images.
- This is acceptable for single-host Compose if documented.

Effort:

- Medium.
- Requires creating and maintaining a tiny Caddy image or Compose build target.

Likely impact:

- Low to medium.
- Helps immutable deployment workflows but is not essential for current single-host Compose.

Recommended remediation:

Initial remediation should be documentation only:

1. Document `./Caddyfile:/etc/caddy/Caddyfile:ro` as an intentional host bind mount.
2. Keep Caddy config tracked.
3. Only create an immutable Caddy image if deployments move beyond local Compose or require image-only promotion.

Exact remediation order:

1. Document bind mount dependency in deployment runbook.
2. After core deployment is stable, decide whether immutable Caddy config is needed.
3. If needed, create a Caddy image that copies `Caddyfile`.
4. Update Compose to use that build/image.
5. Verify routing for `/api`, `/media`, and frontend fallback.

Dependencies:

- Item 4 deployment runbook should be complete first.
- Item 5 route contract should be stable first.

---

# Exact End-to-End Remediation Order

## Phase 1: Make clean-checkout deployment possible

1. Update root env example to match backend runtime reality.
2. Add `frontend/.env.example`.
3. Add `backend/.dockerignore` at the actual backend context root.
4. Decide and resolve `docker-compose.dev.yml` references.
5. Add a minimal deployment runbook with env copy commands and Compose commands.

Exit criteria:

- A developer can identify every required env key from tracked files.
- Docker backend build context ignore behavior is correct.
- No tracked comments point to missing deployment files.
- A clean-checkout deployment path is documented.

## Phase 2: Stabilize public/internal routing contracts

6. Define canonical public hostnames.
7. Align frontend Astro allowed hosts/domains with canonical hostnames.
8. Align backend `CORS_ORIGINS` examples with canonical public origins.
9. Confirm browser API remains `/api` and SSR API remains `http://backend:4000/api/` under Compose.
10. Document Caddy route ownership for `/api`, `/media`, and frontend fallback.

Exit criteria:

- Hostnames are listed once in docs and reflected consistently in examples/config.
- Browser API, SSR API, and Caddy routes have separate named responsibilities.

## Phase 3: Stabilize backend source-of-truth data

11. Document named volume contents and first-run behavior.
12. Document database/media backup and restore.
13. Document secure admin user creation.
14. Update admin bootstrap script later to reject default password in production.
15. Add or document verification after restore/admin bootstrap.

Exit criteria:

- Backend data lifecycle is reproducible enough for backup, restore, and fresh deployment.
- Admin bootstrap no longer depends on unsafe implicit defaults.

## Phase 4: Add deployment validation and guardrails

16. Add backend healthcheck.
17. Add frontend healthcheck if there is a stable endpoint.
18. Make startup readiness-aware if supported by target Compose.
19. Add deployment smoke-check commands to docs.
20. Add media URL ownership notes or tests.

Exit criteria:

- Deployment status can be checked deterministically.
- `/health`, frontend root, `/api`, and `/media` behavior are validated.

## Phase 5: Optimize reproducibility and image shape

21. Decide base image pinning policy.
22. Pin base images by patch tag or digest.
23. Evaluate frontend runtime dependency pruning.
24. Consider immutable Caddy image only if host bind mounts become a deployment problem.

Exit criteria:

- Rebuild drift is reduced intentionally.
- Runtime image size/surface is optimized without changing app behavior.

---

# Implementation Notes for Future Work

## Keep changes separated

Recommended separate PRs/branches:

1. env examples and deployment docs
2. backend `.dockerignore`
3. dev Compose reference cleanup or tracked dev Compose
4. host/proxy/CORS alignment
5. data/bootstrap docs and admin script safety
6. health checks
7. image pinning and optimization

## Verification commands to document later

Do not run these as part of this read-only planning task. They are intended for the future remediation implementation phase.

Suggested future checks:

```bash
docker compose config
docker compose build --no-cache backend frontend
docker compose up -d
curl -f http://localhost/ || true
curl -f http://localhost/health || true
curl -f http://localhost/api/public/v1/site || true
docker compose ps
```

Adjust hostnames and API paths after the deployment contract is finalized.

## Architecture guardrails

When implementing the plan:

- Do not move source-of-truth behavior into frontend config.
- Keep backend-generated `file_path` and `thumb_path` canonical for assets.
- Keep frontend API helpers thin and SSR-oriented.
- Do not add client JavaScript for deployment concerns.
- Keep Caddy as routing/proxy layer only.
- Keep services as plain dict producers where code changes are needed.
- Preserve snake_case response contracts.
