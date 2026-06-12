# Orion Step 02 Site Config Reference Audit

## Current reference status

**Status: strong near-reference, but not yet a true clean reference implementation.**

Site Config is in much better shape than it was before this overhaul. It now behaves like the central owner of shared branding, typography, theme, layout, and SEO defaults, and Header/Footer are now cleanly consuming those defaults on read with optional local overrides.

That said, it is **not yet a true reference implementation** because there is still meaningful legacy compatibility drift in the Site Config backend contract, and there is still some admin-read ambiguity where inherited values are surfaced as if they were locally saved values.

If future domains copied Site Config today, they would copy a mostly good pattern plus a few transitional scars.

## What is strong

### 1. Domain ownership is now mostly correct

Site Config is clearly the owner of shared site defaults:
- identity in [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py):8-18,156-171
- shared theme fonts/colors/layout/radius in [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py):28-143
- shared SEO defaults in [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py):146-153

Header and Footer are now consumers with optional overrides rather than competing theme owners:
- Header inheritance is resolved in [backend/app/services/header_nav/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/header_nav/_serializers.py):47-70
- Footer inheritance is resolved in [backend/app/services/footer/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/footer/_serializers.py):44-60
- Query orchestration is minimal and clean in [backend/app/services/header_nav/queries.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/header_nav/queries.py):12-15 and [backend/app/services/footer/queries.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/footer/queries.py):12-15

This is the right architecture.

### 2. Fresh DB bootstrap behavior is finally coherent

The biggest structural win is that a fresh DB now gets a real Site Config theme baseline from backend storage, not just frontend fallback:
- [backend/app/services/site_config/_defaults.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/site_config/_defaults.py):6-73

That default is aligned with the frontend canonical default:
- [frontend/src/features/siteConfig/core/theme.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/core/theme.ts):20-60

And BaseLayout now uses the same canonical default object to seed `:root` before applying saved site overrides:
- [frontend/src/layouts/BaseLayout.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/layouts/BaseLayout.astro):69-93

This is the most important stability improvement in the whole domain.

### 3. Header/Footer GET inheritance is clean and minimal

The read-path rule is now the right one:
- Site Config persists shared defaults
- Header/Footer persist local overrides
- GET resolves effective values

Header resolution is minimal and focused only on overrideable style fields:
- `background_color`, `nav_font_family`, `nav_font_color`, `brand_font_color`, `nav_hover_color`, `border_color`
- [backend/app/services/header_nav/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/header_nav/_serializers.py):58-69

Footer resolution is likewise minimal:
- `background_color`, `text_color`, `border_color`
- [backend/app/services/footer/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/footer/_serializers.py):53-59

This is exactly the right read model for MWV.

### 4. Frontend default/theme layering is much healthier

The app now has one canonical site-theme fallback object and one place that turns it into CSS vars:
- [frontend/src/features/siteConfig/core/theme.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/core/theme.ts):112-180
- [frontend/src/layouts/BaseLayout.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/layouts/BaseLayout.astro):69-93

`global.css` is no longer carrying a second competing site theme default; it now mostly holds protected admin-only tokens:
- [frontend/src/styles/global.css](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/styles/global.css):10-30

That removes a major source of drift.

### 5. Site Config admin staging is much clearer than before

The dedicated fake preview layer is gone, and the page now behaves more like a draft-aware admin workspace:
- [frontend/src/features/siteConfig/admin/components/SitePage.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SitePage.astro):47-95
- [frontend/src/features/siteConfig/admin/controllers/displayController.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/controllers/displayController.ts):115-215

The staging message is explicit, and the final save button remains protected admin chrome:
- staged status copy in [frontend/src/features/siteConfig/admin/components/SitePage.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SitePage.astro):51-57
- protected final action in [frontend/src/components/admin/actions/Action.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/components/admin/actions/Action.astro):17-21

### 6. Theme card grouping is now much more understandable

The Theme card finally reflects the richer contract instead of presenting a flat color dump:
- field grouping metadata in [frontend/src/features/siteConfig/admin/forms/themeFields.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/forms/themeFields.ts):34-50
- grouped rendering in [frontend/src/features/siteConfig/admin/components/SiteThemeSection.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SiteThemeSection.astro):22-74

This is good reference-quality UX work.

## Must-fix before calling it a true reference

### 1. The backend contract still carries too much legacy dual-truth state

This is the biggest remaining reference-quality problem.

The new nested Site Config contract exists, but old compatibility fields are still first-class in too many places:
- legacy flat colors still live in [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py):87-99
- legacy `primary_font` still lives alongside `theme.fonts.*` in [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py):124-143
- `brand.site_name_font` still mirrors `theme.fonts.brand` in [backend/app/services/orion/site_config/apply.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/apply.py):36-45,111-121
- `proposal` still emits compatibility mirrors like `site_name_font`, `primary_font`, `nav_font` and also builds flat color mirrors in [backend/app/services/orion/site_config/proposal.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/proposal.py):241-260 and downstream color mirror assignment in the returned `SiteTheme`

This is understandable for migration, but it is **not reference-clean**. A future domain should not have to guess which field is canonical and which one is compatibility-only.

**Why this matters:** Site Config is now the domain most likely to be copied as the pattern for future shared-default domains. It should not teach “store the real thing and two compatibility shadows forever.”

### 2. Orion Site Config summary/proposal schema is still too transitional

The Orion-side schema still contains fields from multiple generations of the contract:
- `logo_preference`, `site_name_font`, `style_words`, `color_preferences`, `font_preference`, `corner_style` all still survive in [backend/app/schemas/orion/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/orion/site_config.py):37-75
- `OrionSiteProposal` still carries top-level font mirrors and `apply_mode` defaults to `patch` even though the main path is now effectively PUT-like: [backend/app/schemas/orion/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/orion/site_config.py):119-131
- patch-era schema is still present in `SitePatchField` and related patch proposal structures: [backend/app/schemas/orion/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/orion/site_config.py):154-191

That means the domain is operationally much cleaner than its declared Orion contract suggests.

**Reference rule:** the schemas should teach the architecture, not preserve every old idea indefinitely.

### 3. Admin GET semantics now blur inherited vs locally saved values

This is the main product semantics gap.

Header/Footer admin GET now return **effective resolved values**, not raw saved local values:
- [backend/app/api/endpoints/admin/header_nav.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/api/endpoints/admin/header_nav.py)
- [backend/app/api/endpoints/admin/footer.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/api/endpoints/admin/footer.py)
- resolved merge happens in [backend/app/services/header_nav/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/header_nav/_serializers.py):47-70 and [backend/app/services/footer/_serializers.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/footer/_serializers.py):44-60

That is good for rendering consistency, but it means the admin form can show inherited values in fields exactly like locally saved values. The Header summary already reflects that by showing `headerNav.nav_font_family` directly as “Font family” in [frontend/src/pages/admin/headerNav.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/pages/admin/headerNav.astro):33-39.

**Risk:** an admin can no longer easily tell “this is inherited from Site Config” versus “this is stored on Header Nav.”

This is acceptable for MWV, but it is **not a reference-quality admin semantics model** yet.

### 4. Site Config admin still has dead preview-era residue

The removed preview system left some dead or misleading leftovers:
- `previewDescription()` is unused in [frontend/src/features/siteConfig/admin/controllers/displayController.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/controllers/displayController.ts):43-49
- `previewThemeModeEl` is queried and updated, but the current Site Config page no longer renders such an element: [frontend/src/features/siteConfig/admin/controllers/displayController.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/controllers/displayController.ts):98-101,207-209 vs [frontend/src/features/siteConfig/admin/components/SitePage.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SitePage.astro):47-95
- several `data-preview-*` attributes remain in [frontend/src/features/siteConfig/admin/components/SitePage.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SitePage.astro):53-57 even though the dedicated preview block was removed

Not dangerous, but not reference-clean.

## Good next cleanup

### 1. Finish collapsing compatibility mirrors

Target cleanup:
- make `theme.fonts.*` the only canonical font storage
- make nested `theme.colors.page/header/footer/button` the only canonical color storage
- remove long-term reliance on `brand.site_name_font`, `theme.primary_font`, and flat `theme.colors.*` compatibility mirrors

Primary files:
- [backend/app/schemas/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/site_config.py)
- [backend/app/services/orion/site_config/proposal.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/proposal.py)
- [backend/app/services/orion/site_config/apply.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/apply.py)
- [frontend/src/features/siteConfig/core/theme.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/core/theme.ts)

### 2. Tighten the Orion Site Config contract to match the architecture

The summary/proposal/apply schemas should stop teaching old ideas as if they still matter equally.

Primary files:
- [backend/app/schemas/orion/site_config.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/schemas/orion/site_config.py)
- [backend/app/services/orion/site_config/summary_state.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/summary_state.py)

### 3. Add inherited-vs-local affordance to Header/Footer admin pages

Even a small UI hint would help a lot:
- “Inherited from Site Identity & Theme” when a field is currently effective but not locally stored
- or a subtle badge / helper copy / reset-to-inherit affordance

Current pages:
- [frontend/src/pages/admin/headerNav.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/pages/admin/headerNav.astro)
- [frontend/src/pages/admin/footer.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/pages/admin/footer.astro)

### 4. Remove dead preview remnants from Site Config admin

Files:
- [frontend/src/features/siteConfig/admin/controllers/displayController.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/controllers/displayController.ts)
- [frontend/src/features/siteConfig/admin/components/SitePage.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/components/SitePage.astro)

This is straightforward cleanup and will make the page easier to maintain.

## Optional later polish

### 1. Make `theme_configured` mean something stronger than “theme object exists”

The Site Config overview currently computes `theme_configured` as a simple truthy object check:
- [frontend/src/pages/admin/site.astro](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/pages/admin/site.astro):41-50
- [frontend/src/features/siteConfig/admin/controllers/displayController.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/admin/controllers/displayController.ts):51-60

Because `theme` always exists structurally, this flag is not very meaningful anymore. It works in practice because fresh defaults are now real, but the wording is less informative than it could be.

### 2. Improve color derivation sophistication later

The current proposal palette derivation is simple, deterministic, and good enough for MWV:
- [backend/app/services/orion/site_config/proposal.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/orion/site_config/proposal.py):34-46,151-238

That is fine for now. Later, if Site Config becomes a formal design-system authoring layer, contrast-aware derivation and richer token logic would be worth adding.

### 3. Consider a shared backend/frontend canonical default source later

Right now backend defaults and frontend defaults are aligned by hand and are currently in sync:
- backend: [backend/app/services/site_config/_defaults.py](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/backend/app/services/site_config/_defaults.py):6-73
- frontend: [frontend/src/features/siteConfig/core/theme.ts](/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/frontend/src/features/siteConfig/core/theme.ts):20-60

That is good enough, but there is still duplicate declaration. A later canonical source or generated snapshot would harden this further.

## Direct answers / final verdict

### Is Site Config now a clean owner of shared branding/theme/typography defaults?
**Mostly yes.** Architecturally yes; contract-wise not fully yet because legacy mirror fields still dilute the clarity.

### Are Header Nav and Footer correctly treated as consumers with optional overrides?
**Yes.** The GET inheritance pattern is clean, minimal, and appropriate for MWV. This is one of the strongest parts of the current design.

### Is fresh DB bootstrap behavior now correct?
**Yes.** This was a major prior weakness and is now fixed through backend-created Site Config defaults.

### Are saved-vs-draft semantics on the Site Config admin page clear enough?
**Good enough for MWV, not perfect as a reference.** The page copy is much improved, but there is still some stale preview-era code and some admin-field ambiguity in neighboring domains.

### Is Site Config strong enough to be the reference implementation for future shared-theme/staged domains?
**Not quite yet.** It is close.

### Final verdict
**Near-reference, but not true reference yet.**

If the team wants to call this the reference implementation, the minimum remaining work should be:
1. collapse legacy compatibility drift in Site Config schema/proposal/apply
2. tighten the Orion Site Config contract so it reflects the new ownership model cleanly
3. add a visible inherited-vs-local distinction to Header/Footer admin reads
4. remove dead preview-era leftovers from Site Config admin

Once those are done, Site Config should be strong enough to stand as the reference domain for future staged shared-default flows.
