# Backend API Contract Tests

These tests are HTTP contract scripts for the FastAPI backend. They are not a
full CI suite yet. Their job is to prove that each endpoint returns a stable
shape that humans, frontend code, and future agents can rely on.

Every covered endpoint should make these basics predictable:

- top-level `ok/data/meta/error`
- stable `meta.resource`
- stable `meta.action`
- predictable success payload keys
- predictable error envelopes

## Test Backend

Use two separate backend lanes:

| Lane | Command | Port | Data |
| --- | --- | --- | --- |
| Local development | `make main` | `4000` | `.env.local` and `.env.keys` |
| Isolated tests | `make test-main` | `4010` | `backend/data/test/test.db` |

The test scripts default to `http://localhost:4010` through
`tests.api._helpers.get_base_url()`. This keeps contract tests away from the
normal local development database unless `BASE` is explicitly set.

From the repo root:

```bash
make test-main
```

This resets the test DB, clears test media, seeds `admin / test-password`, and
starts Uvicorn on `http://localhost:4010`.

## Coverage Map

| Domain | Admin Flow | Public Flow | Resource(s) | Notes |
| --- | --- | --- | --- | --- |
| Auth | `admin_auth_flow` | none | `admin.auth` | login cookie, me, logout, unauthorized |
| Site config | `site_config_flow` | included | `admin.site_config`, `public.site_config` | singleton update, public reflect, restore |
| Header nav | `header_nav_flow` | included | `admin.header_nav`, `public.header_nav` | singleton update, public reflect, restore |
| Footer | `footer_flow` | included | `admin.footer`, `public.footer` | singleton update, public reflect, restore |
| CMS pages | `cms_pages_flow` | included | `admin.pages`, `public.pages` | create, read, patch, visibility, delete |
| CMS templates | `cms_templates_flow` | none | `admin.page_templates` | read-only list/get contract |
| Media | `media_flow` | included | `admin.media`, `public.media | upload, publish, media cleanup, delete |

## Known Gaps

This baseline covers the standardized domain folders listed above. Admin
`site_profile`, admin `i18n`, and Orion workflows should get their own design
pass before being treated as covered by this contract suite.

Run a flow from `backend/`:

```bash
python3 -m tests.api.admin.admin_auth.admin_auth_flow
python3 -m tests.api.admin.site_config.site_config_flow
python3 -m tests.api.admin.header_nav.header_nav_flow
python3 -m tests.api.admin.footer.footer_flow
python3 -m tests.api.admin.cms_pages.cms_pages_flow
python3 -m tests.api.admin.cms_templates.cms_templates_flow
python3 -m tests.api.admin.media.media_flow
```

## Domain READMEs

Each admin domain folder has a `README.md` that explains:

- what the domain proves
- which endpoints are covered
- which response shape matters
- which numbered scripts run in order
- whether a state file is used
- whether the flow mutates the test DB or filesystem

Read the domain README before changing a test. The README is the briefing for
future agents and maintainers.

## Standard Layout

Use this structure when adding or revising a domain:

```text
backend/tests/api/admin/<domain>/
  00_<method>_<operation>.py
  01_<method>_<operation>.py
  <domain>_flow.py
  <domain>_state.py
  <domain>_contract.py
  README.md

backend/tests/api/public/<domain>/
  test_<operation>.py
  <domain>_public_flow.py
  contract.py
```

Not every domain needs every file. Read-only domains may only have list/get
scripts. Singleton domains usually get original state, update, verify public
reflection, and restore.

## State Files

Some flows write temporary state files so later scripts can use IDs, file keys,
or session cookies created by earlier scripts.

State files are ignored by Git and should be removed by successful flows:

```text
backend/tests/api/admin/admin_auth/.admin_auth_state.json
backend/tests/api/admin/media/.media_state.json
backend/tests/api/admin/cms_pages/.cms_pages_state.json
backend/tests/api/admin/footer/.footer_state.json
backend/tests/api/admin/header_nav/.header_nav_state.json
backend/tests/api/admin/site_config/.site_config_state.json
```

If a flow crashes, deleting the state file and rerunning from the first step is
usually the simplest recovery path.

## Important Rules

- Do not run destructive endpoint tests against production.
- Prefer `make test-main` before running backend API tests.
- Keep tests small enough to run one endpoint at a time.
- Keep flows as importers of endpoint scripts, not duplicate logic.
- Use admin endpoint tests to create the state that public endpoint tests read.
- Clean up test-created records and generated media at the end of each flow.

## Manual Test DB Prep

`backend/tests/scripts/prepare_test_db.py` creates and seeds the test DB. It does
not start the backend.

Usually use:

```bash
make test-main
```

Only run the prepare script directly when debugging:

```bash
cd backend
python3 tests/scripts/prepare_test_db.py --reset
```

If you run the prepare script by itself, the backend will not use that DB unless
Uvicorn is started with matching `DATA_DIR`, `DB_PATH`, and `DATABASE_URL`.

## CP4: Minimal Writing Page

The proposed request body is `content-proposals/cp4/writing.create.json` at the
repository root. It uses the existing Content template and a single centered
Content Hero: a Writing heading and a short placeholder message. No samples,
biography, images, special template, or site synchronization service is needed.
The CMS database remains authoritative; this file is an unapplied proposal, not
an alternative content source consumed by the public frontend.

The payload creates a **draft**, with navigation enabled for eventual publication.
Its blank navigation order sorts after explicitly ordered pages. Contact access
uses the existing Contact navigation item. Before any separately approved customer
application, confirm `/writing` is unused and the actual Contact destination is
published and present in navigation. Do not silently overwrite an existing page.
Future edits belong in the CMS page editor (Content Hero headline/body fields).

Run the module from `backend/` with the application requirements installed in an
isolated Python environment, and Node/npm available:

```bash
python -B -m tests.services.export.test_cp4_writing
# Optionally retain a synthetic preview in a NEW directory outside the checkout:
python -B -m tests.services.export.test_cp4_writing --preview-dir /tmp/cms-cp4-preview
```

This module does not use pytest or the live API-flow server. It excludes inherited
configuration, uses temporary database/media/key paths, and calls the real page
routers in-process with test-only authentication overrides. It proves draft
exclusion and editing, then publishes **only the disposable staging record** via
the normal update API. Existing staging content/media must remain unchanged.
Frontend dependencies are installed with `npm ci` in a disposable source copy;
static builds reject API fetches. Root, `/portfolio`, and `/writing` deployment
bases exercise routes, navigation, canonical/assets, the text-only hero, and
unchanged image-bearing layouts. CP2's shared offline audit checks every discovered
reference without inserting its visible asset-probe fixture into this preview.

The optional retained directory contains a synthetic site, not Wendy's existing
website. To review it locally (root-base output):

```bash
python3 -m http.server 8080 --bind 127.0.0.1 --directory /tmp/cms-cp4-preview
# Open http://127.0.0.1:8080/writing/
```

The exported canonical URLs retain the selected public destination; serving the
files locally does not publish there. Automated HTML checks are not browser or
visual approval. Customer-content application and deployment remain separate,
explicitly authorized steps. The proposal is never automatically applied to a
customer database by this module.

## CP5: Homepage Statement and Quiet Links

`content-proposals/cp5/home.update.json` is an **unapplied**, content-only request
body for `PATCH /api/admin/v1/pages/{id}`. Resolve the Home page by `/`; do not
assume a database ID. The proposal prepends the approved quotation, attribution,
and two paragraphs before the two existing image-bearing heroes. Their IDs,
content, and image references are retained. Art points to the existing `/gallery`
route, not a new `/art` page; Writing points to CP4's `/writing` destination.

The opt-in Home hero layout `hero.statement` adds an italic quotation, attribution,
two independently editable paragraphs, and text-style actions. Ordinary hero
layouts and default action presentation remain unchanged. In the CMS editor,
choose Home Hero → Statement. Its four text fields preserve punctuation and
whitespace; switching layouts keeps both sets of fields available. Site-specific
wording lives only in CMS content/proposals, not application defaults or renderers.

**Important:** the page API replaces the entire `content` object. Before applying
this proposal, compare the current Home content with the proposal minus its first
statement section. Stop if they differ, including if the statement already exists;
do not overwrite newer edits. Re-review/regenerate the proposal as needed. For a
combined review preview, create CP4's Writing draft and publish it only in the
isolated staging copy before applying CP5. Original customer content remains
unchanged until separately authorized. About's statement and portrait are not part
of either update.

From `backend/`, with application Python dependencies installed and Node/npm ready:

```bash
python -B -m tests.services.export.test_cp5_home_statement
```

The module uses CP4's private in-process page API and CP2's offline export audit.
It generates synthetic pixels for the proposal's existing image paths; it does
not read the customer database or media. It installs frontend packages using
`npm ci` in a temporary copy and **jsdom@26.1.0 only in a separate temporary test
directory** (`--ignore-scripts`, no project dependency/lockfile changes). The
Astro-rendered section editor is tested with its real client code in that DOM:
initial serialization, edits, layout switches, and newly added statement sections.
This is DOM-level coverage, not a browser or visual approval claim. No pytest is
required.

Checks cover exact approved text and paragraph structure, italic quotation,
text-style Art/Writing links, legacy hero/editor compatibility, unchanged About
markup/styles (normalizing generated Astro scope/asset identities), and root,
`/portfolio`, `/gallery`, and `/writing` deployment bases. Existing page records,
media, and other snapshot data must remain unchanged except the proposed Home
update and newly staged Writing page. Admin-editor fixtures are temporary and
excluded from the output audit; they must never be included in customer previews.

The test runner does not start servers, apply customer updates, or deploy. A
real-content-copy preview is a separate local review artifact, not a live CMS
editor. Final typography, spacing, and wider site design remain CP6 work.

## CP6: Public Editorial Polish

This package changes public presentation plus the explicitly requested homepage
link/image revision following the first visual review. Proposed
site-specific settings remain unapplied in `content-proposals/cp6/`:

- `site-theme.patch.json`: `PATCH /api/admin/v1/site-config`, existing theme fields
  only (matching Georgia page/brand/navigation type, neutral colors, widths,
  and radii). Identity, logo, and SEO values are retained by the existing API.
- `header.update.json`: a **full** `PUT /api/admin/v1/header-nav` settings body.
  Compare with current header settings before application; this is not a partial
  patch and must not silently replace newer choices.

- `home.update.json`: content-only `PATCH /api/admin/v1/pages/{home_id}` after
  CP5. This is a full content replacement, guarded against anything other than the
  exact CP5 baseline. It removes the statement's small action links and clears the
  two supporting images, retaining section IDs/order and exact statement/headline
  wording. The two headings link to `/gallery` and `/writing`. Do not reapply over
  newer edits. CP5's original proposal remains unchanged as the preceding baseline.

Preview settings are applied only after staging CP4/CP5 and this authorized home
revision. Other page records, About text/portrait, Series links, Contact details,
and all media records/files remain unchanged. Removing homepage image references
is not deletion of their media files. Sparse Contact content remains unchanged.
The reusable opt-in `hero.link` layout uses existing Headline and Primary action
target controls; no new section type or hidden renderer-only fields are introduced.
Images and secondary actions are not displayed in that layout, but remain editable
and survive layout switches. Missing targets render plain headings, not dead links.

Public sizing/spacing/reading styles are scoped under `data-site-surface="public"`
in `frontend/src/styles/public.css`; the admin surface retains the component
fallbacks and protected admin tokens. Existing CMS theme inheritance still applies
as before. The public mobile menu is separate from the old admin-header menu;
it uses native details/summary, an independent home link, keyboard activation,
and Escape-to-close. The layout owns the single main landmark and skip target.

Gallery and category routes reuse the same ImageGrid. Images use their full file
rather than potentially cropped thumbnail derivatives, fitting within balanced
image areas without stretching or cropping. Captions/prices remain controlled by
the existing gallery settings. Natural Series thumbnails also fit without cropping;
explicit square/wide thumbnail choices are retained. Detail pages retain orientation
presets and route/Back-link logic. Known legacy web fonts load only when selected;
the proposed web-safe font stacks require no third-party font requests.

From `backend/`, using isolated application dependencies and Node/npm:

```bash
python -B -m tests.services.export.test_cp6_editorial
```

That performs synthetic API/export, content-preservation, theme contrast, font
selection and linked-heading checks, including real editor DOM round-trips using
**jsdom@26.1.0 in a temporary directory**. Test-only editor routes are removed before
public export audits and browser checks. Browser validation is **not** implied unless explicitly enabled.
Install Playwright 1.58.2 and its Chromium headless shell in disposable directories,
not the application's frontend dependency tree (no project lockfile changes):

```bash
npm install --prefix /tmp/cp6-browser-tools --no-save --package-lock=false --ignore-scripts playwright@1.58.2
PLAYWRIGHT_BROWSERS_PATH=/tmp/cp6-browser-cache node /tmp/cp6-browser-tools/node_modules/playwright/cli.js install chromium --only-shell
python -B -m tests.services.export.test_cp6_editorial --browser-tools /tmp/cp6-browser-tools --browser-cache /tmp/cp6-browser-cache --reports /tmp/cp6-browser-reports
```

Browser checks cover every generated index page at 320, 375, 768, 1024, and 1440px,
200% text enlargement, matching header/footer/body fonts, both homepage link
navigations, image aspect ratios, mobile touch targets, keyboard menu
activation/Escape, skip navigation, visible link focus, local resources and public
CSS isolation from the admin surface. Screenshots are retained at 375 and 1440px.
An ephemeral **127.0.0.1-only** server is closed in `finally`; no persistent preview
server or public deployment is started. External browser requests are blocked.
Tests use reduced motion; this is Chromium coverage, not certification across all
browsers/devices or assistive technologies. Final visual approval remains human.

### GitHub export wording

The admin action is labelled **Export to GitHub**, not Deploy. It still calls
`POST /api/admin/v1/export/publish` and retains the existing result status values
for API compatibility. Build first: this action pushes the latest built export;
it does not rebuild changed CMS content, change Pages settings, or verify the live
site. Push success and unchanged results explicitly direct users to check GitHub
Pages deployment status. Dashboard, English/German labels, and Orion step guidance
use the same distinction.

`python -B -m tests.services.export.test_publish_endpoint` checks endpoint contracts,
messages and translations with all Git operations mocked. CP2's module runner also
executes the actual admin client script against DOM/fetch doubles for published,
unchanged, blocked and failed responses, verifying the existing request contract
and progress/result wording. Neither check exports to a real GitHub repository.
