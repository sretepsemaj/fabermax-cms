---
kind: reference
domain: none
status: current
---

# Site Tenancy and Schema Standardization Plan

Status: Phases 0 to 7 done, 2026-10-27. Next: going live (see "Before going live"), then Phase 8.

## Goal

Turn the single-site CMS into a product that hosts many customer sites on one
installation, with schemas at a consistent B+/A- standard, then move to
Postgres.

Done means:

- Each customer site is a row in `sites`. All content belongs to exactly one site.
- A user only sees and edits the sites they are a member of. Tests prove it for
  every admin route.
- The platform operator (Aaron) can work on any site and switch between them.
- Wendy Foster Creative is site #1 and keeps working, unchanged, throughout.
- Schema changes are versioned Alembic migrations, not hand-written ALTERs.
- The same code runs on SQLite (dev) and Postgres (production).

Non-goals for this plan: billing, public self-serve signup, custom domains,
the migration-from-other-builders tool. They build on top of this.

## Progress (2026-10-27)

| Phase | State | What it delivered |
| --- | --- | --- |
| 0 Safety net | done | pytest suite with an isolated database per test; `make test` |
| 1 Schema audit | done | 97 findings, `orion/workflows/schema-audit*.md` |
| 2 Alembic | done | migrations replace hand-written ALTERs; pre-Alembic databases are adopted |
| 3 Schema standard | done | strict request schemas, read schemas never reject stored data |
| 4 Sites | done | every content row has a site; per-site media, exports, deploy keys and publish target; Wendy is site 1 |
| 5 Isolation | done | the address picks the site (`<slug>.cms.fabermax.com`); members and operators only; tests prove every admin, Orion and public route, and each domain's data |
| 6 Login and signup | done | one login on the app's address with a handoff to the site's address; site picker; logout ends the whole sign-in; invite-only signup that creates the site; FaberMax is site 2, owned by aaron@fabermax.com |
| 7 Postgres | done locally | see Phase 7 below |

Also done along the way: a site's images are served under the same rules as
its pages, and Orion's runtime log is kept per site
(`logs/runtime/orion/sites/<site id>/`).

Signup stays invite only until billing exists (owner decision, 2026-10-26).

## Before going live

Owner decision: get the local setup working first (done), then secure the
VPS. Open items:

- Web server in front of the app with HTTPS for `cms.fabermax.com` and
  `*.cms.fabermax.com`; wildcard DNS record.
- A production Postgres role with a password and only the rights it needs.
- A real `ADMIN_SESSION_PEPPER` (setting it logs everyone out once),
  secure cookies, `CMS_DEFAULT_SITE=fabermax` so the app's address shows the
  FaberMax landing pages.
- Migrations as a deliberate step after a backup, not on every start: today
  `init_db()` migrates when the backend starts.
- Backend and frontend as system services that restart on reboot.
- Scheduled database backups.

Smaller known gaps:

- A missing page on the default site shows "Not found" but answers 200.
- "Log out of all devices" (logout today ends one sign-in in one browser).
- A screen to build a site from the operator's account; until then
  `admin_access.py create-site` and `create_admin_invite.py --site-name`.
- Two Orion site-profile tests fail since before this plan; Orion was left
  alone on purpose.

The "Current State" section below describes the installation before this
plan started.

## Current State (verified 2026-10-26)

Data in `backend/data/app.db` is one site (Wendy Foster Creative):

| Table | Rows | Shape |
| --- | --- | --- |
| `admin_users` | 2 | `admin`, `aaron@fabermax.com` |
| `admin_sessions` | 9 | hashed tokens, expiry, revocation |
| `admin_invites` | 2 | hashed invite tokens |
| `cms_pages` | 6 | `path` unique across the whole table |
| `media` | 20 | `file_key` unique across the whole table |
| `site_config` | 1 | singleton, fetched with `db.get(SiteConfig, 1)` |
| `site_profiles` | 1 | singleton, `db.get(SiteProfile, 1)` |
| `header_nav` | 1 | singleton, `db.get(HeaderNavSettings, 1)` |
| `footer` | 1 | singleton, `db.get(FooterSettings, 1)` |

Backup: `/opt/fabermax/backups/cms/pre-tenancy-wendy-20261026T150720Z/`.

Findings that shape the plan:

1. **Small query surface.** About 37 query call sites in `backend/app/services`
   and `backend/app/api`. Orion (66 files, ~7.5k lines) never queries the
   database directly; it goes through the domain services. Scoping the
   services therefore scopes Orion.
2. **Singletons by id 1.** `site_config`, `site_profile`, `header_nav` and
   `footer` services all use `db.get(Model, 1)`. Each becomes "the row for
   this `site_id`".
3. **Global uniqueness.** `cms_pages.path` and `media.file_key` are unique
   across all rows. Two sites could not both have `/about`. Uniqueness must
   become per site.
4. **Hard-coded publish target.** `services/export/connection.py:9-11` names
   Wendy's GitHub repo, and one deploy key lives under
   `/opt/fabermax/secrets/ssh`. Every site needs its own target and key.
5. **Global storage paths.** Media lives in `DATA_DIR/media/...` and exports in
   `DATA_DIR/exports/` with one `runs.json`. Both need a per-site root.
6. **No migration system.** `db/init_db.py` runs `create_all()` plus
   SQLite-only `ALTER TABLE ADD COLUMN` helpers.
7. **Export builds from a snapshot.** `build_export_snapshot_db` writes DB rows
   to files and Astro builds from them. Per-site export means snapshotting one
   site's rows.
8. **Signup already requires an invite.** This fits operator-led onboarding.
9. **`core/cache.py` is unused.** Any future use must include `site_id` in the
   key.
10. **Tests are not one command.** API tests are numbered flow scripts against
    a running server (`make test-main`), `tests/services/export` mixes unittest
    and pytest, and pytest is not in `requirements-dev.txt`.

## Schema Standard (draft, to agree before Phase 3)

Current grade: about C+. The problems are inconsistency, not bad design. Each
rule names the current violation it fixes.

### Database models

| # | Rule | Today |
| --- | --- | --- |
| M1 | Table names: plural `snake_case`; per-site singletons end in `_settings`. | `footer`, `header_nav`, `site_config` (singular) next to `cms_pages`, `site_profiles` |
| M2 | Every content table has `site_id` FK, `NOT NULL`, indexed, `ON DELETE CASCADE`. | no `site_id` anywhere |
| M3 | Uniqueness is scoped: `(site_id, path)`, `(site_id, file_key)`, `(site_id, slug)`. Per-site singletons have `UNIQUE(site_id)`. | global `path`, `file_key`; singletons by `id = 1` |
| M4 | One timestamp mixin: `created_at` and `updated_at` as `DateTime(timezone=True)`, set from `app.utils.time.utc_now`. | `TimestampMixin` uses naive `datetime.utcnow` (deprecated); sessions and invites define their own `created_at` with `utc_now` |
| M5 | JSON is stored with the `JSON` column type, never as encoded `Text`. | `media.tags_json`, `materials_json`, `metadata_json` are `Text` holding JSON strings |
| M6 | Structured data that is queried or validated per field gets columns; owner-authored or template-owned content stays JSON, validated by a strict schema. | mostly followed already |
| M7 | One state field per concept. | `site_profiles` has both `status` and `is_active` |
| M8 | Integer primary keys internally. Sites also get a `public_id` (UUID) for URLs, storage folders and export names, so internal ids never leak. | n/a |

### API schemas (Pydantic)

| # | Rule | Today |
| --- | --- | --- |
| S1 | Names: `XRead`, `XCreate`, `XUpdate` (partial), plus `XRequest`/`XResult` for actions. | `MediaItem`, `FooterBase`, about 49 classes with other suffixes |
| S2 | Request schemas use `model_config = ConfigDict(extra="forbid")`. An Orion proposal with a misspelled field must fail loudly, not be silently dropped. | no `extra` setting anywhere, so unknown fields are ignored |
| S3 | API field names drop the `_json` storage suffix. | `CmsPageRead.content` vs `FooterRead.content_json` |
| S4 | Controlled vocabularies are `Literal` types or enums in the schema. | footer and header use `Literal`; media `media_type`, `media_role` and `status` are free `str` |
| S5 | Types match the model: ids are `int`, timestamps are `datetime`. | `MediaItem.id: str`, `deleted_at: str`, `updated_at: str` |
| S6 | No `Model | dict[str, Any]` unions on validated content. | `FooterBase.content_json: FooterContent | dict[str, Any]` bypasses validation |
| S7 | No compatibility mirrors. One field per fact. | site config legacy flat colors, `primary_font`, `brand.site_name_font`, Orion proposal font mirrors (see `hermes/audits/orion/site_config/orion_site_config_reference_audit.md`) |
| S8 | One API version per resource. | `site-config` is on `/admin/v2` and `/public/v2`; everything else is v1 |

## Decisions Needed

Each has a recommendation. Approve or change before the phase that needs it.

| # | Decision | Recommendation |
| --- | --- | --- |
| D1 | User table naming | **Decided:** keep `admin_users`, `admin_sessions`, `admin_invites`. Every account uses the admin dashboard, so the name is accurate. Being an admin user no longer means access to every site; memberships (D2) decide which sites. Add `admin_users.is_platform_operator` for you. |
| D2 | Roles | `site_memberships(site_id, admin_user_id, role)` with `owner`, `editor`. Operator access comes from the user flag, not a membership row. |
| D3 | How an admin request knows its site | **Decided 2026-10-26:** the address. `<slug>.cms.fabermax.com/admin` is that site's dashboard; the `Host` header picks the site and the session user must be a member or the operator. Replaces the earlier `active_site_id` on the session. |
| D4 | How the site pages served by the CMS know their site | **Decided 2026-10-26:** `site_domains(site_id, hostname)` lookup by `Host` header. Every site gets `<slug>.cms.fabermax.com`. A `CMS_DEFAULT_SITE` env setting keeps local dev working when the host matches no site. |
| D9 | Addresses | **Decided 2026-10-26:** `cms.fabermax.com` is the app: FaberMax's landing pages (`/`, `/about`, `/pricing`) plus `/signup` and `/login`. Each site lives at `<slug>.cms.fabermax.com`: its pages at `/`, `/about`, ... exactly as exported, and its dashboard at `/admin`. A customer's real site stays on their own domain through export. `fabermax.com` belongs to the agent system, not the CMS. |
| D10 | Login across addresses | **Decided 2026-10-26:** after `cms.fabermax.com/login` the user lands on their site's `/admin` already logged in. Done with a single-use handoff code that expires within a minute; the site's subdomain exchanges it for a session cookie valid only on that subdomain. No cookie shared across all subdomains. A user with two or more sites picks one from a list first. |
| D11 | Who sees `<slug>.cms.fabermax.com` pages | **Decided 2026-10-26:** only people who use the CMS. Visitors go to the exported site on GitHub Pages or Cloudflare. The CMS-served pages are for the owner to click through from the admin, so they require a login to that site and send `noindex`. |
| D12 | Reserved names | **Decided 2026-10-26:** site slugs `www`, `api`, `admin`, `mail`, `cms`, `app`, `static` are refused; a slug is at most 63 characters (one DNS label). Customer sites are simple page sites, so page paths `/admin`, `/login`, `/signup` and `/api` are refused on every site. |
| D13 | Hosting | **Decided 2026-10-26:** one wildcard DNS record `*.cms.fabermax.com` with a wildcard certificate, so a signup needs no DNS change. Local testing uses `<slug>.localhost:3000`, which browsers resolve to the local machine. Later: a customer's own domain can point at their CMS pages as another `site_domains` row. |
| D5 | Storage layout | `DATA_DIR/sites/<public_id>/media/...` and `DATA_DIR/sites/<public_id>/exports/...` |
| D6 | Publish target and keys | `site_publish_targets(site_id, provider, owner, repo, branch, ...)` row; deploy keys under `/opt/fabermax/secrets/ssh/sites/<public_id>/`. |
| D7 | Test framework | Standardize on pytest and FastAPI `TestClient` with an in-process temporary database. Keep the numbered flow scripts as manual end-to-end checks. Tests mirror `app/` paths. |
| D8 | Boolean naming (`published` vs `is_published`) | Leave as is. Renaming touches the frontend and every content proposal for little gain. |

## Phases

Size: S is about a session, M a few sessions, L a week or more of sessions.
Each phase ends with ruff, pyright and the test suite passing, and its own
commits.

### Phase 0: Safety net (S)

Must come first. Every later phase depends on being able to prove nothing
broke.

1. Add a `CLAUDE.md` for the repo with the modularity and test-mirroring rules.
2. Add `pytest` and `httpx` to `requirements-dev.txt`.
3. Add `backend/tests/conftest.py` with an isolated database fixture (temporary
   SQLite file, schema created, test admin seeded) and a `TestClient`.
4. Add smoke tests for every existing admin and public route: authenticated GET
   returns 200, unauthenticated admin GET returns 401. Generated from
   `app.routes` so new routes are covered automatically.
5. Add `make test` that runs pytest from `backend/`.

Exit: `make test` passes against a fresh database without a running server.

### Phase 1: Schema audit (S, read-only)

1. Move the standard above into `orion/workflows/schema-standard.md` once
   agreed.
2. Grade every model and schema file against it. Output a table: file, rule
   violated, fix, risk, and which frontend or Orion code reads the field.
3. Order the fixes into Phase 3 batches by domain.

Exit: an audit table with every violation listed and assigned to a batch.

### Phase 2: Alembic baseline (S)

1. Add Alembic with `render_as_batch=True` (needed for SQLite ALTERs).
2. Generate a baseline revision equal to the current schema, verified by
   diffing against `app.db`.
3. Stamp existing databases (dev, test, Wendy's) at the baseline.
4. Replace `create_all()` and the `_sqlite_*` helpers in `db/init_db.py` with
   `alembic upgrade head`.
5. The test fixture runs migrations, not `create_all()`, so tests exercise the
   real migration path.

Exit: a fresh database and Wendy's database both reach `head` with identical
schemas.

### Phase 3: Schema standardization (M, partly parallel)

One migration plus code change per batch. Batches come from the Phase 1 audit;
expected:

- **3a Shared:** timestamp mixin (M4), strict request schemas (S2), naming
  pass (S1). Do first, alone; it touches every domain.
- **3b Media:** Text JSON to JSON (M5), `Literal` vocabularies (S4), schema
  types (S5).
- **3c Site config:** remove legacy mirrors (S7), unify on one API version (S8).
- **3d Header, footer:** table renames (M1), remove the dict union (S6),
  `content` naming (S3).
- **3e Site profile:** single state field (M7).

3b to 3e touch separate domain folders and can run in parallel after 3a.

Exit: audit table fully resolved; Wendy's site renders and exports identically
(compare the export output before and after).

### Phase 4: Sites and membership (M, sequential)

1. Migration: `sites`, `site_memberships`, `site_domains`,
   `site_publish_targets`; add `admin_users.is_platform_operator` (D1).
2. Data migration: create site #1 "Wendy Foster Creative"; set `site_id = 1`
   on every content row; then make `site_id` `NOT NULL` and switch uniqueness
   to per site (M2, M3).
3. Move the constants from `services/export/connection.py` into site #1's
   `site_publish_targets` row. Move the deploy key to the per-site path (D6).
4. Mark `aaron@fabermax.com` as platform operator. Deactivate the bootstrap
   `admin` account (user #1) once the operator login is confirmed working.
   Wendy's own login, when created, gets an `owner` membership on site #1;
   user ids do not need to match site ids.
5. Move media and exports into the per-site storage layout (D5), and update
   stored `file_path` values in the same migration.

Exit: Wendy's site works exactly as before, now owned by site #1.

### Phase 5: Request scoping and isolation (L, core sequential then parallel)

Core, done first by one agent:

1. `SiteContext(site_id, user, role)` and a `require_site_context` dependency
   that resolves the site from the `Host` header (D3) and checks membership or
   operator status. A non-member gets the same 404 as an unknown site.
2. A public dependency `resolve_public_site` that uses `site_domains` and the
   default-site fallback (D4). Site pages require a login to that site and
   send `noindex` (D11).
3. Every site gets its `<slug>.cms.fabermax.com` row in `site_domains`
   (configurable base domain; `<slug>.localhost` in local dev), and slugs and
   page paths follow the reserved names (D12).
4. The isolation test harness: a two-site fixture, plus a route-enumeration
   test that fails if any admin or Orion route is missing
   `require_site_context`.

Then per domain, in parallel (separate folders, separate worktrees):

- `cms_pages`, `media`, `header_nav`, `footer`, `site_config`,
  `site_profile`: every service function takes `site_id`; `db.get(X, 1)` is
  replaced by a lookup by `site_id`; endpoints pass the context through.
- `export`: per-site snapshot, workspace, `runs.json` and publish target.
- `orion`: plumb `SiteContext` through to the services it calls.

Each domain adds tests: user of site A gets 404 for site B's resources on
read, update and delete, and site A's lists never include site B's rows.

Exit: the route-enumeration test passes; isolation tests pass for every
domain; Wendy's site still renders and exports identically.

### Phase 6: Signup and admin UI (M)

1. An invite can create a new site; accepting it creates the user, the site
   and an `owner` membership.
2. A new site is seeded with default header, footer, site config and site
   profile rows.
3. Login at `cms.fabermax.com/login` with the handoff to the site's `/admin`
   (D10); a site picker for users with two or more sites; operators can open
   any site.
4. Endpoints for an operator to list and create sites.
5. Create site #2 "FaberMax", owned by `aaron@fabermax.com`, for the landing
   pages at `cms.fabermax.com` (`/`, `/about`, `/pricing`, with a sign-up
   button). It is built in the CMS like any customer site; `/signup` and
   `/login` on that address are app pages, not site pages.

Exit: site #1 (Wendy) and site #2 (FaberMax) run side by side and cannot see
each other's data; a test customer signs up at `cms.fabermax.com/signup`,
lands on their own `<slug>.cms.fabermax.com/admin`, builds a page and sees
only their own site; you can open all of them.

### Phase 7: Postgres (M)

Only after Phases 3 to 6 pass.

1. Add a Postgres service to the compose files and a `psycopg` dependency.
2. Run the test suite against Postgres as well as SQLite.
3. A one-time copy script from SQLite to Postgres, verified by row counts and
   an export comparison of Wendy's site.
4. Remove the SQLite-only code paths that are no longer needed.

Exit: production runs on Postgres; SQLite remains for local dev and tests.

Outcome (2026-10-27): Postgres 16 runs on the VPS, reached over the local
socket by the `aaron` role. Local development uses `fabermax_cms` (set in
`.env.local`); `make test-postgres` runs the whole suite on
`fabermax_cms_test`. `copy_to_postgres.py` copied Wendy's database (69 rows)
after a dry run; all 19 data endpoints and the export preflight matched
SQLite. No compose service: Docker is not installed. `backend/data/app.db`
is kept, frozen, as the pre-Postgres copy. The tests of data migrations
0003, 0004 and 0007 run on SQLite only, since those never run on Postgres
with data; every later migration must pass on both. Step 4 is not done: the SQLite paths stay
for tests and local fallback.

### Phase 8: Customizable section templates (L)

Only after Phase 5, because every override belongs to a site.

Goal: page sections such as about, contact and content ship with default
layouts, and each site can have the AI rewrite a section's layout to match
what the owner describes. The owner keeps editing the words and images in the
admin; undo is always one click.

Scope:

- **Customizable:** page sections in `page.sections.v1`, for example about,
  contact, content, hero.
- **Stays standard:** header, footer, site shell and base layout. These remain
  structured settings, customized through their JSON fields only.
- **Stays standard:** media templates and the media pages.

Model:

1. **Default templates live in code.** Each section type has a default layout
   with named slots bound to its JSON content, for example `{{headline}}`,
   `{{body}}`, `{{image}}`. Improving a default reaches every site that has not
   overridden it.
2. **Overrides are per site.** A `section_template_overrides` table holds
   `site_id`, `section_type`, `layout`, the override markup, and who or what
   created it. With no override, the default is used.
3. **Content stays JSON.** The AI changes the layout, not the content. The
   owner can still change text and images in the admin, and switching back to
   the default keeps the content.
4. **Slots are escaped.** Slot values are inserted as escaped text, or as
   validated URLs for links and images. A slot can never inject markup.
5. **Markup is sanitized on save** with an allowlist, using `nh3`: structural
   and text tags, `img`, `a`, `figure`, lists. Removed: `script`, `iframe`,
   `style`, `on*` attributes, `javascript:` URLs. Enforced in the backend, so
   it holds whatever the AI sends.
6. **Theme-aware styling only.** Overrides may use theme variables such as
   `var(--site-...)` and an approved class list. Theme changes still apply.
7. **Versioned with undo.** Every save keeps the previous version in
   `section_template_override_versions`. Actions: undo to the previous
   version, restore any version, reset to default.
8. **No preview mode.** The pages the CMS serves are the site, exactly as
   it will be exported. The admin header links to them and the owner returns
   with the browser back button. Because those pages share the admin's
   address and login cookie, the save-time sanitizer is the required
   protection: no script may reach the database. Later, with real customer
   domains, site pages can be served from a separate address so the admin
   cookie is never sent there. The flow for the owner does not change.
9. **What the CMS shows is what gets exported.** Site pages served by the CMS
   and the static export render overrides through the same renderer, and
   tests compare the two.

Prerequisite from Phase 3: strict per-section-type validation of section
content, replacing the templates that accept any JSON today.

Steps:

1. Slot contract: for each section type, list its slots and their kinds:
   text, rich text, url, image, list.
2. Default templates rewritten as slot templates, rendering identically to
   today. Verify by comparing Wendy's export before and after.
3. Override table, version table, sanitizer, and admin and Orion endpoints:
   propose, apply, undo, restore, reset.
4. Renderer support in Astro for overrides, used by the site pages served
   by the CMS and by the static export.
5. Orion workflow: the owner describes the change, Orion proposes an
   override, the owner approves it as with existing content proposals, then
   views the real page and uses undo if they do not like it.

Exit: on a test site, Orion rewrites the about section's layout from a plain
description; the owner edits its text in the admin; undo restores the
previous layout; reset returns to the default; a `<script>` in an override is
removed on save; Wendy's site is unchanged.

## Parallel Work Map

| Phase | Mode | Why |
| --- | --- | --- |
| 0, 2, 3a, 4, 5 core | one agent, in order | shared files or data migrations; parallel edits would conflict |
| 1 | parallel read-only audit per domain | no writes |
| 3b to 3e | parallel, one worktree per domain | separate domain folders |
| 5 domains | parallel, one worktree per domain | separate folders, shared core already merged |
| any | parallel reviewer agent | read-only check against `CLAUDE.md` and the schema standard |

## Risks

| Risk | Mitigation |
| --- | --- |
| A missed `site_id` filter shows one customer another's data | Service functions require `site_id` as a parameter; route-enumeration test; isolation tests per domain |
| A SQLite ALTER fails on constraint changes | Alembic batch mode; run every migration against a copy of Wendy's database first |
| Media files moved but paths not updated, or the reverse | Same migration moves files and updates rows; verified by export comparison; backup restore path documented |
| Renames break the frontend or stored content proposals | Phase 1 audit lists every reader of each field; frontend changes ship in the same batch |
| Orion silently drops fields once schemas are strict | That is the point of S2, but run every content proposal in `content-proposals/` through the new schemas in Phase 3a |
| A login on one site's address works on another site's address | Session cookies are host-only, never set for `.cms.fabermax.com`; the handoff code is single-use, short-lived and bound to one site; tests cover a cookie replayed on a second site |
| Future cache use leaks across sites | `CLAUDE.md` rule: cache keys include `site_id` |
| AI-written section markup carries scripts that act as the logged-in owner | Backend allowlist sanitizer on save; escaped slots; later, a separate address for site pages |
| Overridden sites drift from improved defaults | Overrides are per section, not per page; reset to default is always available |

## Rollback

Each phase is its own set of commits and Alembic revisions. Before every phase
that migrates data (2, 3, 4, 7), take a backup like the pre-tenancy one. To
roll back: `alembic downgrade` to the previous revision, or restore the backup
folder into `backend/data/`.
