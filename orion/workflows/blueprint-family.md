---
kind: reference
domain: none
status: current
---

# Blueprint v1: saving the approved visual direction

Status: implemented on `feat/coordinated-design-starters`. Code-owned family,
one-page starter and neutral reuse proof. Not publicly deployed.

## What was saved

**Blueprint** is a coordinated outfit, not a copy of a customer's website:

| Part | Saved choice |
|---|---|
| Header | `brand_action`: prominent logo/name, theme-aligned navigation, final leaf link highlighted |
| Opening | `hero` / `panorama`: wide photograph, shaded invitation, two actions and an optional scope note |
| Services | `service_overview` / `columns`: numbered text summaries |
| Work | `gallery_strip` / `contrast`: photographs shown whole on a contrasting band |
| Approach | `process_overview` / `photo_left`: one overview photo beside numbered steps |
| Enquiry | `enquiry_intro` / `band`: an invitation and expandable explanation, not a form |
| Footer | `brand_navigation`: logo or fallback name, navigation and owner-authored footer content |
| Theme | Blue/navy defaults, typography, widths, spacing and restrained corners |

The two new looks extend existing Hero and Photos templates. Three new
sections cover genuinely different structures: text-only service summaries,
a single photo alongside a process, and an enquiry explanation without a
form. Each is its own module with slots, hints, neutral examples and two
looks. Existing looks remain available.

The approved private roofing homepage remains separate. Its business name,
logo, photographs, copy, metadata and source capture are **not** in the
family. No runtime code reads that private prototype to construct the family.

## Where it lives

- `backend/app/cms/design_families/blueprint.py`: named, versioned header,
  footer and theme defaults.
- `backend/app/cms/starters/blueprint.py`: the `blueprint_one_page` recipe,
  referencing templates and looks by key, not copying their code.
- `backend/app/cms/slot_layouts/templates/`: reusable section definitions.
- `backend/app/cms/demos/blueprint.py`: separate neutral sample contents.
- `backend/app/services/site_demos/blueprint.py`: a local proof using the
  actual library and CMS renderer, with original generated illustrations.

The version labels the code-owned definition. It is not yet persisted as a
per-site version lock or an automatic-update subscription. Breaking future
redesigns should use new choices, not silently change delivered layouts.

## Using the saved wardrobe today

Browse without opening a database or loading customer environment files:

```bash
.venv/bin/python backend/app/utils/scripts/design_library.py
.venv/bin/python backend/app/utils/scripts/design_library.py --json
```

For an explicitly selected, disposable development site:

```bash
# Read the proposed changes first.
.venv/bin/python backend/app/utils/scripts/apply_starter.py \
  --site YOUR_DEVELOPMENT_SITE --starter blueprint_one_page --design

# Only after reviewing the plan, add --apply.
```

The target site must already exist. The family writes presentation settings,
not identity or copy. Pages start unpublished with neutral placeholders;
replace them with approved business material and review links/metadata before
publishing. A site with existing pages requires `--replace-design` for an
explicit presentation change. Page-content replacement remains a separate
`--replace` operation; do not use it blindly on customer material.

Applying a family now preserves unspecified footer choices, such as enabled
custom privacy links. The family changes only footer fields explicitly set
in its definition. Identity, logo reference, SEO defaults, footer words and
existing page contents remain site-owned.

**Current interface:** operator starter command, plus the individual header,
footer and section choices in their existing editors. A one-click family
browser/apply dialog is not implemented yet; the read-only starter catalog
is ready to supply it. This is not an automatic “save any site as a template”
button that could accidentally capture customer information. The website
import organizer is not yet wired to select this complete recipe automatically;
selecting a shell/theme family alone does not reorganise imported content.
The saved starter/fill workflow is the supported path for the complete layout.

## Working one-page navigation

A recipe can give a slot section an `anchor` and `nav_label`. The backend
validates names/labels and rejects duplicate anchors within a page. The
renderer uses a `section-` prefix so they cannot collide with the page's
`main-content` skip target.

Published homepage sections with explicit navigation labels supply menu
links such as `/#section-services`. Draft sections and other pages do not
implicitly add links. The links respect an export base path and work from
other pages too. Labels remain content/settings, not fixed strings inside
header or footer markup. Their editor UI can be improved separately.

## Local proof

```bash
.venv/bin/python backend/app/utils/scripts/preview_blueprint.py --screenshots
```

This creates one neutral page under the `/blueprint/` base path, plus a
`family.json` definition and responsive checks. No database site, owner
account, invitation, deployment or external asset fetch is created.

Local review artefacts:

- `/tmp/blueprint-library-proof/`: saved-family example with generated
  illustration/abstract logo, not customer material.
- `/tmp/fabermax-blueprint-light/`: the same family with a different palette
  and no logo, proving that business-name fallback and custom colours work.
- `/tmp/blueprint-section-review-final/`: 88 section cases across phone/
  desktop, light/bold themes and short/long text; all 32 legacy Hero
  comparisons are pixel-identical.
- `/tmp/gallery-blueprint-regression/`: 88 gallery cases; all 76 previous
  gallery comparisons are pixel-identical.

The existing loopback server can serve copies of the two neutral builds at
`/blueprint/` and `/blueprint-light/`, without replacing the approved roofing
homepage at `/`. These are private review pages, not public template sites.
Temporary artefacts are not permanent regression baselines.

## Verification

Backend tests cover registration, valid references, schema round trips,
anchor validation, dry runs, draft creation, identity/logo/content preservation,
unspecified footer links, repeat application, and deleting/recreating a page
without deleting its design. The neutral fixture is checked for customer
names/domains/assets and independent values between uses.

Validation: **1876 backend tests passed, 3 skipped**. Ruff and Pyright pass;
frontend check reports **0 errors** (15 hints), and the frontend build passes.
Run static preview builds sequentially: Astro's shared build cache is not
safe for concurrent builds from different source workspaces.

Browser proof covers phone/tablet/desktop, actual header/footer presets,
anchor links under a base path, mobile keyboard navigation, enquiry disclosure,
image loading, overflow, and no outgoing requests. The changed section looks
were reviewed in screenshots, not merely compiled.

Next: human review of the reusable proof, then a visual family picker backed
by the catalog and explicit preview/approval—not automatic customer-content
replacement. Real enquiry delivery and hosted owner-invite access remain
separate work.
