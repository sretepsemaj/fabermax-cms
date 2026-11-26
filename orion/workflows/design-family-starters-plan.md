---
kind: reference
domain: none
status: current
---

# Coordinated design families and the first roofing starter

Update: the subsequently approved brand-led homepage has been extracted as
**Blueprint v1**, with a reusable one-page recipe and neutral reuse proof.
See [blueprint-family.md](blueprint-family.md). Earlier prototype milestones
below remain as the implementation history, not the latest visual direction.

Status: foundation and first fictional demo implemented on
`feat/coordinated-design-starters`; not publicly deployed. Opt-in shell
layouts, coordinated families and roofing recipes now have a seven-page
local example with original copy/assets and rendered SEO/browser checks.
Disposable fixture deletion/recreation is tested. Human design approval and
real-business integration remain. See [the demo and viewing instructions](roofing-demo.md).
This is not a migration or clone of Rocky Mountain Roofing.

Related: [template library](template-library.md),
[design architecture](design-architecture.md),
[existing starters](templates-plan.md),
[public-source baseline](rocky-mountain-roofing-audit.md).

## Goal

Save a complete coordinated website design: header, footer, body section
looks, page arrangements and theme. Reuse it with another business's own
content without rebuilding the design or carrying over customer data.

Understand business needs; do not copy the source site's creative work.
The roofing audit supplies requirements (services, service areas, projects,
articles, enquiries), not branding, prose, photos, metadata or testimonials.
Use original sample writing, fictional identity and owned/licensed assets.
Mark the result clearly as a demonstration, not a real contractor.

## Starting point (before this implementation)

- `backend/app/cms/starters/starter.py`: recipes reference section layouts
  and variants. `SiteStarter` holds pages and a style guide only; no header,
  footer or theme bundle. Its key currently doubles as the business type.
- `backend/app/services/site_starters/apply.py`: plans/creates unpublished
  pages, keeps existing pages by default, optionally replaces their sections,
  and fills an empty style guide. Samples can use the target site's media.
- `frontend/src/layouts/BaseLayout.astro`: already composes HeaderNav,
  page body and CmsFooter with shared theme variables. Keep this separation.
- Header: four actual desktop layout components; mobile navigation is shared.
- Footer: four preset names are accepted/stored, but `CmsFooter.astro` and
  its `styles.ts` do not read `layout_preset`. The selector alone therefore
  does not change the public arrangement. Other footer settings do work.
- `backend/app/schemas/site_config.py`: already supports header/footer/page
  colours, fonts, widths, corner radii, spacing, contrast and motion.
- Header/footer domain commands commit independently. Applying a complete
  bundle needs deliberate transaction handling, not a series of calls that
  can leave half a design saved.
- `BaseLayout.astro` emits titles, descriptions, canonicals and basic social
  tags. This is not yet proof of complete per-page SEO or preview privacy.

## The saved combination

Keep four concepts, each with one concern:

| Concept | Owns | Does not own |
|---|---|---|
| Section template + look | Reusable markup, slots and presentation | Customer text/images |
| Page recipe | Ordered references to sections/looks and page purpose | Copies of template code |
| Design family | Coordinated theme, header/footer presentation and compatible looks | Contact details, logo, SEO copy |
| Business starter | Page/navigation recipes, chosen family, content/SEO guidance | A customer-site backup |

Proposed implementation:

- Code-owned, reviewed family definitions under `backend/app/cms/design_families/`,
  one module per family with a small typed contract/registry.
- Extend the existing starter contract with a family reference; preserve the
  current maker starter's behaviour when no family is specified.
- Separate a starter's stable key from its business-type tag, with explicit
  updates to registry callers/tests. Roofing belongs to existing
  `home_service`; multiple starters should be able to share that type.
- A family references supported header/footer presets and stores only an
  allowlisted set of presentation defaults. Footer `content`, identity,
  customer URLs, media IDs and site-specific SEO are excluded.
- Reuse existing backend schemas/validators; validate referenced section
  looks and header/footer choices before applying anything.
- Keep original demonstration content in a separate seed fixture, not the
  reusable family. Explicit sample inputs must not borrow another site's
  media or use arbitrary production content.

Applying the family writes approved presentation settings to the site's
existing domains. It is not a live subscription that silently reapplies new
family defaults on every read. Sections still reference library designs;
substantial visual changes require new opt-in looks/presets. Small fixes
continue through screenshot review.

Do not add a generic arbitrary-CSS builder, nested layout language or a new
site-wide rendering engine for this first example. Use existing pieces,
add missing looks deliberately, and keep modules small.

## Implementation sequence

### F1: Make the existing header/footer choices trustworthy

1. Capture baseline screenshots before changing public rendering.
2. Implement actual minimal, brand/links/copyright, columns and centered
   footer arrangements; split layout components from shared content/style
   handling rather than growing the current renderer into a large switch.
3. Preserve default footer appearance. Existing sites with other saved
   presets may change when those presets start working: inventory affected
   sites, preview differences and obtain approval before rollout. If needed,
   introduce opt-in new preset keys rather than change delivered sites.
4. Review header/footer/body alignment, width, type, colours and spacing as
   a single composition. Prefer shared theme values over unrelated constants.
5. Check nested/mobile menus, keyboard operation, long business names, no
   logo, empty footer groups, many links, high text scale and reduced motion.

Done: the available choices visibly work, with whole-page and component
screenshots, and no unreviewed changes to existing sites.

### F2: Save and safely apply one complete combination

1. Introduce the family contract and starter linkage described above.
2. Extend dry-run reporting to show header/footer/theme and page changes,
   preserved values and conflicts. Planning must perform no writes.
3. For the first application, target an explicitly selected fresh disposable
   site. Existing sites require an explicit reviewed design-replacement
   operation; do not infer consent from settings matching defaults.
4. Validate the complete plan first, then apply within one transaction.
   Refactor necessary domain write helpers to flush rather than commit;
   existing HTTP operations retain their normal transaction boundary.
5. Preserve identity, footer content, media, SEO values and existing pages.
   Keep page-content replacement separate from applying presentation. Do
   not let the current `--replace` flag implicitly replace the whole design.
6. Report the selected family/starter and what changed. First version can
   use the operator CLI; a customer-facing visual picker comes after proof.

Done: repeat application is safe/idempotent, failure rolls back the bundle,
all reads/writes are site-scoped, and the maker starter still works.
Any required model change ships with an Alembic migration; do not touch
real data while developing or testing this flow.

### F3: Build and judge the fictional roofing example

First visual direction: confident and practical, generous readable type,
restrained corners, strong contrast and clear enquiry actions. Final palette
and composition are chosen from rendered screenshots, not prose alone.

Start with three complete pages sharing the same header/footer:

- **Home:** clear offer, services, sample project imagery, process and enquiry
  action. No fabricated ratings, certifications or customer testimonials.
- **Service detail:** overview, symptoms/needs, scope, process, useful
  questions and next step; avoid repeating city keywords in every heading.
- **Article:** readable long-form text, logical headings, related services
  and article navigation. Assess actual article support; a styled content
  page is not automatically a complete blog system.

Then add Services, Projects, About, Service areas and Contact/quote as
needed to demonstrate the whole starter. Any fictional project is labelled
as an example. Use safe placeholder contact details; demo forms must not
send real enquiries or pretend to deliver them. Real form delivery,
validation, spam protection and failure handling are separately tested
requirements before selling a live implementation.

Keep the demo local first. Before remote access, verify authentication for
pages, media, APIs and direct origin access. Add noindex and exclude demos
from public sitemaps/export/deploy workflows; those controls supplement,
not replace, authentication. Do not assume unpublished pages protect assets.

Done: desktop/mobile screenshots show a genuinely coordinated site and
we have a feature-gap list instead of unsupported promises.

### F4: Content and SEO quality pass

Save page-purpose guidance with recipes, not identical metadata for every
customer. Generate descriptions only after the page content is settled.
Orion can work in separate organisation, writing and SEO passes, each with
bounded input, source references when relevant, code checks and review.

- Distinct titles/descriptions matching each page; no incomplete snippets.
- Coherent H1/section hierarchy and useful internal links.
- Image descriptions based on images, not filenames or keyword lists.
- Check canonical/social URL behaviour in local, private and export modes.
- Assess sharing-image and appropriate structured-data support separately.
  Never publish fictional contractor claims as real business structured data.
- Original sample copy avoids unverified technical/legal roofing claims.
- Future real migrations preserve useful URLs and map changes to redirects.

Done: the sample's metadata is accurate and complete for the demonstrated
features, limitations are recorded, and SEO quality is not sold as a ranking
guarantee.

### F5: Promote the design, then prove the demo is disposable

Initially, saving a combination means reviewing its code-owned definition
and reference screenshots, not building a universal “save this entire site”
button. Later capture tooling must explicitly exclude customer content.

- Keep the reviewed family, recipes, section improvements and neutral sample
  fixtures/reference assets with clear ownership/licensing.
- Track demo-owned site/media records separately from reusable fixtures.
- Test deletion on a fresh temporary database: the demo and its private
  assets disappear; another site's assets and all library definitions survive.
- Recreate the same starter in a second clean test site to prove portability.
- Deleting an actual demo is a separate explicit action against its verified
  site ID, not part of saving a starter and never an automatic production wipe.

Done: the valuable product is the reusable design, not a retained copy of a
customer's content. The example can be removed and recreated safely.

## Verification and delivery gates

- pytest modules mirror the new/changed domain modules. Extend existing
  `tests/cms/starters/` and `tests/services/site_starters/`; shared fixtures
  belong in `tests/support/`. Every test uses the temporary test database.
- Cover invalid family references/looks, excluded content fields, read-only
  plans, existing-site refusal, explicit apply, identity/content preservation,
  rollback, repeat apply, site isolation and safe demo deletion/recreation.
- Extend screenshot coverage to full pages and shell variants, phone/desktop,
  light/bold themes, short/long content and accessibility edge cases.
- Run `make test`, `.venv/bin/ruff check .`, `.venv/bin/pyright`, and frontend
  `npm run check` (zero errors) / `npm run build` for implementation changes.
- One concern per module, thin endpoints, domain-service orchestration, no
  customer-specific hacks or changes to production data.

## Implemented foundation

- **F1:** new opt-in footer keys `compact`, `columns_v2`, `centered_v2`.
  Existing keys keep their original appearance; legacy options remain
  readable/editable but are not offered as new designs. English/German
  labels updated. New layouts use footer theme colours and handle long
  names/links without horizontal overflow.
- **F2:** typed, code-owned families in `cms/design_families/`; the first is
  `trade_editorial`. Footer presentation is separated from its content.
  `SiteStarter` references its family and has a separate business-type tag.
- Dry-run reports list presentation fields. CLI `--design` is opt-in;
  existing pages require explicit `--replace-design`. Identity, footer
  content, SEO values and existing pages are preserved. `--replace`
  remains the separate page-content replacement operation.
- Domain writes can stage without committing; the starter applies design,
  pages and style guide atomically. Early and late failure rollback tests
  cover the bundle. Planning no longer creates settings or a default site.
- **F3 scaffold only:** `roofing` recipes for Home, Services, service detail,
  Projects, About, a guide and Contact. These still use library placeholders,
  not finished roofing copy. Contact deliberately has no live form. Fixed
  starter section IDs for nested paths as part of this work.

### Verification so far

- Backend suite: **1746 passed, 3 skipped** (existing deprecation warnings).
  Ruff and Pyright pass. Frontend type check: **0 errors**, 15 hints;
  frontend build passes.
- Isolated static shell review (no database or customer content): 96 browser
  screenshots, phone/desktop, light/dark footer, short/long/no-brand content.
  All 48 comparisons of old preset rendering against the original footer
  were pixel-identical; no horizontal overflow in the 96 cases.
- Temporary review fixture, result JSON and screenshots:
  `/tmp/cms-shell-review/`. This is local-only verification, not a saved
  customer/demo site or a permanent regression baseline. Whole-page starter
  reviews and reusable shell screenshot automation remain to be completed.

### F3–F5: first local example completed

The separate fixture now fills all seven roofing recipes with original
copy, three locally drawn architectural illustrations and unique metadata.
The static build uses the real CMS renderer, but creates no database site
or deployment record. It is loopback-only, visibly fictional and noindex.

The example added an opt-in theme-aligned header, editorial hero and article
text looks, plus backend-controlled H1 semantics. Rendered checks pass for
all seven pages; 14 phone/desktop screenshots were reviewed. FAQ and mobile
menu keyboard operation pass. Tests delete and regenerate the disposable
fixtures without changing the shared family or unrelated files.

Latest verification: **1779 backend tests passed, 3 skipped**; Ruff, Pyright,
frontend check (0 errors) and build pass. Full details, limitations, source
paths and local viewing instructions are in [roofing-demo.md](roofing-demo.md).

Next: human visual review, then an authorised editable CMS implementation
with verified business content and separately tested live enquiries. The
static demonstration is not yet that customer implementation. Cloudflare
and payments remain separate from this local review.
