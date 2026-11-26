---
kind: reference
domain: none
status: current
---

# Step 07: Export & Deploy Audit

## Executive Summary

Step 07 should be built as a backend-owned export orchestrator that snapshots CMS data and media, asks Astro to build the public site from that snapshot, then shapes the output into a GitHub Pages-ready static repo. Do not start with GitHub automation. Phase 1 should produce a deterministic export/package artifact; Phase 2 can add GitHub sync and deployment automation after the export pipeline is proven.

Product publishing model reference: `orion/workflows/deploy-publish-model.md` defines the durable operating model: one persistent customer-owned GitHub repo per website, CMS database as editable source of truth, customer repo as published-site target.

## Current Architecture

- CMS backend is FastAPI + SQLAlchemy under `backend/app/`.
- Public frontend and admin frontend are Astro under `frontend/src/`.
- Current Astro config is server-rendered in `frontend/astro.config.mjs`:
  - `output: "server"`
  - `@astrojs/node` standalone adapter
- Public pages currently fetch runtime CMS data from backend API:
  - `frontend/src/features/pages/public/api.ts`
  - `frontend/src/features/siteConfig/public/api.ts`
  - `frontend/src/features/headerNav/public/api.ts`
  - `frontend/src/features/footer/public/api.ts`
  - `frontend/src/features/media/public/api.ts`
- Public page route entrypoints:
  - `frontend/src/pages/index.astro`
  - `frontend/src/pages/[...path].astro`
  - `frontend/src/pages/[collection]/[category]/index.astro`
  - `frontend/src/pages/[collection]/[category]/[slug].astro`
- Main public renderer:
  - `frontend/src/features/pages/public/components/CmsPageRenderer.astro`
  - `frontend/src/features/pages/public/registry.ts`
- Active CMS templates:
  - `home`
  - `content`
  - `contact`
  - `media`
- Home, Content, and Contact are now section-based using:
  - `frontend/src/features/pages/sections/`
  - `frontend/src/features/pages/templates/home/sections/`
  - `frontend/src/features/pages/templates/content/sections/`
  - `frontend/src/features/pages/templates/contact/sections/`
- Public page source of truth is currently published rows from:
  - `backend/app/models/cms_pages.py`
  - `backend/app/services/cms_pages/queries.py`
- Public media source of truth is currently published, non-deleted media rows from:
  - `backend/app/models/media.py`
  - `backend/app/services/media/queries.py`
- Media files are served by FastAPI from:
  - `backend/app/core/config.py`
  - `MEDIA_DIR = DATA_DIR / "media"`
  - default URL prefix `/media`
  - mounted in `backend/app/main.py`
- Purpose-based media storage already exists in `backend/app/services/media/_storage.py`:
  - `/media/images/logo/...`
  - `/media/images/home/...`
  - `/media/images/content/...`
  - `/media/images/contact/...`
  - `/media/images/library/...`
  - `/media/images/general/...`
- Admin home currently had Step 01 through Step 06 only before this Step 07 entry-card pass:
  - `backend/app/services/orion/admin_home/steps/registry.py`
  - `frontend/src/pages/admin/index.astro`

## Recommended Export Design

### Where the export engine should live

The export orchestrator should live in the backend, not the public frontend.

Recommended backend module:

```text
backend/app/services/export/
  __init__.py
  snapshot.py        # collect site/profile/config/nav/footer/pages/media
  media.py           # resolve and copy media files
  manifest.py        # write export manifest / route manifest
  builder.py         # invoke frontend static build
  repo.py            # shape generated dist into deploy repo
  preflight.py       # size/path/route/media checks
  types.py           # internal typed payloads if desired
```

Reasons:

- Backend has direct access to the DB session.
- Backend knows the real `DATA_DIR`, `MEDIA_DIR`, and media storage paths.
- Backend can safely create export workspaces under `backend/data/exports/`.
- Backend can perform preflight validation before invoking any frontend build.
- Backend remains the CMS authoring source of truth.

Recommended admin/API layer:

```text
backend/app/api/endpoints/admin/export.py
backend/app/schemas/export.py
```

Recommended frontend static mode support:

```text
frontend/src/features/export/
  data.ts            # read static export snapshot during Astro build
  routes.ts          # derive getStaticPaths inputs from snapshot
```

Alternative considered: pure backend HTML generation with Jinja/string templates. That is not recommended for MVP because it would duplicate existing Astro public rendering and section/template components.

Best MVP design:

- Keep Astro as the renderer.
- Add a static export mode that reads a generated JSON snapshot instead of calling live backend APIs.
- Let the backend orchestrate the full export.

### What data it should read

Snapshot should read the same public data contracts the live public site uses, but directly from backend services/DB:

- Site Profile: `backend/app/services/site_profile/queries.py`
- Site Config: `backend/app/services/site_config/queries.py`
- Header Nav: `backend/app/services/header_nav/queries.py`
- Footer: `backend/app/services/footer/queries.py`
- Published CMS Pages: `backend/app/services/cms_pages/queries.py`, equivalent to `list_public_pages_db`
- Published Media: `backend/app/services/media/queries.py`, equivalent to public media visibility:
  - `is_deleted = false`
  - `status = "published"`
- Media files referenced by:
  - site logo paths
  - section image paths in `page.content`
  - media template gallery items
  - image detail pages
  - any `file_path`, `thumb_path`, or `preview_path` present on exported media rows

The CMS database remains the source of truth during authoring. The export snapshot is a point-in-time deploy artifact, not a new authoring source.

### What it should generate

Phase 1 should generate:

```text
backend/data/exports/<export_id>/
  snapshot/
    site.json
    pages.json
    media.json
    manifest.json
  work/
    public/
      media/...
  dist/
    index.html
    about/index.html
    contact/index.html
    _astro/...
    media/...
    404.html
    .nojekyll
  repo/
    index.html
    about/index.html
    contact/index.html
    _astro/...
    media/...
    404.html
    .nojekyll
    README.md
    export-manifest.json
```

`repo/` is the final GitHub Pages-ready artifact.

## Repo Shape

Recommended static output repo:

```text
/
  index.html
  404.html
  .nojekyll
  README.md
  export-manifest.json

  _astro/
    *.css
    *.js
    *.woff2 or other generated build assets

  media/
    images/
      logo/
        webp/
        thumbs/
      home/
        webp/
        thumbs/
      content/
        webp/
        thumbs/
      contact/
        webp/
        thumbs/
      library/
        webp/
        thumbs/
      general/
        webp/
        thumbs/

  <page-slug>/
    index.html

  <nested>/
    <route>/
      index.html

  <collection>/
    index.html                       # if a CMS media page exists at /collection
    <category>/
      index.html
      <slug>/
        index.html
```

Path rules:

- Preserve CMS public route paths:
  - `/` -> `index.html`
  - `/about` -> `about/index.html`
  - `/work/jewelry/ring-1` -> `work/jewelry/ring-1/index.html`
- Preserve media URL paths exactly:
  - CMS URL `/media/images/library/webp/foo.webp`
  - exported file `media/images/library/webp/foo.webp`
  - HTML still references `/media/images/library/webp/foo.webp`
- Include `.nojekyll` because GitHub Pages can otherwise treat underscored paths like `_astro` specially.
- Include `404.html` even if initially generic.

GitHub Pages note:

- For user/org Pages at a root domain, absolute paths like `/media/...` work.
- For project Pages under `https://owner.github.io/repo/`, absolute root paths break unless Astro `base` is configured.
- MVP should either assume root-domain Pages or add an export setting for `PUBLIC_SITE_BASE_PATH`.
- This assumption must be explicit in Step 07 UI.

## CMS to Static Mapping

### Site Profile

- Exported mainly as metadata/context.
- Not directly rendered much publicly today, but useful in:
  - `export-manifest.json`
  - future target-specific defaults
  - admin export summaries

### Site Config

Source:

- `backend/app/services/site_config/queries.py`
- `frontend/src/features/siteConfig/public/api.ts`
- `frontend/src/layouts/BaseLayout.astro`

Static mapping:

- Snapshot `site_config` once.
- Astro static build reads it from snapshot instead of `/api/public/v1/site-config`.
- Theme CSS variables continue to be computed by `frontend/src/features/siteConfig/core/theme/`.
- Logo paths must be copied into exported `/media/...`.

### Header Nav

Source:

- `backend/app/services/header_nav/queries.py`
- `frontend/src/features/headerNav/public/api.ts`
- `frontend/src/layouts/public/ssr.ts`
- `frontend/src/features/headerNav/public/components/HeaderNav.astro`

Static mapping:

- Snapshot header settings once.
- Nav items should still derive from published CMS pages using `frontend/src/features/pages/public/deriveNavItems.ts`.
- Export should not rely on live `/api/public/v1/header-nav`.

### Pages

Source:

- `backend/app/models/cms_pages.py`
- `backend/app/services/cms_pages/queries.py`
- `frontend/src/pages/index.astro`
- `frontend/src/pages/[...path].astro`
- `frontend/src/features/pages/public/components/CmsPageRenderer.astro`

Static mapping:

- Only `published = true` pages are exported.
- Each page path becomes a static HTML route.
- `home`, `content`, and `contact` templates render through the existing `page.sections.v1` renderer:
  - `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
- `media` template renders through:
  - `frontend/src/features/pages/templates/media/public/template.astro`
- Unknown templates should fail preflight, not silently export broken pages.

### Media

Source:

- `backend/app/models/media.py`
- `backend/app/services/media/queries.py`
- `backend/app/services/media/_storage.py`
- `backend/data/.../media`

Static mapping:

- Export published, non-deleted media needed by the public site.
- Copy primary and derivative files:
  - `file_path`
  - `thumb_path`
  - `preview_path` if used/present
- Preserve path after `/media/`.
- Do not rewrite section JSON paths unless there is a documented base-path export mode.
- Media detail routes currently exist at `frontend/src/pages/[collection]/[category]/[slug].astro`.
- Category index routes currently exist at `frontend/src/pages/[collection]/[category]/index.astro`.
- Those routes are currently `prerender = false`; Step 07 must replace that with static `getStaticPaths` in export mode.

Important current issue:

- Media routes fetch runtime API data and are explicitly non-prerendered today.
- For static export, they must become build-time generated routes based on snapshot media rows.

### Footer

Source:

- `backend/app/services/footer/queries.py`
- `frontend/src/features/footer/public/api.ts`
- `frontend/src/features/footer/public/components/CmsFooter.astro`
- `frontend/src/layouts/BaseLayout.astro`

Static mapping:

- Snapshot once.
- Render into every static page via `BaseLayout`.
- Generated copyright year should be stable for export: use build year or generate at Astro render time during export.
- Do not leave footer dependent on live backend API.

### Dynamic CMS concepts

Static equivalents:

- Published pages -> static routes.
- Draft pages -> excluded from export.
- Page nav settings -> static header/footer nav arrays.
- Site config/theme -> static CSS variables.
- Media DB rows -> copied files + static media route pages.
- Contact form blocks -> static display only for MVP unless a third-party form target is configured.
- Admin routes -> never exported.
- API routes -> never exported.
- Orion/admin assistant -> never exported.

Contact form caveat:

- GitHub Pages cannot handle server-side form submission.
- If contact sections include forms, MVP static export should render them as disabled/static contact info, `mailto:` fallback, or configurable external form action later.
- This is a required product decision before final implementation.

## MVP Admin UI

Recommended route:

```text
frontend/src/pages/admin/export.astro
```

Recommended backend endpoints for the later full MVP:

```text
GET  /api/admin/export/status
POST /api/admin/export/preflight
POST /api/admin/export/build
GET  /api/admin/export/runs
GET  /api/admin/export/runs/{id}
```

For MVP, Step 07 UI should expose:

- Step title: `Step 07: Export & Deploy`
- Current goal copy: “Create a static website artifact from the current published CMS data.”
- Preflight panel:
  - published pages count
  - published media count
  - estimated media size
  - missing media files
  - routes to be generated
  - unsupported dynamic features
  - contact form warning if applicable
  - GitHub Pages size warning
- Export settings:
  - public site URL / canonical origin
  - base path mode: root domain first; GitHub project path later
  - output label/version note
- Actions available now/later in Phase 1:
  - Run preflight
  - Build static export
  - View latest export summary
  - Show server path to generated repo artifact
  - Download zip later if useful
- Actions deferred to Phase 2:
  - connect GitHub account
  - select/create GitHub repo
  - push to GitHub
  - configure Pages
  - GitHub Actions workflow generation
  - Cloudflare Pages target

Admin home should add a new Step 07 card after Footer:

- Backend registry: `backend/app/services/orion/admin_home/steps/registry.py`
- Frontend admin dashboard: `frontend/src/pages/admin/index.astro`

Recommended Step 07 admin copy:

- “Export the published CMS site as static HTML/CSS/JS/media. GitHub automation comes after export is verified.”

## Phase 1 vs Phase 2

### Phase 1: export and package only

Goal: deterministic static artifact, no GitHub automation.

Build:

- backend export service
- export snapshot generation
- frontend static export mode
- static route generation
- media copy
- repo shaper
- preflight checks
- admin Step 07 UI
- export manifest
- local export run history

Success criteria:

- Running export produces a self-contained directory.
- Directory can be served with any static server.
- No generated HTML depends on `/api`.
- No generated HTML depends on the CMS backend.
- Media paths resolve locally inside exported repo.
- Admin/API routes are absent.
- Missing media and unsupported dynamic features fail preflight or warn clearly.

Suggested local verification command once implemented:

```bash
cd /opt/fabermax/repos/cms && make export-static
cd /opt/fabermax/repos/cms/backend/data/exports/<id>/repo && python3 -m http.server 8088
```

Then verify:

- `/`
- a content page
- a contact page
- a media page
- a media category page
- a media detail page
- logo image
- thumbnail image
- direct `/media/...` URL

### Phase 2: GitHub automation and deployment workflow

Goal: push the already-shaped artifact to GitHub.

Add:

- GitHub target settings
- token storage policy
- repo owner/name/branch configuration
- branch/folder publishing mode
- optional GitHub Actions workflow generation
- push/export history
- deploy status display
- failure logs
- rollback/re-export strategy

Recommended order in Phase 2:

1. Manual remote URL + branch push from server.
2. GitHub token integration.
3. Repo creation/selection.
4. GitHub Pages configuration guidance.
5. GitHub Actions workflow only if needed.

Do not let GitHub integration mutate the export architecture. It should only consume `repo/`.

## Risks and Constraints

### GitHub Pages constraints

Known constraints to enforce or warn about:

- static files only
- recommended source repo limit: 1 GB
- published site max: 1 GB
- deploy timeout: 10 minutes
- soft bandwidth limit: 100 GB/month
- supports branch/folder publishing or GitHub Actions

Practical implications:

- Media-heavy sites can exceed limits quickly.
- Export should calculate total repo size before deploy.
- Export should count files and warn on large media.
- Export should avoid checking in backend data, DB files, source files, or admin code.
- Export should include `.nojekyll`.

### Current Astro server-mode blocker

Current `frontend/astro.config.mjs` is server output:

```js
output: "server"
adapter: node({ mode: "standalone" })
```

Static export requires a separate config or conditional config:

- `frontend/astro.config.export.mjs`, or
- env-gated config mode in `astro.config.mjs`

Recommended: separate explicit config first, to reduce accidental impact on dev/admin server.

### Runtime API dependency risk

Current public components fetch from live API during SSR:

- pages
- site config
- header nav
- footer
- media

Static export must replace runtime fetches with snapshot reads in export mode. Otherwise the built site will fail during build, bake wrong URLs, or still depend on the backend.

### Dynamic route risk

These files currently have `export const prerender = false`:

- `frontend/src/pages/[collection]/[category]/index.astro`
- `frontend/src/pages/[collection]/[category]/[slug].astro`

For GitHub Pages, those must become static route generation via `getStaticPaths` in export mode.

### Contact form risk

GitHub Pages cannot process backend form submissions.

- Contact form sections need an MVP static behavior decision.
- Recommended MVP: render contact info and either disable form submission or support a configured external `mailto:`/form action.

### Media/path pitfalls

- Preserve `/media/...` path shape.
- Do not flatten media files.
- Do not regenerate media names during export.
- Copy existing generated webp/thumb files.
- Fail/warn if DB references a media path whose file is missing.
- Keep legacy paths supported if any rows still reference them.

### Base path risk

If publishing to `https://owner.github.io/repo/`, absolute `/media/...` and `/_astro/...` URLs may break.

- MVP should explicitly assume root-domain Pages unless base path support is implemented.
- If base path support is implemented, it must cover Astro `base`, canonical URLs, media URL rewriting, nav links, and detail page links.

### Size and timeout risk

Large image libraries can exceed GitHub Pages limits. Export preflight should calculate:

- total media bytes
- total generated repo bytes after build
- largest files
- missing files
- estimated media count by purpose folder

### Missing assumptions / product decisions

Need decisions before full implementation:

1. Is MVP GitHub Pages assumed to publish at a root domain or project subpath?
2. What should contact forms do on static export?
3. Should draft media referenced by published pages be excluded, warned, or copied?
4. Should export include all published media or only referenced/route-needed media?
   - Recommendation: include all published media for Phase 1 if media detail/category routes are exported.
5. Should the output repo include an export manifest publicly?
   - Recommendation: yes, but avoid secrets/internal paths.

## Implementation Plan

1. Add export domain skeleton in backend.
   - Create `backend/app/services/export/`, `backend/app/schemas/export.py`, and `backend/app/api/endpoints/admin/export.py`.
   - Add API resource names if needed in `backend/app/schemas/api_response.py`.
2. Implement read-only export snapshot.
   - Gather site profile, site config, header nav, footer, published pages, and published media.
   - Use existing service serializers where possible.
   - Write snapshot JSON under `backend/data/exports/<export_id>/snapshot/`.
3. Implement preflight.
   - Validate at least one published page, root page behavior, known templates, media path resolution, GitHub Pages size warnings, route collisions, and contact form static behavior warnings.
4. Add frontend export data provider.
   - Add `frontend/src/features/export/data.ts` and possibly `frontend/src/features/export/staticData.ts`.
   - Read from an env var such as `CMS_EXPORT_SNAPSHOT=/absolute/path/to/snapshot/site.json`.
   - Provide functions equivalent to the existing public API functions.
5. Abstract public data access.
   - Add a thin provider layer so public renderers can use live API mode or static export snapshot mode.
   - First targets: public page, site config, header nav, footer, media APIs, and `frontend/src/layouts/public/ssr.ts`.
6. Add Astro static export config.
   - Recommended file: `frontend/astro.config.export.mjs`.
   - Use static output, remove the Node adapter, keep Tailwind, and accept `site`/`base` from env.
   - Do not disturb dev server config yet.
7. Convert public routes for export.
   - Add export-mode `getStaticPaths` for `frontend/src/pages/[...path].astro`, `frontend/src/pages/[collection]/[category]/index.astro`, and `frontend/src/pages/[collection]/[category]/[slug].astro`.
   - Ensure admin routes and API routes are not exported.
8. Fix `frontend/src/pages/index.astro` for static export.
   - Current file probes backend for CMS home and falls back to hardcoded featured layout.
   - For export, prefer a published `/` CMS page, or fail preflight / render a clear static fallback.
   - Recommendation: preflight should require a published home page for MVP.
9. Implement media copy.
   - Add `backend/app/services/export/media.py`.
   - Convert `/media/...` to `MEDIA_DIR/...` and copy to export public dir preserving relative path.
   - Include site logo, all exported media rows’ file paths, and section-referenced image paths.
10. Implement builder.
    - Add `backend/app/services/export/builder.py`.
    - Run frontend build with explicit env like `CMS_EXPORT_SNAPSHOT`, `CMS_EXPORT_MEDIA_PUBLIC_DIR`, and `PUBLIC_SITE_URL`.
    - Likely command: `cd frontend && npm run build -- --config astro.config.export.mjs`.
11. Implement repo shaper.
    - Add `backend/app/services/export/repo.py`.
    - Copy generated `dist` to `repo`.
    - Add `.nojekyll`, `README.md`, `export-manifest.json`, and `404.html` if needed.
    - Ensure no source files, DB files, `.env`, admin temp uploads, or backend internals are copied.
12. Add Makefile target.
    - Add `make export-static`.
    - It should load repo-local env safely via existing env loading patterns and not print secrets.
13. Add admin Step 07 backend registry entry.
    - Add `backend/app/services/orion/admin_home/steps/deploy.py`.
    - Update `backend/app/services/orion/admin_home/steps/registry.py`.
14. Add admin Step 07 page.
    - Add `frontend/src/pages/admin/export.astro`.
    - Optionally add `frontend/src/features/export/admin/components/ExportPage.astro` later.
    - Use existing admin shell/cards/actions components.
15. Add tests/ad-hoc verification.
    - Backend: snapshot generation, media path resolution, preflight missing-media test.
    - Frontend: build in export mode against a fixture snapshot.
    - Manual: static server over generated repo and inspect that generated HTML has no `/api` dependency.
16. Only after Phase 1 is stable, design Phase 2 GitHub automation.
    - Keep GitHub deploy as a consumer of `repo/`.
    - Do not combine export correctness and GitHub auth in the same implementation pass.

## Files / Modules to Inspect First

Backend export/source-of-truth:

- `backend/app/models/cms_pages.py`
- `backend/app/services/cms_pages/queries.py`
- `backend/app/services/cms_pages/_serializers.py`
- `backend/app/models/media.py`
- `backend/app/services/media/queries.py`
- `backend/app/services/media/_serializers.py`
- `backend/app/services/media/_storage.py`
- `backend/app/core/config.py`
- `backend/app/main.py`
- `backend/app/services/site_config/queries.py`
- `backend/app/services/site_profile/queries.py`
- `backend/app/services/header_nav/queries.py`
- `backend/app/services/footer/queries.py`

Frontend public render/data:

- `frontend/astro.config.mjs`
- `frontend/package.json`
- `frontend/src/pages/index.astro`
- `frontend/src/pages/[...path].astro`
- `frontend/src/pages/[collection]/[category]/index.astro`
- `frontend/src/pages/[collection]/[category]/[slug].astro`
- `frontend/src/layouts/BaseLayout.astro`
- `frontend/src/layouts/public/ssr.ts`
- `frontend/src/lib/api.ts`
- `frontend/src/features/pages/public/api.ts`
- `frontend/src/features/pages/public/components/CmsPageRenderer.astro`
- `frontend/src/features/pages/public/registry.ts`
- `frontend/src/features/pages/public/deriveNavItems.ts`
- `frontend/src/features/siteConfig/public/api.ts`
- `frontend/src/features/headerNav/public/api.ts`
- `frontend/src/features/footer/public/api.ts`
- `frontend/src/features/media/public/api.ts`
- `frontend/src/features/media/images/public/api.ts`
- `frontend/src/features/media/images/public/ssr.ts`

Section/template renderers:

- `frontend/src/features/pages/sections/core/types.ts`
- `frontend/src/features/pages/sections/core/normalize.ts`
- `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
- `frontend/src/features/pages/templates/home/public/template.astro`
- `frontend/src/features/pages/templates/content/public/template.astro`
- `frontend/src/features/pages/templates/contact/public/template.astro`
- `frontend/src/features/pages/templates/media/public/template.astro`

Admin Step 07:

- `frontend/src/pages/admin/index.astro`
- `backend/app/services/orion/admin_home/steps/registry.py`
- `frontend/src/components/admin/layout/PageShell.astro`
- `frontend/src/components/admin/layout/PageHeader.astro`
- `frontend/src/components/admin/cards/Card.astro`
- `frontend/src/components/admin/actions/ActionRow.astro`
- `Makefile`

## Final Recommendation

Build Step 07 around a deterministic `snapshot -> static Astro build -> repo shaper` pipeline. The backend should own orchestration and media copying; Astro should continue to own HTML rendering; GitHub should be treated as a later transport target, not part of the first export implementation.
