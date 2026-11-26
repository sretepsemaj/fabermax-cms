---
kind: reference
domain: none
status: current
---

# Header Nav System Audit

Branch: `header-nav-components`

This is an audit/planning pass only. It documents the current Header Navigation system and recommends a safer public component/layout architecture. It does not refactor code, change behavior, alter backend contracts, commit, or push.

## 0. Implementation note: first public extraction/defaults pass

The first behavior-frozen extraction pass introduced a Header Nav-owned public entry component:

```text
frontend/src/features/headerNav/public/components/HeaderNav.astro
```

`BaseLayout.astro` now imports that Header Nav-owned entry directly. The old Pages-owned component remains only as a compatibility wrapper:

```text
frontend/src/features/pages/public/components/CmsHeaderNav.astro
```

Explicit current defaults now live in:

```text
frontend/src/features/headerNav/core/defaults.ts
```

That file centralizes the existing default settings and render-time fallback values/scales for header height, content width, brand text, logo height, nav text, link gap, border thickness, and mobile disclosure sizing. No layout preset semantics, mobile disclosure behavior, backend contracts, admin UI, or responsive breakpoint behavior were intentionally changed in this pass.

No Header Nav public subcomponents were extracted beyond the new public assembly boundary.

## 1. Current system map

### 1.1 Admin editing path

Entry point:

```text
frontend/src/pages/admin/headerNav.astro
```

Flow:

1. `/admin/headerNav` requires an admin session via `requireAdminOrRedirect(Astro)`.
2. The page loads translation namespaces for header, summary, options, layout, brand, navigation, border, and actions.
3. It loads:
   - Site Config through `loadAdminSiteConfig(Astro)`.
   - Header Nav settings through `loadAdminHeaderNavSettings(Astro)`.
4. It renders:
   - `AdminPageShell width="content"`.
   - `AdminPageHeader`.
   - success/error `AdminAlert` from redirect query params.
   - `AdminSummaryPanel` with site name, layout preset, sticky, show-site-name, font family, and border state.
   - `HeaderNavPage.astro` as the actual editor form.

Admin feature files:

```text
frontend/src/features/headerNav/admin/api.ts
frontend/src/features/headerNav/admin/ssr.ts
frontend/src/features/headerNav/admin/forms/headerNavForm.ts
frontend/src/features/headerNav/admin/forms/headerNavFields.ts
frontend/src/features/headerNav/admin/components/HeaderNavPage.astro
frontend/src/features/headerNav/admin/components/HeaderNavLayoutSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBrandSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavNavigationSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBorderSection.astro
```

Editor form structure:

```text
<form id="header_nav_form" method="POST" action="/admin/action/header-nav/save">
  AdminCard -> HeaderNavLayoutSection
  AdminCard -> HeaderNavBrandSection
  AdminCard -> HeaderNavNavigationSection
  AdminCard -> HeaderNavBorderSection
  AdminCard -> Save button + #status span
</form>
```

The admin UI is split into four real editing sections:

- Layout: `layout_preset`, `sticky`, `content_width`, `text_direction`, `header_height`.
- Brand: `show_site_name_with_logo`, `brand_font_size`, `brand_font_weight`, `brand_letter_spacing`, `brand_gap`, `brand_max_logo_height`.
- Navigation: `nav_font_family`, `nav_font_size`, `nav_font_weight`, `nav_text_transform`, `nav_letter_spacing`, `link_spacing`.
- Border: `show_bottom_border`, `border_thickness`.

Important current gap: the form parser also supports `background_color`, `brand_font_color`, `nav_font_color`, `nav_hover_color`, and `border_color`, but the current admin sections inspected in this pass do not render inputs for those fields. They are therefore contract/persistence capabilities more than visible admin controls in the current UI.

### 1.2 Admin save/update path

Entry point:

```text
frontend/src/pages/admin/action/header-nav/save.ts
```

Flow:

1. POST receives `FormData` from `#header_nav_form`.
2. `parseHeaderNavSettingsForm(form)` validates enum fields and converts select values into booleans/nullable strings.
3. `updateAdminHeaderNavSettings(payload, { apiBaseUrl, headers: { cookie } })` calls the backend.
4. Frontend API uses `PUT /admin/v1/header-nav`.
5. On success, the action redirects back to `/admin/headerNav` with:
   - `admin.header_nav.actions.saved`
   - `orion_header_nav_saved=1`
6. On failure, it redirects back with either the backend/error message or `admin.header_nav.actions.save_failed`.

Backend admin endpoint:

```text
backend/app/api/endpoints/admin/header_nav.py
```

Routes:

```text
GET /admin/v1/header-nav
PUT /admin/v1/header-nav
```

Both require admin auth. The `PUT` route accepts `HeaderNavUpdate`, calls `update_header_nav(db, payload)`, then reads back normalized settings via `get_header_nav(db)`.

### 1.3 Saved config path

Persistence model:

```text
backend/app/models/header_nav.py
```

The system stores one singleton row in table `header_nav`, primary key `id=1`.

Service files:

```text
backend/app/services/header_nav/commands.py
backend/app/services/header_nav/queries.py
backend/app/services/header_nav/_normalizers.py
backend/app/services/header_nav/_serializers.py
```

Flow:

1. `ensure_header_nav_row(db)` creates the singleton row if missing.
2. `update_header_nav(db, payload)` writes all supported fields onto the singleton row.
3. Blank string values are normalized to `None` by `blank_to_none`.
4. `get_header_nav(db)` loads the singleton row and Site Config.
5. `serialize_header_nav_with_site_defaults(settings, site_config)` returns saved Header Nav values with selected Site Config theme defaults filled in.

Site Config defaults currently fill:

- `background_color` from theme header bg.
- `nav_font_family` from theme nav font, falling back to primary font.
- `nav_font_color` from theme header text.
- `brand_font_color` from theme header text.
- `nav_hover_color` from theme header text.
- `border_color` from theme header border.

Important frontend behavior: `BaseLayout.astro` currently calls `inheritSiteThemeHeaderNavSettings(headerNav)` before rendering, which nulls `background_color`, `brand_font_color`, `nav_font_color`, `nav_hover_color`, and `border_color` so the public component inherits CSS variables such as `--site-color-header-bg`, `--site-color-header-text`, and `--site-color-header-border`. A rebuild must preserve this effective behavior or intentionally replace it with an equivalent token/default path.

### 1.4 Public rendering path

Public loading:

```text
frontend/src/layouts/public/ssr.ts
```

Flow:

1. `loadSiteConfig(Astro)` loads Site Config.
2. It attempts to load Header Nav via `getHeaderNavSettings({ apiBaseUrl })`.
3. If that fails, it logs a detailed `[public header-nav] fetch failed` error and uses `getDefaultHeaderNavSettings()`.
4. It loads published CMS pages and derives nav items with `deriveNavItemsFromCmsPages(pages)`.
5. It returns `{ site, headerNav, footer, navItems }` to `BaseLayout.astro`.

Admin layout loading uses the parallel path:

```text
frontend/src/layouts/admin/ssr.ts
```

It loads admin Site Config, admin Header Nav, admin Footer, and admin Pages, with defaults on Header Nav/Footer failures.

Global layout entrypoint:

```text
frontend/src/layouts/BaseLayout.astro
```

Flow:

1. Chooses admin or public layout loader depending on path.
2. Resolves Site Config theme and CSS variables.
3. Clears Header Nav color overrides via `inheritSiteThemeHeaderNavSettings` before render.
4. Renders `CmsHeaderNav.astro` before `<main>` on both public and admin pages, except auth is treated as public-loading path by the existing `isAdminPage` check.

Render component:

```text
frontend/src/features/pages/public/components/CmsHeaderNav.astro
```

This component currently acts as the Header Nav public assembly even though it lives under the Pages public feature. It:

- accepts `siteName`, `siteNameFont`, `logoPath`, `navItems`, and `headerNav`.
- derives inline styles through `deriveHeaderNavStyles(settings)`.
- resolves brand/logo visibility.
- filters nav items to `enabled`.
- chooses one desktop layout component from `layout_preset`.
- always renders the mobile layout plus one desktop layout.

Header Nav public files:

```text
frontend/src/features/headerNav/public/api.ts
frontend/src/features/headerNav/public/styles.ts
frontend/src/features/headerNav/public/layouts/mobile/MobileHeaderNav.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoSiteInlineSplitLayout.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoLeftLinksBelowSiteLeft.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoSiteCenterLinksBelowCenter.astro
frontend/src/features/headerNav/public/layouts/desktop/StackedCenteredLayout.astro
frontend/src/features/headerNav/public/layouts/desktop/types.ts
```

### 1.5 Nav item source path

Header Nav does not own page records. It renders nav candidates derived from Pages.

```text
frontend/src/features/pages/public/deriveNavItems.ts
```

Rules:

1. Keep pages where `published && show_in_nav`.
2. Sort by `nav_order` when numeric, else `Number.MAX_SAFE_INTEGER`.
3. Tie-break by `path`.
4. Map each page to:
   - `key`: `page.path || String(page.id)`
   - `enabled`: `true`
   - `label`: `page.nav_label || page.title || page.path`
   - `href`: `page.path || '/'`

## 2. Feature inventory to preserve

### Layout/config features

Preserve these persisted and rendered settings:

- `layout_preset` with exactly these current values:
  - `logo-site-inline-split`
  - `logo-left-links-below-site-left`
  - `logo-site-center-links-below-center`
  - `stacked-centered`
- `sticky` boolean.
- `header_height`: `compact`, `standard`, `tall`, `xtall`.
- `content_width`: `site`, `wide`, `full`.
- `text_direction`: `ltr`, `rtl`.
- `background_color` as nullable override/inheritance field.

Current CSS mappings to preserve unless intentionally migrated through tokens:

- `compact` -> `56px`
- `standard` -> `72px`
- `tall` -> `88px`
- `xtall` -> `104px`
- `content_width=site` -> max width `72rem`, padding `0 1rem`
- `content_width=wide` -> max width `90rem`, padding `0 1rem`
- `content_width=full` -> max width `100%`, padding `0 1.5rem`

### Brand/logo/name features

Preserve:

- Logo comes from Site Config `identity.logo_path`.
- Site name comes from Site Config `identity.site_name`.
- Header Nav controls display behavior, not brand source-of-truth.
- `show_site_name_with_logo` means show the site-name text when a logo also exists.
- If no logo exists, site-name text is shown when a site name exists, even if `show_site_name_with_logo` is false.
- Logo image uses `data-site-brand-logo`.
- Site-name text uses `data-site-brand-name`.
- Logo `alt` currently uses resolved site name.
- Brand link points to `/`.
- Brand styling fields:
  - `brand_font_size`: `sm`, `md`, `lg`, `xl` -> `1rem`, `1.25rem`, `1.5rem`, `1.75rem`.
  - `brand_font_weight`: `normal`, `medium`, `semibold`, `bold` -> `400`, `500`, `600`, `700`.
  - `brand_letter_spacing`: `narrow`, `normal`, `wide` -> `-0.01em`, `0em`, `0.08em`.
  - `brand_gap`: `tight`, `normal`, `wide` -> `6px`, `10px`, `16px` via `--header-nav-brand-gap`.
  - `brand_max_logo_height`: `sm`, `md`, `lg` -> `28px`, `36px`, `48px`.
  - `brand_font_color` nullable override/inheritance field.

### Navigation features

Preserve:

- Nav items are derived from Pages, not saved directly in Header Nav.
- Only published pages with `show_in_nav` render.
- `nav_order` controls order; path is the tie-breaker.
- `nav_label` is preferred over title/path.
- `enabled` nav items are filtered again in `CmsHeaderNav.astro`.
- Links render with `href` from page path.
- Link typography fields:
  - `nav_font_family` nullable override/inheritance field.
  - `nav_font_size`: `sm`, `md`, `lg` -> `0.875rem`, `1rem`, `1.125rem`.
  - `nav_font_weight`: `normal`, `medium`, `semibold`, `bold` -> `400`, `500`, `600`, `700`.
  - `nav_text_transform`: `none`, `uppercase`.
  - `nav_letter_spacing`: `narrow`, `normal`, `wide` -> `-0.01em`, `0em`, `0.08em`.
  - `link_spacing`: `tight`, `normal`, `wide` -> `12px`, `20px`, `32px`.
  - `nav_font_color` nullable override/inheritance field.
  - `nav_hover_color` nullable override/inheritance field.

Important note: `nav_hover_color` is currently persisted and defaulted, but no inspected public link CSS applies it on hover. Treat it as a contract field to preserve, but verify expected product behavior before implementing any visual change.

### Border/sticky features

Preserve:

- `show_bottom_border` controls whether a bottom border appears.
- `border_thickness`: `none`, `thin`, `medium`, `thick` -> `0px`, `1px`, `2px`, `3px`.
- `border_color` nullable override/inheritance field.
- Border only renders when `show_bottom_border` is true and resolved thickness is not `0px`.
- `sticky=true` maps to `class="sticky top-0 z-40"` on the header.
- `sticky=false` leaves the header in normal document flow.

### Defaults/fallbacks

Preserve:

- Backend singleton row auto-creation on first query.
- Public frontend default settings if `/public/v1/header-nav` fails.
- Admin layout default settings if admin Header Nav fetch fails.
- Normalization of unknown frontend values to safe defaults.
- Backend Pydantic enum validation for supported values.
- Site Config token inheritance through `--site-*` variables.

## 3. Public architecture recommendation

The current system is close to the right domain split, but the public assembly boundary is blurry because the main public component is named and located as a Pages component:

```text
frontend/src/features/pages/public/components/CmsHeaderNav.astro
```

Recommended target layering:

### 3.1 Shared public primitives

Location:

```text
frontend/src/components/public/
```

Own only small, domain-neutral pieces that are useful outside Header Nav. Good candidates:

- `PublicContainer` or reuse existing `components/ui/Container` if it can express public width/padding without header-specific semantics.
- A generic `BrandMark` only if footer or other public areas truly share the same logo/name rendering needs.
- A generic `NavLinkList` only if footer/nav-like areas need the same accessible list/link rendering and style hooks.
- A generic `DisclosureNav` only if more than Header Nav will need no-JS disclosure behavior.

Do not put layout presets, header height, sticky behavior, logo-lane sizing, menu icon animation, page-derived nav rules, or Header Nav config mapping into shared public primitives.

### 3.2 Header-nav-specific public components

Location:

```text
frontend/src/features/headerNav/public/components/
```

Recommended components:

```text
HeaderNav.astro                 # public domain assembly, replacing/moving CmsHeaderNav role
HeaderNavBrand.astro            # logo/site-name rendering rules
HeaderNavLinks.astro            # header-specific nav list/link rendering
HeaderNavMobileDisclosure.astro # current details/summary mobile behavior
HeaderNavFrame.astro            # header element, sticky, dir, border/background/min-height
```

These should own Header Nav semantics and keep public rendering separate from admin logic.

### 3.3 Header-nav-specific layout families

Location:

```text
frontend/src/features/headerNav/public/layouts/
```

Keep layout family components domain-specific. They should compose the Header Nav components and shared primitives, not duplicate brand/link markup manually in each file.

Target shape:

```text
layouts/desktop/InlineSplitLayout.astro
layouts/desktop/SideLogoStackedContentLayout.astro
layouts/desktop/CenteredBrandLinksBelowLayout.astro
layouts/desktop/StackedCenteredLayout.astro
layouts/mobile/MobileDisclosureLayout.astro
```

The exact filenames can vary, but the important rule is that the layout files express structure only. Brand/link details should be delegated.

### 3.4 Config-to-layout mapping

Keep this in Header Nav core/public code:

```text
frontend/src/features/headerNav/core/layoutPresets.ts
frontend/src/features/headerNav/public/styles.ts
```

Recommended split:

- `core/types.ts`: shared admin/public contracts.
- `core/layoutPresets.ts`: supported preset vocabulary and metadata.
- `core/presets.ts`: enum-to-CSS scale mappings, or migrate to a clearer `core/scales.ts`.
- `public/styles.ts`: mapping from normalized Header Nav settings to public style variables/objects.
- `public/layoutResolver.ts`: maps `layout_preset` to a layout family component/key.

Do not let `BaseLayout.astro` become the long-term owner of header-specific inheritance rules. Move `inheritSiteThemeHeaderNavSettings` or its replacement into Header Nav public/core code so the token inheritance contract is visible beside the renderer.

## 4. Layout-family recommendation

The current four presets imply four real desktop structural families. They are not just micro-variants; each has a different brand/nav structure.

### Family A: inline split

Current preset:

```text
logo-site-inline-split
```

Current component:

```text
LogoSiteInlineSplitLayout.astro
```

Structure:

- Desktop only at `md` and up.
- Grid with brand area on the left and nav on the right.
- Brand is logo + optional site name in one inline row.
- Nav is right-aligned and intended to stay on one line (`whitespace-nowrap`).

Recommended family name: `InlineSplitLayout`.

### Family B: side logo with stacked title/nav content

Current preset:

```text
logo-left-links-below-site-left
```

Current component:

```text
LogoLeftLinksBelowSiteLeft.astro
```

Structure:

- Desktop only at `md` and up.
- Two-column grid: fixed-ish logo lane and flexible content lane.
- Logo sits in a full-height left lane.
- Site name and links stack in the right lane, left aligned.
- Nav links can wrap.

Recommended family name: `SideLogoStackedContentLayout` or `LogoLaneStackedContentLayout`.

### Family C: centered brand with links below

Current preset:

```text
logo-site-center-links-below-center
```

Current component:

```text
LogoSiteCenterLinksBelowCenter.astro
```

Structure:

- Desktop only at `md` and up.
- Centered column.
- Logo and site name appear together in an inline centered brand row.
- Nav is centered below.
- Adds extra vertical room using `min-height: calc(var(--header-nav-height) + 2.5rem)`.

Recommended family name: `CenteredBrandLinksBelowLayout`.

### Family D: stacked centered

Current preset:

```text
stacked-centered
```

Current component:

```text
StackedCenteredLayout.astro
```

Structure:

- Desktop only at `md` and up.
- Centered column.
- Logo, site name, and nav stack vertically.
- Nav renders only if there are enabled nav items.

Recommended family name: `StackedCenteredLayout`.

### Mobile family

Current mobile behavior is one shared family for all presets:

```text
MobileHeaderNav.astro
```

Structure:

- Visible below `md` via `md:hidden`.
- Uses native `<details>`/`<summary>` disclosure.
- Brand row plus menu icon in summary.
- Vertical nav list appears inside details when open.

Recommended family name: `MobileDisclosureLayout`.

Do not invent separate mobile drawer/overlay families yet. There is no current drawer/overlay implementation to preserve.

## 5. Responsive behavior preservation

### Small screens: below Tailwind `md`

Current behavior:

- Mobile layout is visible with `class="md:hidden"` on the `<details>` element.
- Desktop layouts are hidden because each desktop component starts with `hidden ... md:*` classes.
- Menu toggle is native HTML `<details>/<summary>`, not JavaScript.
- The summary row contains brand link on the left and a two-line menu icon on the right.
- Opening details rotates the two menu-icon bars into an X via CSS:
  - `details[open] .menu-icon span:nth-child(1)` rotates `45deg`.
  - `details[open] .menu-icon span:nth-child(2)` rotates `-45deg`.
- Mobile nav links render vertically with `flex flex-col gap-2` and each link is `block w-full py-2`.
- The mobile brand anchor uses a grid layout with a `6rem` logo column and `minmax(0,1fr)` text column.

CSS-only vs JS:

- Toggle open/close: native browser details behavior, no JS.
- Menu icon animation: CSS only.
- Breakpoint switch: Tailwind CSS classes only.

Preserve carefully:

- Do not replace `<details>/<summary>` without matching keyboard/accessibility behavior.
- Keep summary marker suppression (`summary::-webkit-details-marker` and `list-style: none`) if using summary.
- Keep brand/logo sizing stable, especially the mobile `6rem` logo lane.
- Keep mobile and desktop mutually exclusive at `md`; accidental overlap would render two navs.

### Medium screens: Tailwind `md` boundary

Current behavior:

- `md` is the exact switch point.
- At `md` and above, mobile details is hidden and exactly one desktop layout is displayed.
- Desktop nav may wrap in most below/stacked layouts, but the inline split layout uses `whitespace-nowrap` on the link list.

Risks at this size:

- Inline split can overflow if there are many nav items because it is intentionally nowrap.
- Centered layouts add vertical height/gap; changing height math can shift content.
- Logo sizing and header height interact tightly with `--header-nav-height`.

### Large screens

Current behavior:

- Header root is full width.
- Inner container max width depends on `content_width`:
  - site: `72rem`
  - wide: `90rem`
  - full: `100%`
- Container remains centered with `margin: 0 auto`.
- Header has min-height from `--header-nav-height`.
- Sticky applies at all viewport sizes when enabled.
- `dir` on `<header>` uses `text_direction` and applies to both mobile and desktop.

CSS-only vs JS:

- Sticky behavior is CSS (`position: sticky`) only.
- Layout switching is CSS only.
- No client-side JS participates in responsive switching.

Could break during rebuild if careless:

- Moving the breakpoint from `md` would change mobile/desktop behavior.
- Rendering desktop and mobile from different data paths could create inconsistent nav item filtering.
- Converting inline styles to CSS classes without preserving CSS variable fallback behavior could break theme inheritance.
- Removing `dir` from the root header would regress RTL support.
- Moving sticky to the inner container instead of the header could change stacking/scroll behavior.
- Ignoring `content_width=full` padding difference would change full-width layout feel.

## 6. Shared vs domain-specific split

### Should become shared public primitives/patterns

Only extract these if a second real consumer exists or the primitive is obviously domain-neutral:

- Centered public container width/padding primitive.
- Generic brand mark rendering if Footer and Header Nav align on logo/name needs.
- Generic nav/link list primitive if Footer and Header Nav share enough structure.
- Generic public disclosure primitive if another public component needs no-JS open/close behavior.
- Token-consuming low-level link/button styles through existing `components/ui/Button.astro` and token system where appropriate.

### Should stay Header Nav-specific

Keep these in `frontend/src/features/headerNav/public/`:

- Header root/frame semantics.
- Sticky behavior.
- Header height scale.
- Header content width mapping if it remains header-specific.
- `layout_preset` resolver.
- Desktop layout families.
- Mobile Header Nav disclosure layout.
- Menu icon shape/animation.
- Brand display rules specific to header (`show_site_name_with_logo`, logo-only vs text fallback).
- Header-specific nav item filtering/rendering choices.
- Header-specific style derivation from Header Nav settings.
- Any future use of `nav_hover_color`.

### Should stay outside Header Nav

- Actual page records, publish state, `show_in_nav`, `nav_order`, and `nav_label` belong to Pages.
- Site name, logo path, logo alt/text defaults, and theme tokens belong to Site Config.
- Admin page shell/card/field wrappers belong to `components/admin`, not Header Nav.
- Backend singleton persistence should remain in `backend/app/services/header_nav` and not move into Orion.

## 7. Risks and migration strategy

### Highest-risk rebuild areas

1. Theme/default inheritance drift
   - Backend fills header colors/fonts from Site Config, but `BaseLayout.astro` nulls several fields before rendering so CSS variables win.
   - Rebuilding without understanding this can either freeze old persisted/default colors or bypass Site Config theme changes.

2. Mobile behavior regression
   - Current mobile menu is JS-free and depends on native details/summary plus CSS marker/menu-icon rules.
   - Replacing it with custom JS increases risk and is unnecessary for the first pass.

3. Breakpoint overlap or gap
   - Mobile is `md:hidden`; desktop is `hidden ... md:*`.
   - A rebuild can accidentally show both navs or neither at the `md` boundary.

4. Layout preset semantic drift
   - The four current presets correspond to real structures, not just alignment props.
   - Flattening them into too-generic flags can lose logo-lane, below-links, centered, and stacked behaviors.

5. Brand visibility edge cases
   - `show_site_name_with_logo=false` still shows the site name when no logo exists.
   - Losing this fallback could leave a header with no visible brand.

6. Pages/Header Nav ownership confusion
   - Pages owns which nav items exist and whether they are shown in navigation.
   - Header Nav owns how navigation is displayed.
   - Do not introduce nav item editing or page creation in a public Header Nav rebuild.

7. Contract fields with no current visible admin controls
   - `background_color`, `brand_font_color`, `nav_font_color`, `nav_hover_color`, and `border_color` exist in contracts/persistence/style derivation.
   - Treat them as preserved contract fields even if the current admin page does not expose inputs.

8. Inline styles and CSS variable conversion
   - `deriveHeaderNavStyles` emits inline style strings today.
   - Moving to classes/CSS variables is desirable, but must preserve exact fallback values and token hooks.

### Safest migration order

1. Document and test the current behavior before code changes.
   - Snapshot public header HTML/classes for each layout preset.
   - Include mobile and desktop viewport checks.
   - Include sticky on/off and logo/no-logo cases.

2. Move the public assembly boundary without changing markup.
   - Create `frontend/src/features/headerNav/public/components/HeaderNav.astro` as a mechanical move/copy of the current `CmsHeaderNav.astro` role.
   - Keep the old import as a compatibility wrapper temporarily if needed.
   - Do not alter layout markup in this pass.

3. Extract Header Nav-specific subcomponents one at a time.
   - Brand rendering first.
   - Link list rendering second.
   - Header frame/sticky/container third.
   - Keep generated HTML/classes/styles equivalent.

4. Normalize layout family names after extraction.
   - Rename files only when component boundaries are stable.
   - Keep `layout_preset` values unchanged because they are persisted data.

5. Move inheritance/default logic into Header Nav public/core code.
   - Replace the `BaseLayout.astro` local `inheritSiteThemeHeaderNavSettings` with a named Header Nav helper.
   - Preserve current behavior exactly before changing policy.

6. Only then consider improving style mapping.
   - Convert inline style maps to CSS variables/classes if useful.
   - Preserve current scale values and fallback token names.

7. Add/adjust tests around contracts and rendering.
   - Backend: preserve admin/public header nav endpoint behavior.
   - Frontend: layout resolver and style derivation unit tests if the project has a pattern for them.
   - Manual: `/admin/headerNav`, public pages, mobile nav open/close, sticky header.

## 8. Recommended next architecture

Target public tree:

```text
frontend/src/features/headerNav/public/
  api.ts
  styles.ts
  layoutResolver.ts
  components/
    HeaderNav.astro
    HeaderNavFrame.astro
    HeaderNavBrand.astro
    HeaderNavLinks.astro
    HeaderNavMobileDisclosure.astro
  layouts/
    desktop/
      InlineSplitLayout.astro
      SideLogoStackedContentLayout.astro
      CenteredBrandLinksBelowLayout.astro
      StackedCenteredLayout.astro
      types.ts
    mobile/
      MobileDisclosureLayout.astro
```

Target responsibility split:

- `HeaderNav.astro`: orchestration only; accepts site identity, nav items, settings; normalizes render inputs; chooses mobile + desktop layout.
- `HeaderNavFrame.astro`: `<header>`, `dir`, sticky class, root style variables, container width/padding.
- `HeaderNavBrand.astro`: logo/name display rules and brand link.
- `HeaderNavLinks.astro`: nav list/link rendering, aria label, enabled nav items.
- Desktop layout files: structural composition only.
- Mobile layout file: details/summary disclosure behavior and mobile structure.
- `styles.ts`: settings-to-style/token mapping.
- `layoutResolver.ts`: preset-to-layout-family mapping.

Keep shared public primitives minimal. The Header Nav public system should consume shared tokens and primitives, but it should not prematurely turn every header-specific behavior into a global abstraction.

## 9. Evidence reviewed

Workflow docs:

```text
orion/workflows/header-nav-polish-plan.md
orion/workflows/component-system-plan.md
orion/workflows/admin-ui-ownership-plan.md
```

Admin/frontend files:

```text
frontend/src/pages/admin/headerNav.astro
frontend/src/pages/admin/action/header-nav/save.ts
frontend/src/features/headerNav/admin/api.ts
frontend/src/features/headerNav/admin/ssr.ts
frontend/src/features/headerNav/admin/forms/headerNavForm.ts
frontend/src/features/headerNav/admin/forms/headerNavFields.ts
frontend/src/features/headerNav/admin/components/HeaderNavPage.astro
frontend/src/features/headerNav/admin/components/HeaderNavLayoutSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBrandSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavNavigationSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBorderSection.astro
```

Public/frontend files:

```text
frontend/src/features/headerNav/core/types.ts
frontend/src/features/headerNav/core/normalize.ts
frontend/src/features/headerNav/core/presets.ts
frontend/src/features/headerNav/core/layoutPresets.ts
frontend/src/features/headerNav/public/api.ts
frontend/src/features/headerNav/public/styles.ts
frontend/src/features/headerNav/public/layouts/mobile/MobileHeaderNav.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoSiteInlineSplitLayout.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoLeftLinksBelowSiteLeft.astro
frontend/src/features/headerNav/public/layouts/desktop/LogoSiteCenterLinksBelowCenter.astro
frontend/src/features/headerNav/public/layouts/desktop/StackedCenteredLayout.astro
frontend/src/features/pages/public/components/CmsHeaderNav.astro
frontend/src/features/pages/public/deriveNavItems.ts
frontend/src/layouts/BaseLayout.astro
frontend/src/layouts/public/ssr.ts
frontend/src/layouts/admin/ssr.ts
```

Backend files:

```text
backend/app/models/header_nav.py
backend/app/schemas/header_nav.py
backend/app/api/endpoints/admin/header_nav.py
backend/app/api/endpoints/public/header_nav.py
backend/app/services/header_nav/commands.py
backend/app/services/header_nav/queries.py
backend/app/services/header_nav/_normalizers.py
backend/app/services/header_nav/_serializers.py
```
