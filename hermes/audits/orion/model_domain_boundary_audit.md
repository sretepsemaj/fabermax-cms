# Model / Domain Boundary Audit — JoyceRobins CMS Setup Flow

Date: 2026-06-02
Repository: `~/workspace/repos/joycerobins`
Scope: Audit/planning only. No code changes.

## Executive summary

The current backend is close to a workable small-CMS boundary, but `site_settings` is carrying three product domains at once: identity, theme, and global SEO (`backend/app/models/site.py:10-20`). That is the main reason the setup flow feels conceptually muddy for a non-technical user.

Bottom line:
- Keep `SiteProfile` as the site-type / starter-structure / vocabulary domain.
- Keep `CmsPage` as route + content + nav-membership + page SEO.
- Keep `HeaderNavSettings` and `FooterSettings` as display/configuration models that consume identity/theme/page data.
- Keep `Asset` as the concrete asset library, but treat Site Profile as the source of allowed vocabulary, not Asset itself.
- Reframe `site_settings` conceptually into smaller domains before doing any DB split.

Recommended minimal v2 mental model:
- Step 01 `Site Profile`: what kind of site this is, what it should be called, starter pages, asset organization.
- Step 02 `Site Theme`: colors, typography, layout tokens, visual mood.
- Separate conceptual `SEO Defaults` concern, even if it temporarily remains stored in `site_settings`.
- Header/Footer should display identity, not own identity.

The cleanest minimal v2 does not require an immediate table rewrite. The first win is a product-boundary/API-boundary cleanup: treat identity as part of setup/profile, theme as part of theme, and SEO as its own conceptual subsection.

## Current system shape

There are four singleton, site-wide configuration tables today:
- `site_settings` (`backend/app/models/site.py:10-20`)
- `site_profiles` (`backend/app/models/site_profile.py:10-29`)
- `header_nav` (`backend/app/models/header_nav.py:10-77`)
- `footer` (`backend/app/models/footer.py:10-63`)

And two multi-row content tables:
- `cms_pages` (`backend/app/models/cms_pages.py:10-33`)
- `assets` (`backend/app/models/asset.py:12-69`)

That overall shape is reasonable for a small CMS. The real problem is not table count; it is ownership clarity inside `site_settings` and the split between `site_profile` vs `site_settings` in the setup flow.

## Model-by-model audit

### 1) `SiteSettings` / `site_settings`

Files:
- Model: `backend/app/models/site.py:10-20`
- Schema: `backend/app/schemas/site.py:38-69`
- Service writes: `backend/app/services/site/commands.py:30-83`

What it owns today:
- Public identity: `site_name`, `logo_path` (`site.py:14,16`)
- Brand presentation hint: `site_name_font` (`site.py:15`)
- Global typography/theme: `primary_font`, `theme_json` (`site.py:17-18`)
- Global SEO defaults: `default_seo_title`, `default_seo_description` (`site.py:19-20`)

What is domain-clean and can stay for now:
- `primary_font` and `theme_json` are theme-ish and belong together conceptually.
- `default_seo_title` and `default_seo_description` are coherent as a small global SEO-defaults concern.

What appears to be in the wrong model:
- `site_name` and `logo_path` do not belong in a mixed “settings/theme” bucket from a product perspective.
- `site_name_font` is especially awkward. It is not true identity, but it is also not cleanly global theme because it is specifically brand-display styling.

Why the boundary is weak:
- The schema and service present all these fields as one shape (`schemas/site.py:38-63`, `services/site/commands.py:36-46`).
- Orion Step 02 currently applies all of identity + theme + SEO through this one update path (`backend/app/services/orion/site/apply.py:17-31`).
- Orion patching also couples `primary_font` and `site_name_font` together in one move (`backend/app/services/orion/site/patch.py:181-185`), which is a strong sign those boundaries are not explicit.

Recommendation:
- Do not migrate DB columns yet.
- Do reframe this model conceptually into:
  - Site Identity compatibility fields: `site_name`, `logo_path`
  - Site Theme fields: `primary_font`, `theme_json`
  - SEO Defaults fields: `default_seo_title`, `default_seo_description`
- Treat `site_name_font` as a temporary compatibility field pending later reassignment to Theme or Header brand styling.

Direct answer to the prompt:
- Site name/logo should not remain framed as “Site Settings”. If you do not create a new model yet, expose them as Site Identity / Site Profile-owned setup data backed by existing columns.

### 2) `SiteProfile` / `site_profiles`

Files:
- Model: `backend/app/models/site_profile.py:10-29`
- Schema: `backend/app/schemas/site_profile.py:32-58`
- Service writes/defaulting: `backend/app/services/site_profile/commands.py:12-101`
- Defaults: `backend/app/services/site_profile/_defaults.py:8-68`

What it owns today:
- Profile identity/type: `profile_key`, `profile_version`, `label`, `description`, `status`, `is_active` (`site_profile.py:14-19`)
- Asset vocabulary and localization: `asset_vocabulary_json`, `localization_json` (`site_profile.py:21-22`)
- Template availability and starter structure: `enabled_templates_json`, `default_pages_json`, `template_defaults_json` (`site_profile.py:23-25`)
- Setup guidance: `setup_questions_json`, `agent_notes`, `metadata_json` (`site_profile.py:26-29`)

What is domain-clean and should stay:
- `asset_vocabulary_json`
- `enabled_templates_json`
- `default_pages_json`
- `template_defaults_json`
- `setup_questions_json`
- `agent_notes`
- `metadata_json` when used as a small escape hatch rather than a primary store
- `localization_json` if localization is still truly site-wide and small

This is the strongest current domain boundary in the setup flow.

Why it still feels incomplete in product terms:
- It defines what kind of site this is, but not the concrete identity of this site.
- Default pages become real page rows via `ensure_site_profile_default_pages()` (`backend/app/services/orion/site_profile/_default_pages.py:27-95`), which means Site Profile already acts as the starter-structure source of truth.
- Yet Orion capabilities explicitly defer `site_name`, `logo`, `colors`, `fonts`, and `seo` to site settings (`backend/app/services/orion/site_profile/capabilities.py:58-67`). That split is exactly where the setup mental model becomes awkward.

What appears to be in the wrong model:
- Nothing in the current stored fields is obviously misplaced.
- The problem is not that Site Profile owns too much; it is that it owns slightly too little for a human-friendly setup step.

Recommendation:
- Keep the existing stored fields exactly as-is.
- Product-wise, expand Site Profile’s role to include concrete site identity during setup, even if those writes temporarily land in `site_settings` compatibility columns.
- Do not move SEO defaults here. Profile can suggest SEO defaults, but the active site’s SEO defaults are not profile-owned data.

### 3) `CmsPage` / `cms_pages`

Files:
- Model: `backend/app/models/cms_pages.py:10-33`
- Schema: `backend/app/schemas/cms_pages.py:16-45`
- Services: `backend/app/services/cms_pages/commands.py:30-91`, `backend/app/services/cms_pages/queries.py:15-34`

What it owns today:
- Route identity: `title`, `path`, `template` (`cms_pages.py:15-18`)
- Publishing: `published` (`cms_pages.py:20-21`)
- Navigation membership: `show_in_nav`, `nav_label`, `nav_order` (`cms_pages.py:23-26`)
- Page SEO: `seo_title`, `seo_description` (`cms_pages.py:28-30`)
- Page content/config: `content_json` (`cms_pages.py:32-33`)

What is domain-clean and should stay:
- Route ownership is correct.
- Page-level SEO ownership is correct.
- Navigation membership/order on the page row is correct for the current product size.
- Template-owned `content_json` is acceptable for a small CMS that uses template-specific structures.

Potential caveat:
- `show_in_nav`, `nav_label`, `nav_order` will become limiting only if you later need multiple menus, nested menus, or reusable menu items. You are not there yet.

Recommendation:
- Keep Pages modeled almost exactly as they are.
- Do not split out a separate menu model yet.
- Continue letting Site Profile propose starter pages, but let `CmsPage` own the final persistent nav membership/order.

Direct answer to the prompt:
- Yes, Pages are correctly modeled as route/content/navigation/SEO ownership for v2.

### 4) `HeaderNavSettings` / `header_nav`

Files:
- Model: `backend/app/models/header_nav.py:10-77`
- Schema: `backend/app/schemas/header_nav.py:106-146`

What it owns today:
- Layout/shell: preset, sticky, height, width, background, direction (`header_nav.py:15-29`)
- Brand display styling: show-name-with-logo, brand sizing/weight/spacing/color/gap (`header_nav.py:31-45`)
- Logo display constraint: `brand_max_logo_height` (`header_nav.py:47-50`)
- Navigation typography and spacing: `nav_font_family`, size/weight/transform/spacing/colors (`header_nav.py:52-68`)
- Border: `show_bottom_border`, `border_color`, `border_thickness` (`header_nav.py:70-77`)

What is domain-clean and should stay:
- Almost all of it.

Important nuance:
- Header is a display configuration model, not a source-of-truth navigation model.
- That is healthy because page rows already own nav membership/order.

Recommendation:
- Keep Header exactly in this role.
- Do not move site name/logo into Header.
- If `site_name_font` survives long-term as a specialized brand-display override, Header would be a better long-term home than Site Identity.

Direct answer to the prompt:
- Yes, Header is correctly modeled as display configuration that consumes identity/theme/page data.

### 5) `FooterSettings` / `footer`

Files:
- Model: `backend/app/models/footer.py:10-63`
- Schema: `backend/app/schemas/footer.py:82-127`

What it owns today:
- Layout/shell: enablement, preset, width, colors, direction (`footer.py:15-27`)
- Brand display toggles: show logo/site name, brand layout, logo size (`footer.py:29-37`)
- Link display toggles: page links vs custom links, link layout (`footer.py:39-46`)
- Footer-specific public blocks: tagline, social links, copyright (`footer.py:48-53`, `footer.py:62-63`)
- Border styling (`footer.py:55-60`)

What is domain-clean and should stay:
- Most of it.
- `content_json` is a legitimate footer-owned content area because it contains footer-authored content blocks rather than global identity.
- The footer schema even exposes generated copyright text using `{site_name}` (`backend/app/schemas/footer.py:77-86`), which reinforces that Footer should consume site identity rather than own it.

Recommendation:
- Keep Footer as display/content configuration.
- Do not move identity into Footer.
- Keep footer-authored content here: custom links, social links, copyright overrides, tagline.

Direct answer to the prompt:
- Yes, Footer is correctly modeled as display configuration that consumes identity/theme/page data.

### 6) `Asset` / `assets`

Files:
- Model: `backend/app/models/asset.py:12-69`
- Schema: `backend/app/schemas/assets.py:6-45`

What it owns today:
- Stable file identity and storage: `file_key`, file paths, previews, mime/size/dimensions (`asset.py:17-40`)
- Public asset identity: `slug` (`asset.py:42-45`)
- Human-facing metadata: `title`, `description`, `alt_text`, `caption` (`asset.py:47-51`)
- Organization/filtering: `asset_role`, `collection`, `category`, `tags_json`, `sort_order` (`asset.py:22-28`, `asset.py:53-57`)
- Optional inventory/display fields: `price`, `sku`, `materials_json` (`asset.py:59-62`)
- Lifecycle: `status`, `is_featured`, soft delete fields (`asset.py:23-28`, `asset.py:64-66`)

What is domain-clean and should stay:
- File metadata belongs here.
- Human-facing metadata belongs here.
- Concrete per-asset `asset_role` and `collection` values belong here.
- Optional asset-specific fields like `price`, `materials`, `sku` are acceptable if this CMS is still artist/inventory-oriented.

Where the vocabulary boundary matters:
- `SiteProfile.asset_vocabulary_json` defines allowed or expected roles/collections (`site_profile.py:21`, `schemas/site_profile.py:40-45`).
- `Asset` stores the actual chosen values per asset (`asset.py:23-25`, `asset.py:54-56`).
- That relationship is good: profile owns vocabulary; asset owns concrete instances.

Minor warning:
- `category` is not represented in Site Profile vocabulary, while `roles` and `collections` are. That is not automatically wrong, but it means categories are currently ad hoc rather than profile-shaped.
- Do not introduce category taxonomy tables unless a real user need appears.

Direct answer to the prompt:
- Assets are mostly correctly modeled relative to Site Profile vocabulary. Keep vocabulary in Site Profile and concrete labels on Asset. Do not push vocabulary ownership down into Asset.

## Domain crossover

### Site Profile vs Site Settings

This is the main crossover problem.

`SiteProfile` already owns:
- the kind of site
- starter pages
- template availability
- asset organization vocabulary
- setup questions and agent notes

References:
- `backend/app/models/site_profile.py:14-29`
- `backend/app/services/site_profile/_defaults.py:8-68`

`SiteSettings` owns:
- site name/logo
- theme
- global SEO defaults

References:
- `backend/app/models/site.py:14-20`

Why that crossover is awkward for non-technical setup:
- A non-technical user thinks “what is my site called?” and “what kind of site is this?” are part of one early setup concept.
- The current backend makes “what kind of site is this?” profile-owned, but “what is it called?” site-settings-owned.
- Orion codifies that split by explicitly deferring name/logo/colors/fonts/SEO out of Site Profile (`backend/app/services/orion/site_profile/capabilities.py:67`).

Recommended interpretation:
- Site Profile should conceptually own identity during setup.
- Storage can remain split temporarily.

### Identity vs Theme

Current crossover inside `site_settings`:
- identity: `site_name`, `logo_path`
- presentation hint: `site_name_font`
- theme: `primary_font`, `theme_json`

References:
- `backend/app/models/site.py:14-18`
- `backend/app/services/orion/site/patch.py:181-189`

Assessment:
- `site_name` and `logo_path` are identity.
- `primary_font` and `theme_json` are theme.
- `site_name_font` is not pure identity; it is best treated as a brand presentation override.

### Global SEO vs Page SEO

Current split:
- Global defaults: `site_settings.default_seo_title/default_seo_description` (`site.py:19-20`)
- Page SEO: `cms_pages.seo_title/seo_description` (`cms_pages.py:29-30`)

Assessment:
- This split is correct.
- The issue is only that global SEO is mixed into a combined site settings/theme bucket.

### Header/Footer vs Identity

Current status:
- Header/Footer contain brand display toggles, not concrete brand identity.
- That is good.

References:
- Header brand display fields: `backend/app/models/header_nav.py:31-50`
- Footer brand display fields: `backend/app/models/footer.py:29-37`

Assessment:
- Keep the distinction between “what the brand is” and “how the shell displays it.”

### Site Profile vs Pages

Current status:
- Site Profile owns `default_pages_json` as starter intent.
- Pages own the persistent realized page rows.
- Orion converts profile proposal pages into `CmsPage` rows with nav metadata (`backend/app/services/orion/site_profile/_default_pages.py:39-69`).

Assessment:
- This is a healthy parent/realization boundary.
- Do not collapse them together.

## Direct answers to the specific questions

1. What does each current model own today?
- Covered in the model-by-model audit above.

2. Which fields are domain-clean and should stay where they are?
- `SiteProfile`: vocabulary/templates/default pages/setup questions/agent notes/localization.
- `CmsPage`: route/published/nav membership/page SEO/content.
- `HeaderNavSettings`: layout/nav/brand display/border.
- `FooterSettings`: layout/footer content/link display/border.
- `Asset`: concrete file metadata + concrete asset labels.
- `SiteSettings`: only theme and maybe SEO defaults are clean there.

3. Which fields appear to be in the wrong model?
- `SiteSettings.site_name`
- `SiteSettings.logo_path`
- `SiteSettings.site_name_font` is at least conceptually misplaced.

4. Where is there domain crossover between Site Profile and Site Settings?
- Setup ownership. Site Profile owns the site-type and starter structure, while Site Settings owns the concrete identity and theme. That splits one human setup concept into two backend domains too early.

5. Should site name/logo live in Site Profile, Site Settings, or a separate identity model?
- Best long-term: separate `SiteIdentity` model.
- Best minimal v2 product boundary: Site Profile/setup step owns identity conceptually.
- Best short-term implementation: keep storage in existing `site_settings` columns but expose/use it as identity data.

6. Should typography/theme live in Site Settings, Site Theme, or be split further?
- Conceptually: `SiteTheme`.
- Immediately in DB: keep in `site_settings` if you want minimal churn.
- Do not split further yet unless more theme complexity appears.

7. Should SEO defaults stay in Site Settings, move to a separate SEO model, or be handled another way?
- Conceptually: separate `SiteSeoDefaults` concern.
- Short term: keep the current columns in `site_settings`.
- Long term: new table only if SEO grows beyond title/description defaults.

8. Are Header/Footer correctly modeled as display configuration that consumes identity/theme/page data?
- Yes.

9. Are Pages correctly modeled as route/content/navigation/SEO ownership?
- Yes.

10. Are Assets correctly modeled relative to Site Profile vocabulary?
- Yes, mostly. Vocabulary belongs in Site Profile; concrete labels belong on Asset.

11. What is the cleanest minimal v2 model separation that avoids overbuilding?
- `SiteProfile`: site type + identity during setup + starter structure + vocabulary
- `SiteTheme`: theme only
- `SEO Defaults`: conceptual subsection/model
- `HeaderNavSettings`: display shell
- `CmsPage`: pages/nav membership/page SEO/content
- `Asset`: concrete assets
- `FooterSettings`: display shell + footer-authored content

12. What should we keep exactly as-is?
- `SiteProfile` stored fields
- `CmsPage` ownership
- `HeaderNavSettings`
- `FooterSettings`
- `Asset`
- The idea that Site Profile proposes starter pages and assets vocabulary

13. What should we rename/reframe without moving database fields yet?
- Reframe `site_settings` as implementation storage, not a user-facing domain.
- Reframe Step 02 from “Site Identity & Theme” to “Site Theme”.
- Reframe identity questions as part of Site Profile/setup.
- Reframe global SEO as “SEO Defaults”, not part of Theme.

14. What should eventually become a new model/table, if anything?
- Strongest candidate: `SiteIdentity`
- Possible later candidate: `SiteSeoDefaults`
- Optional candidate only if theme grows: `SiteTheme`

15. What migration path gives us better domain boundaries without breaking the current build?
- See minimal migration path below.

## Recommended v2 conceptual model

### `SiteProfile`
Purpose:
- Define what kind of site this is and generate the starter structure.

Owns conceptually:
- profile/type
- site identity during setup (`site_name`, logo intent/logo path)
- enabled templates
- default pages
- asset vocabulary
- localization
- setup questions / agent notes

Stored immediately:
- Keep current `site_profiles` fields as-is.
- Identity can still be compatibility-written elsewhere for now.

### `SiteTheme`
Purpose:
- Define the visual system only.

Owns conceptually:
- typography
- colors
- radius/layout tokens
- other global visual tokens

Current backing fields:
- `site_settings.primary_font`
- `site_settings.theme_json`

### `SiteSeoDefaults`
Purpose:
- Hold global search/share defaults for the site.

Owns conceptually:
- default title
- default description
- maybe later default image / social metadata

Current backing fields:
- `site_settings.default_seo_title`
- `site_settings.default_seo_description`

### `HeaderNavSettings`
Purpose:
- Configure top-of-site display behavior.

Consumes:
- site identity
- theme
- page nav data

### `CmsPage`
Purpose:
- Own public pages.

Owns:
- route
- publication
- nav membership/order/label
- page-specific SEO
- content

### `Asset`
Purpose:
- Own concrete uploaded media/content assets.

Consumes:
- Site Profile vocabulary

### `FooterSettings`
Purpose:
- Configure footer display and footer-authored content.

Consumes:
- site identity
- theme
- page links

## Minimal migration path

### Phase 0 — Accept the conceptual boundary
Do now:
- Accept that identity is not theme.
- Accept that Profile/setup should conceptually own identity.
- Accept that global SEO is adjacent to setup but not part of theme.

### Phase 1 — Product/UI/orchestration rename only
Do next:
- Rename the setup language so Step 01 covers profile + identity.
- Rename Step 02 to `Site Theme`.
- Stop asking users for name/logo/colors/SEO as one mixed blob.

No DB moves needed.

### Phase 2 — API/service compatibility boundary
Do after that:
- Introduce identity-shaped read/write contracts or service functions.
- Those contracts may still read/write `site_settings.site_name` and `site_settings.logo_path`.
- Keep one write path authoritative so multiple update surfaces do not drift.

### Phase 3 — Optional table split only if needed
Only if the compatibility layer becomes awkward:
- Add `site_identity`
- Maybe add `site_theme`
- Maybe add `site_seo`

Decision rule:
- Split only when product/API complexity justifies it, not because the conceptual model is cleaner on paper.

## What to keep exactly as-is

Keep exactly as-is for now:
- `backend/app/models/site_profile.py`
- `backend/app/models/cms_pages.py`
- `backend/app/models/header_nav.py`
- `backend/app/models/footer.py`
- `backend/app/models/asset.py`
- The current pattern where Site Profile defaults generate starter `CmsPage` rows (`backend/app/services/orion/site_profile/_default_pages.py:27-95`)
- The current global/page SEO split

## What to rename or reframe without moving fields yet

Rename/reframe:
- “Site Settings” -> internal/backing-store term only
- “Site Identity & Theme” -> `Site Theme`
- Step 01 `Site Profile` -> include identity in the user mental model
- “SEO in theme/setup blob” -> `SEO Defaults`

Practical reframes:
- `site_name` and `logo_path`: treat as identity compatibility fields
- `site_name_font`: treat as temporary brand presentation compatibility field
- `primary_font` + `theme_json`: treat as Site Theme
- `default_seo_*`: treat as SEO Defaults

## Do not overbuild yet

Do not do these yet:
- Do not create a universal settings engine.
- Do not create separate tables for every small concept.
- Do not create a separate nav/menu model until you actually need multiple menus, nested nav, or reusable external links.
- Do not create reusable taxonomy tables for roles/collections/categories yet.
- Do not split `content_json` out of Pages or Footer just because JSON is imperfect.
- Do not move asset categories into profile vocabulary unless the product proves categories must be controlled the same way roles/collections are.

The current codebase does not show a “too few tables” problem. It shows a “one table is named and used too generically” problem.

## Bottom-line recommendation

The cleanest minimal v2 is:
- Keep the existing tables.
- Keep `SiteProfile`, `CmsPage`, `HeaderNavSettings`, `FooterSettings`, and `Asset` largely as they are.
- Stop treating `site_settings` as one user-facing domain.
- Conceptually split it into Identity, Theme, and SEO Defaults.
- Let the setup flow treat identity as part of Site Profile/setup immediately, even if the first implementation still writes name/logo into existing `site_settings` columns.

That gets you much better domain boundaries for non-technical users without forcing a large rewrite.