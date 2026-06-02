# Setup Flow v2 Domain Plan

Date: 2026-06-02

Scope:
- Design the v2 setup-flow domain boundary before continuing Orion.
- Preserve the current build where it is useful.
- Avoid application-code changes until the ownership model feels obvious.

## Executive Summary

The current setup flow is close, but Step 02 is carrying too much conceptual weight.

Today, `site_settings` owns:
- public identity: `site_name`, `logo_path`, `site_name_font`
- visual theme: `primary_font`, `theme_json`
- SEO defaults: `default_seo_title`, `default_seo_description`

Meanwhile, `site_profiles` owns:
- site type/profile key
- starter pages
- enabled templates
- asset vocabulary and collections
- template defaults
- setup questions and agent notes

That split is why the flow feels muddled. The data model treats brand identity as a global setting, but the product flow treats Site Profile as the step that defines what this site is. Orion then has to explain a boundary that the app itself has not made clear.

Recommended v2 direction:
- Step 01: Site Profile should own site identity, profile/type, starter structure, and asset organization.
- Step 02: Site Theme should own visual system choices only.
- Header/Footer should consume site identity, not own it.
- Pages should own page-specific content, route, navigation membership, and page-level SEO.
- SEO defaults should be a small first-class `site_seo` concern or a clearly named subsection of Site Theme/Site Settings, not mixed into identity.
- Migration should be staged: rename the flow first, add compatibility serializers second, move columns only if/when the product proves the split.

## Current Model Map

### `site_settings`

Current file:
- `backend/app/models/site.py`

Current columns:
- `site_name`
- `site_name_font`
- `logo_path`
- `primary_font`
- `theme_json`
- `default_seo_title`
- `default_seo_description`

Current responsibility in practice:
- site identity
- brand rendering hints
- visual design tokens
- SEO defaults

Problem:
- This table is named like a generic settings bucket, but it currently owns at least three different domains.

### `site_profiles`

Current file:
- `backend/app/models/site_profile.py`

Current columns:
- `profile_key`
- `profile_version`
- `label`
- `description`
- `status`
- `is_active`
- `asset_vocabulary_json`
- `localization_json`
- `enabled_templates_json`
- `default_pages_json`
- `template_defaults_json`
- `setup_questions_json`
- `agent_notes`
- `metadata_json`

Current responsibility in practice:
- site type
- CMS vocabulary
- starter pages
- template availability/defaults
- asset organization vocabulary
- Orion setup guidance

Problem:
- It defines the kind of site, but not the concrete identity of this site.
- That makes Step 01 feel incomplete and forces Step 02 to begin with "what is your site called?"

### `header_nav`

Current file:
- `backend/app/models/header_nav.py`

Current responsibility:
- header layout
- sticky behavior
- brand display style
- logo size display constraint
- navigation typography and spacing
- border

Healthy boundary:
- Header should decide how identity and navigation are displayed.
- Header should not decide what the site identity is.
- Page rows should remain the source of navigation structure.

### `footer`

Current file:
- `backend/app/models/footer.py`

Current responsibility:
- footer layout
- brand display toggles
- page/custom/social links
- copyright content
- border

Healthy boundary:
- Footer should decide how closing content is displayed.
- Footer should consume identity and pages.
- Footer should own footer-authored content like custom links, social links, tagline, copyright overrides.

### `cms_pages`

Current file:
- `backend/app/models/cms_pages.py`

Current responsibility:
- route identity
- publication
- navigation inclusion/order/label
- page-level SEO
- template-owned content

Healthy boundary:
- This is already mostly right.
- Keep page-level SEO here.
- Keep navigation membership here until a more complex menu builder becomes necessary.

## Proposed v2 Setup Flow

### Step 01: Site Profile

Purpose:
- Define what site this is and generate the starter structure.

Owns:
- site type / business type
- site name
- logo path or logo intent
- starter navigation pages
- enabled templates
- asset organization
- profile vocabulary
- setup questions and agent guidance

Should not own:
- detailed color tokens
- typography scale
- header layout
- footer layout
- page body content

Notes:
- Site name and logo belong here because they are identity, not visual theme.
- Logo path can be stored as concrete identity, while Header/Footer decide if and how it appears.
- "Starter navigation pages" should probably be derived from `default_pages_json` plus `CmsPage.show_in_nav/nav_order`, not stored as a separate permanent nav model yet.

### Step 02: Site Theme

Purpose:
- Define the global visual language.

Owns:
- primary/body/heading typography
- color theme
- component style tokens
- spacing/radius/container defaults
- maybe generated design-style notes for Orion

Should not own:
- site name
- logo path
- starter pages
- page-specific SEO
- header/footer layout

Notes:
- Rename the admin step from "Site Identity & Theme" to "Site Theme" once identity moves out.
- Keep `site_settings` as the backing table temporarily if that avoids churn, but stop presenting it as one mixed product domain.

### Step 03: Header

Purpose:
- Decide how visitors move through the site and how the brand appears at the top.

Owns:
- header layout preset
- sticky/header height/background/content width
- nav display behavior
- brand display toggles
- brand/nav typography overrides
- border

Consumes:
- site identity: name/logo
- page navigation fields
- theme tokens

Should not own:
- concrete site name/logo identity
- page creation
- page content

### Step 04: Pages

Purpose:
- Create and edit public pages.

Owns:
- title/path/template
- published state
- page content
- page-level SEO
- nav membership/order/label, for now

Consumes:
- site profile vocabulary/template defaults
- theme tokens
- assets

Notes:
- Page-level SEO already lives here correctly.
- Keeping navigation membership on pages is sufficient for now. A separate menu model would be overbuilding unless nested menus/custom external nav become real needs.

### Step 05: Assets

Purpose:
- Upload, label, and organize media/content assets.

Owns:
- uploaded files
- asset metadata
- asset role/status
- collections/tags if concrete per-asset metadata exists

Consumes:
- asset vocabulary from Site Profile

Should not own:
- the allowed vocabulary itself, unless v2 introduces reusable taxonomy tables.

### Step 06: Footer

Purpose:
- Configure the closing section of the site.

Owns:
- footer layout
- brand display toggles
- page/custom/social links
- copyright/tagline/footer content
- border

Consumes:
- site identity
- page links
- theme tokens

Should not own:
- concrete site name/logo identity
- global SEO
- page content

## SEO Ownership

Recommended split:
- Page-level SEO belongs to `cms_pages`.
- Global SEO defaults should be first-class enough to name clearly.

Near-term options:

1. Keep SEO defaults in `site_settings`, but present them as "SEO Defaults" outside Site Theme.
- Lowest migration cost.
- Still a little conceptually muddy.
- Acceptable if we are trying not to overbuild.

2. Move SEO defaults into a new `site_seo` table/model.
- Clearest domain boundary.
- Adds migration and another admin/API surface.
- Worth it only when SEO grows beyond title/description defaults.

3. Put SEO defaults into Site Profile.
- Not recommended.
- The profile defines site type and structure; SEO defaults are public metadata for this concrete site.
- A profile template may suggest SEO defaults, but the active site's SEO defaults should not be profile-owned.

Recommendation:
- For v2 planning, define a conceptual `SiteSeoDefaults` model.
- For staged migration, leave columns in `site_settings` until the UI/API split proves useful.

## Identity Ownership

Question:
- Should site name/logo be stored in site settings, site profile, or a separate identity model?

Recommendation:
- Product boundary: Site Profile owns identity during setup.
- Long-term data boundary: a separate `site_identity` model is the cleanest.
- Near-term migration: keep the existing columns in `site_settings`, but expose them through a Site Profile/Identity API shape.

Why:
- Site name/logo are not visual theme.
- Site name/logo are not header/footer configuration.
- They are public identity used by multiple surfaces.
- Site Profile is the first step where a human naturally says what the site is.

Practical v2 shape:

```text
SiteIdentity
- site_name
- logo_path
- logo_alt_text
- site_name_font?       # maybe theme/brand presentation, not true identity
- tagline?              # optional, may belong in footer/content later
```

Important nuance:
- `site_name_font` is not pure identity. It is a brand presentation hint.
- If we keep it, it should probably move to theme or header brand styling over time.

## v2 Target Model Shape

This is the conceptual target, not necessarily the immediate database migration.

```text
SiteProfile
- id
- profile_key
- profile_version
- label
- description
- status
- is_active
- identity_defaults?        # optional suggestions, not concrete identity
- enabled_templates
- default_pages
- asset_vocabulary
- localization
- template_defaults
- setup_questions
- agent_notes
- metadata
```

```text
SiteIdentity
- id
- site_name
- logo_path
- logo_alt_text
- created_at
- updated_at
```

```text
SiteTheme
- id
- primary_font
- heading_font
- body_font
- theme_json
- component_style_json
- created_at
- updated_at
```

```text
SiteSeoDefaults
- id
- default_title
- default_description
- default_image_path?
- created_at
- updated_at
```

```text
HeaderNavSettings
- existing header fields
- consumes SiteIdentity and CmsPage nav fields
```

```text
CmsPage
- existing page fields
- page-level SEO remains here
```

```text
Asset
- existing asset fields
- consumes SiteProfile asset vocabulary
```

```text
FooterSettings
- existing footer fields
- consumes SiteIdentity and CmsPage links
```

## Orion v2 Flow Boundary

### Step 01 Orion: Site Profile

Should help answer:
- What kind of site is this?
- What should the site be called?
- Do you have a logo, need to upload one, or want text-only branding?
- What starter pages should exist?
- Which pages should be in starter navigation?
- What asset collections/roles make sense?

Should produce:
- profile summary
- identity summary
- starter-page proposal
- asset-vocabulary proposal

Should not ask:
- color palette details
- font styling details, except maybe broad "brand mood" notes for Step 02 handoff

### Step 02 Orion: Site Theme

Should help answer:
- What visual mood should the site have?
- What colors?
- What typography?
- What component/card/button style?

Should consume:
- site type
- site name
- profile notes

Should produce:
- theme proposal
- component-style proposal

Should not ask:
- site name, unless missing and needed for preview copy
- logo path, unless only discussing how the logo affects color/theme decisions

### Cross-step handoff

After Step 01 apply, Orion can say:
- "I set the site profile, starter pages, and identity. Next we can choose the visual theme."

Not:
- "Now tell me your site name/logo/colors/SEO all together."

## Migration Path

Principle:
- Move the product boundary first.
- Move the database boundary only when needed.

### Phase 0: Planning only

Actions:
- Create this plan.
- Do not continue Orion implementation until the boundary is accepted.
- Do not rename or migrate columns yet.

### Phase 1: UI/orchestration rename

Actions:
- Rename Step 02 from "Site Identity & Theme" to "Site Theme".
- Move site name/logo questions from Step 02 copy into Step 01 copy.
- Keep existing `site_settings` columns as compatibility storage.
- Update Orion prompts/contracts so Step 01 owns identity and Step 02 owns theme.

Risk:
- Step 01 apply may need to write identity fields into `site_settings`.

Mitigation:
- Treat this as a compatibility write, not proof that Site Settings owns identity.

### Phase 2: API compatibility boundary

Actions:
- Add identity-shaped serializers/schemas if useful:
  - `SiteIdentityRead`
  - `SiteIdentityUpdate`
- They may still read/write `site_settings.site_name/logo_path`.
- Keep public rendering unchanged.

Risk:
- Duplicate update paths.

Mitigation:
- One service function should own the actual write.
- Orion and admin forms should call the same service.

### Phase 3: Optional database split

Actions:
- Add `site_identity` table only if the compatibility layer becomes awkward.
- Add `site_theme` or keep theme in `site_settings` depending on how much the theme grows.
- Consider `site_seo` only if SEO expands.

Risk:
- Premature schema churn.

Mitigation:
- Delay until product flow proves the split.

## What To Keep

Keep:
- `SiteProfile` as the source of site type, starter structure, templates, vocabulary, and agent setup hints.
- `CmsPage` page-level SEO and navigation membership.
- `HeaderNavSettings` as display configuration, not nav source-of-truth.
- `FooterSettings` as display/content configuration.
- Existing Orion endpoint pattern: capabilities, decide, summary, proposal, apply.
- Existing audit discipline in `hermes/audits/orion/`.
- Current Site Profile starter pages direction.

Keep but rename/reframe:
- `site_settings` can remain a backing store temporarily.
- The Step 02 product name should become `Site Theme`.
- The old "Site Settings" phrase should be treated as implementation/internal, not user-facing domain language.

## What To Delete Or Replace

Replace:
- Step 02 branding card in Orion with a Step 01 identity card.
- "Site Identity & Theme" dashboard language with separate "Site Profile" and "Site Theme" language.
- Any prompt that asks for name/logo/colors/SEO as one combined setup blob.

Delete later:
- Legacy/duplicate Orion intent endpoints if still present after v2 route cleanup.
- Dead workflow helpers that are no longer called.
- Any UI copy implying Header/Footer own the site name/logo.

Do not delete yet:
- Existing `site_settings` identity columns.
- Existing admin Site Settings page sections.
- Existing Orion Site Settings files.

## Open Decisions

1. Should `site_name_font` stay with identity, move to theme, or move to header brand styling?

Recommendation:
- Treat it as brand presentation, not identity.
- Keep it in compatibility storage for now.
- Move it toward theme/header only when the UI split is clearer.

2. Should starter navigation be a field on Site Profile?

Recommendation:
- Not as a separate persistent nav model yet.
- Let Site Profile propose starter pages.
- Let created `CmsPage` rows carry `show_in_nav`, `nav_label`, and `nav_order`.

3. Should SEO defaults be in Site Theme?

Recommendation:
- No.
- Keep as "SEO Defaults" conceptually adjacent to setup, but not part of visual theme.

4. Should we branch from main before v2 work?

Recommendation:
- Yes, but only after the current dirty `redesign-site-profile-cards` worktree is handled.
- Current working tree has uncommitted Site Profile changes, so do not checkout main/pull casually.

## Recommended Next Move

1. Review this boundary note.
2. Decide whether Site Profile owning identity is accepted.
3. If yes, create a clean planning branch from `main` after the current dirty branch is either committed, stashed, or intentionally carried.
4. Update Orion v2 prompts/contracts before touching UI or database migrations.
5. Make the smallest possible compatibility change: Step 01 can write identity into existing storage while the product boundary changes.

The key v2 constraint:
- Do not build a grand CMS architecture yet.
- Just stop asking one table/page/assistant step to be profile, identity, theme, and SEO all at once.
