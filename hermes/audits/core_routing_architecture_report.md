# Core Routing Architecture Audit

## Scope

This audit reviews the current backend/frontend routing architecture, service boundaries, config ownership, request flow, and Orion placement based on the inspected code and prior audit notes. It does not inspect ignored runtime `.env` contents.

Reviewed artifacts included:
- `backend/app/main.py`
- `backend/app/api/routers/admin.py`
- `backend/app/api/routers/public.py`
- `backend/app/api/routers/orion.py`
- `backend/app/api/deps.py`
- `backend/app/core/config.py`
- `backend/app/db/session.py`
- selected backend service modules under `backend/app/services/...`
- `frontend/src/lib/api.ts`
- `frontend/src/lib/ssr.ts`
- `frontend/src/lib/admin/auth.ts`
- `frontend/src/layouts/BaseLayout.astro`
- `frontend/src/features/pages/admin/ssr/index.ts`
- `frontend/src/features/orion/core/pageContext.ts`
- `frontend/src/features/orion/admin/components/OrionAssistant.astro`
- `frontend/src/features/orion/admin/client/assistantClient.ts`
- prior audit docs under `hermes/audits/`

## Executive Summary

The project already has a recognizable three-surface backend split:

1. public API under `/api/public/v1/...`
2. admin API under `/api/admin/v1/...`
3. Orion admin-assistant API under `/api/orion/v1/...`

That split is conceptually sound, but the implementation currently has two major architectural drifts:

- Orion is branded and rendered like a global admin assistant, but only a narrow subset of Orion server routes actually exists today.
- The frontend treats the backend as a single API origin, while the backend internally has several domain-specific service modules; however, route/domain boundaries are not yet consistently reflected in the Orion workflow and page mapping.

The request flow itself is otherwise straightforward:
- Astro SSR and browser code both call `frontend/src/lib/api.ts`
- API base resolution falls back to `/api`
- Caddy or Astro dev proxy is expected to terminate that `/api` path and forward to FastAPI
- FastAPI mounts three router families plus static/media handlers
- service modules own persistence and normalization logic

The cleanest mental model for the codebase is:
- frontend owns page rendering, SSR orchestration, cookie forwarding, and admin UX state
- backend routers own HTTP shape and auth gates
- backend services own domain logic and DB writes
- Orion is not a general agent layer yet; it is a specialized admin workflow for site profile, site settings, and contact-page proposal/apply

## Backend Route Topology

`backend/app/main.py` creates the FastAPI app, mounts CORS middleware, includes all three router families beneath `/api`, and exposes media/static paths.

Current top-level API prefixes:
- `/api/public/v1` via `api_router_public` in `backend/app/api/routers/public.py`
- `/api/admin/v1` via `api_router_admin` in `backend/app/api/routers/admin.py`
- `/api/orion/v1` via `api_router_orion` in `backend/app/api/routers/orion.py`

### Public router surface

`backend/app/api/routers/public.py` includes:
- `/site`
- `/header-nav`
- `/footer`
- `/pages`
- `/site-profile`
- `/assets/images`

This is the anonymous read surface used by public pages and public SSR.

### Admin router surface

`backend/app/api/routers/admin.py` includes:
- `/auth`
- `/site`
- `/header-nav`
- `/footer`
- `/pages`
- `/site-profile`
- `/page-templates`
- `/i18n`
- `/assets/images`

This is the authenticated CRUD/configuration surface.

### Orion router surface

`backend/app/api/routers/orion.py` currently includes only:
- `/site-profile`
- `/site`
- `/pages/contact`

This is narrower than the frontend Orion UX suggests. There are no Orion router modules yet for:
- header navigation
- footer
- assets
- generic page types beyond contact

That is the central product/architecture mismatch today.

## Auth and Request Boundaries

Auth is enforced in backend endpoint modules through `Depends(require_admin)` or `Depends(require_admin_user)` from `backend/app/api/deps.py`.

Important boundary observations:
- public endpoints appear intentionally unauthenticated
- admin endpoints are consistently guarded per endpoint
- Orion endpoints are also consistently guarded with `require_admin`
- SSR admin page loaders forward browser cookies with `forwardCookieHeaders(Astro)` in `frontend/src/lib/ssr.ts`
- admin page guards call `/admin/v1/auth/me` server-side before rendering protected pages

This is a good split: the frontend does not implement auth itself; it forwards cookies and relies on backend truth.

## Service Boundary Map

The backend service layer is relatively well-separated by domain.

### Site settings domain

Read/write ownership:
- router: admin/public/orion site endpoints
- service read/write: `app.services.site.queries` and `app.services.site.commands`
- Orion adapter: `app.services.orion.site.queries` and `app.services.orion.site.commands`

Important architectural trait:
- Orion site services do not directly replace site services; they summarize/propose and then call the canonical site command layer on apply.

That is the right pattern.

### Site profile domain

Read/write ownership:
- router: admin/public/orion site-profile endpoints
- canonical service layer: `app.services.site_profile.*`
- Orion adapter layer: `app.services.orion.site_profile.*`

Important architectural trait:
- `apply_site_profile_proposal()` merges proposal output into the canonical `update_site_profile()` path rather than inventing a separate write path.
- default page generation is coupled to site-profile apply via `ensure_site_profile_default_pages()`.

This means site profile is not just descriptive config; it has side effects on CMS structure.

### CMS pages domain

Read/write ownership:
- router: public/admin pages endpoints
- canonical service layer: `app.services.cms_pages.commands` and `queries`

Important architectural trait:
- public page queries filter to `published`
- admin queries expose full page list
- path normalization and template normalization live in the service/helpers layer rather than the router

That is a healthy boundary.

### Assets domain

Read/write ownership:
- router: public/admin assets endpoints
- canonical service layer: `app.services.assets.commands` and `queries`
- storage helpers under `app.services.assets._storage` and image processors under `app.services.assets.images`

Important architectural trait:
- service layer mixes persistence with file-system write behavior
- public asset reads enforce `published`/visibility rules
- admin asset reads expose non-deleted assets

This domain is more infrastructure-heavy than the page/site domains because writes touch both DB rows and media files.

### Header navigation and footer domains

Read/write ownership:
- routers exist in both public and admin families
- canonical services are domain-specific (`header_nav`, `footer`)
- no Orion backend adapter layer exists for them yet

This is another explicit Orion gap.

## Frontend Request Flow

The frontend API stack is centralized in `frontend/src/lib/api.ts`.

### Base URL resolution

Resolution order:
1. explicit `apiBaseUrl` passed by caller
2. on SSR only, `process.env.API_BASE_URL` or `process.env.API_PROXY_TARGET`
3. `import.meta.env.PUBLIC_API_BASE_URL`
4. fallback to `/api`

Then `normalizeApiBase()` attempts to normalize absolute URLs and ensure `/api` suffix behavior.

This means the frontend is designed around one abstraction:
- all consumers ask for an API base
- the runtime decides whether that base is relative (`/api`) or absolute (`http://backend:8000/api`, `https://domain/api`, etc.)

### SSR behavior

`frontend/src/lib/ssr.ts` turns the resolved base into an SSR-safe absolute URL.

Rules:
- if the resolved base is relative, SSR rewrites it to `Astro.url.origin + relativeBase`
- if empty, SSR falls back to `Astro.url.origin + /api`
- admin SSR forwards `cookie` headers from the incoming request

This is a good SSR pattern because it lets browser and SSR both share the same API client while preserving authenticated requests.

### Admin page protection

`frontend/src/features/pages/admin/ssr/index.ts` calls `getAdminMe()` during SSR and redirects to `/admin/auth` on 401/403.

This keeps admin pages protected before HTML render, which is the correct boundary for an SSR app.

## Orion Placement

Orion is injected globally into admin pages from `frontend/src/layouts/BaseLayout.astro`.

Current behavior:
- if the route starts with `/admin` but not `/admin/auth`, the layout renders `OrionAssistant`
- `getOrionPageContext()` maps pathname families to Orion workflow contexts
- the client stores messages/workflow state per pathname
- workflow domains currently implemented in the client are primarily:
  - `site_profile`
  - `site`
  - `contact_page`

### Critical Orion drift

The frontend Orion page-context table advertises six admin contexts:
- site profile
- site settings
- pages
- header nav
- footer
- assets

But the backend Orion API only supports:
- site profile
- site settings
- contact page

So Orion is currently positioned in the UI as a broad admin copilot, while the server only supports a small subset of those actions.

Practically:
- Step 01 and Step 02 have real backend support
- contact pages have partial Step 03 support
- generic pages are not generally implemented through Orion
- header nav/footer/assets Orion steps are only UX scaffolding today

That mismatch should be called out in product and routing docs because it affects expectations and test coverage.

## Current Request/Domain Flow by Surface

### Public surface

Browser or SSR page request:
- public Astro page loads
- SSR calls frontend feature loaders
- feature loaders call `apiFetch()` with public endpoints
- request goes to `/api/public/v1/...`
- public routers call canonical query services
- service/query layer returns serialized records

This surface is fairly clean.

### Admin surface

Browser or SSR admin request:
- admin Astro page loads
- SSR guard calls `/api/admin/v1/auth/me` with forwarded cookie
- protected admin page calls admin API helpers
- request goes to `/api/admin/v1/...`
- admin routers enforce `require_admin`
- canonical command/query services do all DB work

This surface is also clean.

### Orion surface

Admin page with Orion enabled:
- `BaseLayout` injects assistant on admin pages
- client workflow chooses a domain from pathname
- client step handler calls `/api/orion/v1/...`
- Orion backend summarizes or proposes using Orion-specific service layer
- apply step calls canonical site/site-profile/page command services

Conceptually this is good: Orion is an adapter layer, not a parallel source of truth.

The main problem is incomplete domain coverage.

## Config Ownership

### Backend config ownership

`backend/app/core/config.py` and `backend/app/db/session.py` currently own:
- CORS origin parsing
- media and upload constraints
- `DATA_DIR`
- `DB_PATH`
- SQLite URL selection via env

`backend/app/main.py` then consumes config to construct middleware and mounts.

Important ownership note:
- backend owns storage location truth (`DATA_DIR`, `DB_PATH`, `DATABASE_URL`)
- frontend should not know anything about storage paths

### Frontend config ownership

`frontend/src/lib/api.ts` owns API-origin resolution for both browser and SSR.

Important ownership note:
- frontend should own only “how to reach the backend API”
- backend should own everything about persistence, auth cookie semantics, and storage paths

This division is mostly correct today.

## Main Architectural Confusions

### 1. Orion is presented as broader than it is

UI context map and assistant text imply Orion can guide multiple admin surfaces, but the backend router only implements site-profile, site-settings, and contact-page flows.

Impact:
- confusing UX expectation
- future contributors may assume backend support exists when it does not
- route coverage and product coverage are out of sync

### 2. Route families are clean, but workflow families are not yet complete

HTTP routing has a clean split:
- public
- admin
- orion

But Orion workflow routing by pathname currently overstates implemented backend capabilities.

### 3. Site profile has more side effects than its name suggests

Applying a site-profile proposal can create/ensure default pages. That makes site profile part configuration, part scaffold orchestration.

Impact:
- future route/service docs should describe site profile as a setup/scaffolding domain, not only metadata

### 4. Base layout makes Orion feel global across admin

Because Orion is mounted in the shared admin layout, it appears to be universally available. That is fine only if either:
- unsupported contexts are visually disabled, or
- backend support is completed

Right now neither is fully true.

### 5. Public/admin/orion naming is good, but developer docs should state canonical write paths

The canonical write paths are still the non-Orion service modules. Orion applies through them. That should be documented explicitly to prevent accidental duplication in future work.

## Recommended Architecture Statement

A concise architecture statement for the repo would be:

- Public routes are anonymous read-only APIs for the public website.
- Admin routes are authenticated CRUD/config APIs for direct operator control.
- Orion routes are authenticated assistant workflows that summarize, propose, and then apply changes through the canonical admin service layer.
- Backend service modules are the single source of truth for domain logic and persistence.
- Frontend API helpers are the single source of truth for API-origin resolution and request envelope handling.

## Immediate Safe Clarifications

1. Document that `/api/orion/v1` is an adapter/workflow layer, not a separate data domain.
2. Document which Orion pathname contexts are implemented versus placeholder.
3. Mark header-nav/footer/assets Orion contexts as planned/incomplete unless backend routes are added.
4. Document that site-profile apply may create default CMS pages.
5. Document that admin SSR auth depends on cookie forwarding to `/admin/v1/auth/me`.

## Suggested Next Audits

1. Endpoint inventory audit
   - enumerate all public/admin/orion endpoints with methods, auth, and consumers
2. Orion capability parity audit
   - compare frontend assistant contexts against actual backend endpoints and step handlers
3. Service write-path audit
   - verify all writes funnel through canonical command services and not duplicate logic
4. Admin SSR audit
   - confirm every protected admin page uses the same auth/load pattern

## Bottom Line

The routing architecture is fundamentally sound:
- one frontend API client abstraction
- three backend route families
- canonical service-layer writes
- SSR cookie forwarding for admin auth

The main thing that is not sound yet is feature parity between Orion’s frontend placement and Orion’s backend implementation. The backend is a focused assistant workflow layer; the frontend currently markets it like a full admin copilot. That drift is the most important issue to resolve before adding more complexity.
