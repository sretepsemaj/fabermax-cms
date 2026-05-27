# Backend Core Config Audit

## Executive Summary

Confirmed findings:

- The backend already has a small, understandable config surface centered on `backend/app/core/config.py`, `backend/app/db/session.py`, and `backend/app/main.py`.
- The current setup is usable and reasonably lightweight. It does not need a large new config framework.
- The biggest issue is not complexity; it is split ownership. Important runtime settings are defined in one place but read again elsewhere with fresh `os.getenv(...)` calls.
- The most important duplication is around:
  - `DATA_DIR`
  - `DB_PATH`
  - `DATABASE_URL`
  - media path resolution
  - admin cookie/session settings
  - CORS origin handling
- The current foundation is good enough to continue working, but it should be cleaned before deeper endpoint, test, and service work so future changes do not multiply config drift.

Best concise judgment:
- Good small foundation
- Not centralized enough yet
- Safe to improve incrementally
- Should be cleaned before broader backend expansion

Context note:
- I used these reports as context where available:
  - `hermes/audits/config_environment_report.md`
  - `hermes/audits/env_cleanup_review.md`
  - `hermes/audits/test_report.md`
- `hermes/audits/core_routing_architecture_report.md` was requested but was not present at the specified path during this audit, so I did not rely on it.

## Current Config Map

Confirmed config ownership today:

### 1. `backend/app/core/config.py`

Primary central config module for:
- content cache flags
- upload/image limits
- `DATA_DIR` string default
- `MEDIA_URL_PREFIX`
- Orion model flags
- Orion model provider/name/token/time settings
- `OPENAI_API_KEY`

This is the clearest existing config hub.

### 2. `backend/app/db/session.py`

Owns database bootstrap/runtime resolution for:
- `DATA_DIR` path resolution
- `DB_PATH`
- `DATABASE_URL`
- SQLAlchemy engine construction

This file currently acts like a second config center for storage/database settings.

### 3. `backend/app/main.py`

Owns application boot-time environment handling for:
- `DATA_DIR` path resolution again
- `MEDIA_DIR` creation
- CORS parsing via `CORS_ORIGINS`
- localhost fallback behavior
- permissive IP-origin regex behavior

This is effectively a third config entry point.

### 4. `backend/app/services/assets/_storage.py`

Consumes `DATA_DIR` from `app.core.config` and derives:
- media root
- asset storage subdirectories

This is good in intention, but because `DATA_DIR` itself is inconsistently resolved elsewhere, storage ownership is only partially centralized.

### 5. `backend/app/services/auth/_config.py`

Owns some auth/session config access:
- `ADMIN_SESSION_TTL_DAYS`
- `ADMIN_SESSION_COOKIE_NAME`
- `ADMIN_SESSION_PEPPER`

This is a useful small sub-config module, but it is incomplete because cookie secure/samesite settings are read elsewhere.

### 6. `backend/app/api/endpoints/admin/admin_auth.py`

Reads env directly for:
- `ADMIN_SESSION_COOKIE_SECURE`
- `ADMIN_SESSION_COOKIE_SAMESITE`
- `ENV` fallback logic for secure cookies

This weakens config centralization because auth config is split between endpoint code and auth config helpers.

### 7. `backend/app/utils/scripts/create_admin_user.py`

Reads admin seed inputs directly from env or CLI args:
- `ADMIN_USERNAME`
- `ADMIN_PASSWORD`

This is acceptable for a script, but the defaults are risky.

### 8. `backend/app/services/orion/model/client.py`

Does not read env directly. It correctly consumes Orion settings from `app.core.config`.

This is one of the cleaner parts of the design.

### 9. Environment examples and deployment files

Examples define intended mode-specific values:
- `.env.example`
- `.env.local.example`
- `.env.vps-dev.example`
- `.env.prod.example`
- `.env.keys.example`

Deployment wiring:
- `docker-compose.yml`
- `docker-compose.vps-dev.yml`

These examples are clearer than the runtime Python implementation in some areas. The docs/examples are ahead of the code centralization.

## Direct Env Reads

Confirmed direct `os.getenv(...)` reads in scope and closely related boot/auth files:

### Central-ish config reads
- `backend/app/core/config.py`
  - `CONTENT_CACHE_ENABLED`
  - `CONTENT_CACHE_TTL_SECONDS`
  - `DATA_DIR`
  - `MEDIA_URL_PREFIX`
  - image/upload settings
  - `MAX_FEATURED_ASSETS`
  - `ORION_MODEL_ENABLED`
  - `ORION_MODEL_PROVIDER`
  - `ORION_MODEL_NAME`
  - `ORION_MODEL_MAX_OUTPUT_TOKENS`
  - `ORION_MODEL_TIMEOUT_SECONDS`
  - `OPENAI_API_KEY`

### Database/path reads
- `backend/app/db/session.py`
  - `DATA_DIR`
  - `DB_PATH`
  - `DATABASE_URL`

### App boot reads
- `backend/app/main.py`
  - `DATA_DIR`
  - `CORS_ORIGINS`

### Auth/session reads
- `backend/app/services/auth/_config.py`
  - `ADMIN_SESSION_TTL_DAYS`
  - `ADMIN_SESSION_COOKIE_NAME`
  - `ADMIN_SESSION_PEPPER`
- `backend/app/api/endpoints/admin/admin_auth.py`
  - `ADMIN_SESSION_COOKIE_SECURE`
  - `ADMIN_SESSION_COOKIE_SAMESITE`
  - `ENV`

### Admin seed script reads
- `backend/app/utils/scripts/create_admin_user.py`
  - `ADMIN_USERNAME`
  - `ADMIN_PASSWORD`

Confirmed conclusion:
- Direct env reads are still too distributed for a codebase this small.
- The number of settings is fine.
- The placement is the problem.

Practical standard I would aim for:
- one top-level config module for app/runtime settings
- optional small sub-config helpers only when they do not re-read overlapping values
- scripts may read env directly if they are intentionally standalone, but dangerous defaults should be removed

## Data And Database Config Review

Confirmed current behavior:

### `backend/app/core/config.py`
- defines `DATA_DIR = os.getenv("DATA_DIR", "data")`
- does not define `DB_PATH`
- does not define `DATABASE_URL`
- keeps `DATA_DIR` as a plain string

### `backend/app/db/session.py`
- computes `PROJECT_ROOT`
- resolves `DATA_DIR` as a `Path`, defaulting to `PROJECT_ROOT / "data"`
- creates the data directory
- resolves `DB_PATH`, defaulting to `DATA_DIR / "app.db"`
- resolves `DATABASE_URL`, preferring explicit env and otherwise building SQLite URL from `DB_PATH`

### `backend/app/main.py`
- computes `PROJECT_ROOT` again
- resolves `DATA_DIR` again
- derives `MEDIA_DIR = DATA_DIR / "media"`
- creates the media directory

Confirmed strengths:
- ownership intention is understandable: runtime state belongs under `DATA_DIR`, and SQLite falls back under that tree.
- the env examples for local/VPS/prod align with this model.
- `DATABASE_URL` correctly wins over SQLite fallback.

Confirmed problems:
- `DATA_DIR` is defined three different ways across `config.py`, `session.py`, and `main.py`.
- `config.py` defaults to relative string `data`, while `session.py` and `main.py` resolve project-root-relative paths.
- `DB_PATH` only exists in `session.py`, so path ownership is not shared with the rest of the app.
- path creation happens in more than one place.

Why this matters before deeper endpoint/test work:
- tests and scripts need one durable answer to “where does state live?”
- new services may guess and add their own path logic
- agents and maintainers will otherwise keep reading multiple files to understand storage behavior

Safe vs risky defaults:

Safe enough:
- fallback from missing `DATABASE_URL` to SQLite based on `DB_PATH`
- local mode examples using repo-local backend data path
- VPS/prod examples using `/app/data`

Risky:
- string `DATA_DIR="data"` in `backend/app/core/config.py` because it is less explicit than the resolved path logic elsewhere
- duplicate fallback logic across files
- creating directories in multiple modules instead of one shared runtime-path owner

Overall judgment:
- the data/database model is good
- the implementation is not centralized enough yet

## Media Storage Config Review

Confirmed current behavior:

### URL ownership
- `backend/app/core/config.py` defines `MEDIA_URL_PREFIX`, default `/media`

### filesystem ownership
- `backend/app/main.py` derives media filesystem root as `DATA_DIR / "media"`
- `backend/app/services/assets/_storage.py` derives media root as `Path(DATA_DIR).resolve() / "media"`
- asset-specific folders are derived under:
  - `media/assets/<asset_type>/webp`
  - `media/assets/<asset_type>/thumbs`

### asset URL usage
- asset commands build public file paths using `MEDIA_URL_PREFIX`

Confirmed strengths:
- URL prefix and filesystem storage are conceptually separated
- asset subdirectory conventions are clear and predictable
- asset services use a dedicated storage helper rather than ad hoc path joins everywhere

Confirmed problems:
- `main.py` and `_storage.py` both decide what media root means
- the mounted FastAPI route is hard-coded as `app.mount("/media", ...)` in `backend/app/main.py`
- that means `MEDIA_URL_PREFIX` is configurable for generated URLs, but the actual route mount is not tied to that config value

That is important drift:
- if `MEDIA_URL_PREFIX` were changed from `/media`, generated asset URLs could drift from the mounted static route

Safe default:
- `MEDIA_URL_PREFIX=/media` is fine and matches current app mount behavior

Risky behavior:
- configurable `MEDIA_URL_PREFIX` without using it to drive the actual FastAPI mount path
- duplicate media-root computation across files

Overall judgment:
- media storage layout is simple and usable
- media route ownership is only half-centralized
- before broader file/media work, URL prefix and mounted route should come from one source of truth

## Auth And Session Config Review

Confirmed current behavior:

### In `backend/app/services/auth/_config.py`
- `ADMIN_SESSION_TTL_DAYS`
- `ADMIN_SESSION_COOKIE_NAME`
- `ADMIN_SESSION_PEPPER`
- max-age derived from TTL

### In `backend/app/api/endpoints/admin/admin_auth.py`
- `_cookie_secure()` reads `ADMIN_SESSION_COOKIE_SECURE`
- if unset, secure-cookie behavior falls back to `ENV in {prod, production}`
- `_cookie_samesite()` reads `ADMIN_SESSION_COOKIE_SAMESITE`
- login/logout use those values when setting/deleting cookies

Confirmed strengths:
- session TTL is validated instead of silently accepting bad integers
- cookie name and pepper are isolated away from business logic
- production fallback for secure cookies is directionally sensible
- env examples clearly distinguish local/VPS/prod cookie security intent

Confirmed problems:
- cookie settings are split across two files instead of one auth config owner
- auth endpoint code still contains config parsing logic
- `_cookie_samesite()` and `_cookie_secure()` are runtime config functions living inside an endpoint module, which makes them easy to miss
- `ADMIN_SESSION_PEPPER` defaults to empty bytes if missing

Safe defaults:
- `ADMIN_SESSION_COOKIE_NAME=admin_session`
- `ADMIN_SESSION_TTL_DAYS=1` for initial admin sessions
- `ADMIN_SESSION_COOKIE_SAMESITE=lax` for same-origin admin UI

Risky defaults or behaviors:
- empty `ADMIN_SESSION_PEPPER` fallback; this is operationally convenient but weak for production-hardening
- config logic in endpoint code rather than auth config module
- implicit secure-cookie fallback via `ENV` in endpoint code rather than a centralized parsed setting

Practical conclusion:
- auth/session config is close to good shape
- it mainly needs consolidation, not redesign

## Admin Seed Config Review

Confirmed current behavior in `backend/app/utils/scripts/create_admin_user.py`:
- username source priority:
  1. `ADMIN_USERNAME`
  2. first CLI arg
  3. default `admin`
- password source priority:
  1. `ADMIN_PASSWORD`
  2. second CLI arg
  3. default `password`

Confirmed strengths:
- script is self-contained and easy to run
- supports env or CLI input
- re-running updates existing user password rather than failing

Confirmed risks:
- default username `admin` is not ideal but is tolerable in local-only bootstrap
- default password `password` is too risky, even for convenience
- prior `hermes/audits/test_report.md` also showed test drift around admin credentials, so this default leaks into the wider developer/testing story

What I would classify as confirmed risk, not guess:
- a default bootstrap password in code increases the chance that local/VPS environments end up seeded with weak credentials by accident

Small practical cleanup direction:
- keep the script simple
- require explicit password via env or CLI
- keep maybe a default username if desired for local convenience

## Orion Model Config Review

Confirmed current behavior:

### Config definition
In `backend/app/core/config.py`:
- `ORION_MODEL_ENABLED`
- `ORION_MODEL_PROVIDER`
- `ORION_MODEL_NAME`
- `ORION_MODEL_MAX_OUTPUT_TOKENS`
- `ORION_MODEL_TIMEOUT_SECONDS`
- `OPENAI_API_KEY`

### Runtime consumption
In `backend/app/services/orion/model/client.py`:
- all Orion model settings are consumed from `app.core.config`
- no extra direct env reads happen here
- disabled/missing-key/unsupported-provider states return structured safe results rather than exploding immediately

Confirmed strengths:
- Orion config is more centralized than auth config
- Orion runtime code depends on config module, not raw env
- disabled-mode behavior is explicit and safe
- missing key behavior is explicit and safe
- current supported-provider check is clear: only `openai` is implemented

Confirmed limitations:
- provider is configurable in env examples, but implementation only supports `openai`
- `OPENAI_API_KEY` lives in the shared core config module rather than an Orion-specific config namespace
- timeout and output-token defaults are reasonable, but there is no deeper validation layer beyond simple int parsing

Safe defaults:
- `ORION_MODEL_ENABLED=false` in base/local examples
- `ORION_MODEL_TIMEOUT_SECONDS=30`
- `ORION_MODEL_MAX_OUTPUT_TOKENS=1200`

Potentially risky defaults or contracts:
- provider configurability looks broader than implementation reality
- `ORION_MODEL_NAME=gpt-5.4-mini` is fine as a default string, but it is still an external dependency contract that could drift over time

Overall judgment:
- Orion model config is one of the cleanest parts of the backend config story
- only modest cleanup is needed

## Cache Config Review

Confirmed current behavior:

### In `backend/app/core/config.py`
- `CONTENT_CACHE_ENABLED`
- `CONTENT_CACHE_TTL_SECONDS`

### In `backend/app/core/cache.py`
- very small in-memory TTL cache implementation

### Usage scan result
- within the audited backend app code, I found the config values defined, and the cache helper exists, but I did not confirm active feature usage of this cache from the scoped search results.

Confirmed findings:
- the cache implementation itself is lightweight and understandable
- cache config exists centrally
- cache usage/ownership is unclear from the current backend surface

Confirmed concern:
- unused or half-integrated config creates maintenance noise because maintainers cannot tell whether changes are safe or meaningful

This section therefore separates fact from guess:

Confirmed:
- cache settings are defined
- cache helper exists
- active usage was not confirmed in the scoped code search I ran

Guess / caution:
- if the cache is intended for future content reads but is not yet wired in, it may be premature config surface

Practical conclusion:
- either document what content cache is for and where it applies, or keep it out of the way until it is actually used

## Local/VPS/Production Mode Review

Confirmed from env examples and compose files:

### Local
Files:
- `.env.local.example`

Behavior intent:
- `ENV=local`
- `DATA_DIR=backend/data`
- `DB_PATH=backend/data/app.db`
- `DATABASE_URL=` blank, so SQLite fallback should apply
- insecure cookies allowed
- localhost CORS origin expected
- Orion disabled by default

### VPS dev
Files:
- `.env.vps-dev.example`
- `docker-compose.vps-dev.yml`

Behavior intent:
- `ENV=vps-dev`
- data under `/app/data`
- explicit SQLite URL
- backend loads `.env.vps-dev` and `.env.keys`
- insecure cookies allowed for dev HTTP
- Orion enabled by default in example

### Production
Files:
- `.env.prod.example`
- `docker-compose.yml`

Behavior intent:
- `ENV=production`
- data under `/app/data`
- explicit SQLite URL
- secure cookies true
- longer content cache TTL
- Orion enabled by default in example
- backend loads `.env.prod` and `.env.keys` in current compose file

Confirmed strengths:
- mode separation is much clearer than the raw Python config layout
- examples express local vs VPS/prod path differences clearly
- compose files align to `/app/data` volume-backed runtime state

Confirmed remaining problems:
- runtime Python still relies on some localhost fallbacks regardless of mode if env is incomplete, especially in `backend/app/main.py`
- `ENV` still matters for cookie behavior in endpoint code, not a centralized parsed setting
- Python runtime path ownership still does not mirror the clarity of the env examples

Overall judgment:
- mode design is now decent at the example/deployment layer
- mode handling is not fully reflected in centralized Python config yet

## Agent-Friendliness Review

Confirmed positives:
- config surface is still small enough for an agent to inspect quickly
- env example files are mode-specific and readable
- Orion config is centralized enough to understand without tracing many files
- database fallback logic is explicit rather than hidden in a framework

Confirmed negatives:
- agents must read multiple files to answer simple questions like:
  - where is data stored?
  - which env controls cookie security?
  - what path does media use?
  - what is the source of truth for database URL?
- some settings are declared in examples but not fully centralized in runtime Python
- auth and app boot still have raw env parsing in endpoint/startup code
- an empty `backend/app/core/logging.py` suggests either incomplete config structure or a placeholder module without clear ownership

Practical judgment:
- moderately agent-friendly today
- would become much more maintainable if path/auth/CORS settings were centralized without adding heavy abstractions

## Main Risks

Confirmed main risks, highest to lower:

1. Split config ownership
- exact issue: path, media, CORS, and auth settings are parsed in multiple modules
- why it matters: future endpoint/service work will likely repeat the pattern and increase drift

2. `DATA_DIR` / media / DB duplication
- exact issue: `backend/app/core/config.py`, `backend/app/db/session.py`, and `backend/app/main.py` all participate in storage decisions
- why it matters: test isolation, deployment consistency, and file-serving behavior become harder to reason about

3. Auth cookie config split
- exact issue: part in `backend/app/services/auth/_config.py`, part in `backend/app/api/endpoints/admin/admin_auth.py`
- why it matters: maintainers can update one half and miss the other

4. Weak admin seed default password
- exact issue: `create_admin_user.py` falls back to `password`
- why it matters: accidental unsafe seeding on local/VPS environments

5. Configurable media prefix without unified route mount ownership
- exact issue: `MEDIA_URL_PREFIX` config does not clearly drive the actual static route mount path in `backend/app/main.py`
- why it matters: future config change could break generated asset URLs

6. Cache config with unclear live usage
- exact issue: `CONTENT_CACHE_*` exists, but active usage was not confirmed in this audit scope
- why it matters: unused config surface creates confusion during debugging and test design

## Recommended Next 5 Improvements

### 1. Centralize runtime path ownership
- File path
  - `backend/app/core/config.py`
  - `backend/app/db/session.py`
  - `backend/app/main.py`
  - `backend/app/services/assets/_storage.py`
- Current issue
  - `DATA_DIR`, media root, `DB_PATH`, and `DATABASE_URL` fallback are split across multiple files.
- Why it matters
  - This is the most likely place for future drift during endpoint, test, and storage work.
- Suggested improvement
  - Make one shared path/config owner in `backend/app/core/config.py` for resolved runtime paths and database URL derivation, then have `session.py`, `main.py`, and asset storage import those resolved values instead of re-parsing env.
- Risk level: medium

### 2. Consolidate admin cookie/session config into one auth config module
- File path
  - `backend/app/services/auth/_config.py`
  - `backend/app/api/endpoints/admin/admin_auth.py`
- Current issue
  - TTL, cookie name, and pepper live in auth config, but secure/samesite/env fallback logic lives in the endpoint module.
- Why it matters
  - Session behavior is security-sensitive and should be easy to audit in one place.
- Suggested improvement
  - Move secure-cookie and samesite parsing into `backend/app/services/auth/_config.py` so endpoint code only consumes already-parsed settings.
- Risk level: low

### 3. Make media URL prefix and mounted route derive from one source of truth
- File path
  - `backend/app/core/config.py`
  - `backend/app/main.py`
  - `backend/app/services/assets/_storage.py`
- Current issue
  - `MEDIA_URL_PREFIX` config exists, but the mounted static route in `main.py` is hard-coded to `/media`.
- Why it matters
  - A future config change could produce broken media URLs even if storage writes still succeed.
- Suggested improvement
  - Either treat `/media` as fixed and stop pretending it is configurable, or use one shared config value to drive both URL generation and FastAPI mount path.
- Risk level: medium

### 4. Remove dangerous default admin password behavior from the seed script
- File path
  - `backend/app/utils/scripts/create_admin_user.py`
  - `.env.keys.example`
- Current issue
  - The seed script falls back to password `password` when no explicit password is provided.
- Why it matters
  - This is an avoidable safety footgun and it also contributes to test/setup credential drift.
- Suggested improvement
  - Require explicit password input from env or CLI; keep the script simple, but fail fast if password is missing.
- Risk level: low

### 5. Tighten and centralize app-boot config parsing for CORS and mode-sensitive defaults
- File path
  - `backend/app/main.py`
  - `backend/app/core/config.py`
- Current issue
  - `main.py` parses `CORS_ORIGINS` directly and carries localhost fallback behavior at boot time.
- Why it matters
  - The env examples now define cleaner local/VPS/prod mode contracts than the runtime boot code itself.
- Suggested improvement
  - Parse CORS origins in config once, expose a resolved value, and keep localhost fallback only where it is intentionally limited to local development.
- Risk level: medium

## Do Not Change Yet

Confirmed restraint recommendations:

- Do not introduce a large settings framework just to solve this. The config surface is still small enough for simple Python constants/helpers.
- Do not redesign the database strategy as part of this cleanup. The main issue is ownership and consistency, not SQLite itself.
- Do not over-engineer Orion provider abstraction yet. The current explicit “only openai is implemented” behavior is clearer than speculative plugin complexity.
- Do not build a full caching layer yet. First decide whether the current content cache is truly needed and where it will be used.
- Do not mix frontend public env concerns back into backend config cleanup. The backend cleanup should focus on runtime/storage/auth/origin ownership.

## Final Verdict

Confirmed verdict:

The backend core configuration is a decent lightweight foundation, but not yet a clean foundation.

What is good:
- small config surface
- readable env examples
- clear mode intentions
- Orion config is reasonably centralized
- no need for a major framework rewrite

What is not good enough yet:
- runtime config ownership is split
- storage/database/media path logic is duplicated
- auth cookie config is split
- one bootstrap script still has an unsafe default
- cache config presence is clearer than cache usage

Final judgment:
- good enough to keep building on
- should be cleaned before deeper endpoint/test/service work
- best next move is a small centralization pass, not a rewrite
