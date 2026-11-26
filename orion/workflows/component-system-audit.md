---
kind: reference
domain: none
status: current
---

# Component System Audit

## 1. Purpose

This is a pre-rebuild audit of the current component, theme, and token situation before starting the next component-system rebuild for admin and public UI.

This is documentation only. It does not refactor components, redesign Site Config, migrate Media, start the component-system implementation, or create the final build plan.

The goal is to make the current state clear enough to decide what should later become:

- theme tokens
- shared UI primitives
- admin patterns
- public patterns
- domain-specific assemblies

## 2. Current folder structure

### `frontend/src/components`

Current files:

```text
frontend/src/components/admin/actions/Action.astro
frontend/src/components/admin/alerts/Alert.astro
frontend/src/components/admin/cards/Card.astro
frontend/src/components/admin/cards/SummaryPanel.astro
frontend/src/components/admin/fields/ColorField.astro
frontend/src/components/admin/fields/Field.astro
frontend/src/components/admin/fields/Input.astro
frontend/src/components/admin/fields/Select.astro
frontend/src/components/admin/fields/Textarea.astro
frontend/src/components/admin/fields/ToggleRow.astro
frontend/src/components/admin/layout/PageHeader.astro
frontend/src/components/admin/layout/Section.astro
frontend/src/components/admin/layout/Toolbar.astro
frontend/src/components/ui/BtnLk.astro
frontend/src/components/ui/Container.astro
frontend/src/components/ui/Panel.astro
```

There is no `frontend/src/components/public` folder currently. Public page rendering mostly lives under feature/template folders, especially:

```text
frontend/src/features/pages/sections/public/PageSectionsRenderer.astro
frontend/src/features/pages/templates/*/sections/public/*.astro
frontend/src/features/pages/public/components/*.astro
frontend/src/features/footer/public/components/*.astro
```

The current shared component tree is therefore admin-heavy, with a very small generic `ui` folder and no explicit public primitive layer yet.

### `frontend/src/components/admin`

The admin component folder already contains a useful starter set:

- `cards/Card.astro`
- `cards/SummaryPanel.astro`
- `fields/Field.astro`
- `fields/Input.astro`
- `fields/Select.astro`
- `fields/Textarea.astro`
- `fields/ColorField.astro`
- `fields/ToggleRow.astro`
- `layout/PageHeader.astro`
- `layout/Section.astro`
- `layout/Toolbar.astro`
- `actions/Action.astro`
- `alerts/Alert.astro`

These are used across Site Config, Header Nav, Footer, Site Profile, Media, and admin pages. They are a healthy foundation, but they are not yet comprehensive enough for the Pages section editor.

### `frontend/src/components/public`

This folder does not exist. Public-facing reusable patterns are currently embedded in feature components and page-section renderers rather than collected as shared public primitives.

The closest current public building blocks are:

- `frontend/src/components/ui/Container.astro`
- `frontend/src/components/ui/Panel.astro`
- `frontend/src/components/ui/BtnLk.astro`
- `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
- template-owned public section components under `frontend/src/features/pages/templates/*/sections/public/`
- `CmsHeaderNav.astro` and `CmsFooter.astro`

### `frontend/src/components/ui`

Current files:

```text
frontend/src/components/ui/BtnLk.astro
frontend/src/components/ui/Container.astro
frontend/src/components/ui/Panel.astro
```

This folder looks older and less aligned than the admin components. `Container` is used by `pages/index.astro` and `pages/admin/index.astro`; `BtnLk` is used by `pages/index.astro`. `Panel` appears to have no active import in the searched frontend references.

`Panel` and `BtnLk` use legacy-looking variables such as `--panel`, `--txt`, and `--bd`, while the active Site Config theme flow emits `--site-*` variables. That makes `components/ui` confusing as a foundation for the rebuild unless it is renamed, updated, or retired.

## 3. Classification of current components

### Likely primitives

These are small enough to become stable shared primitives after token alignment:

- `components/admin/fields/Field.astro`
  - Label/help wrapper.
  - Good primitive shape.
- `components/admin/fields/Input.astro`
  - Uses admin field tokens.
  - Good candidate for shared admin input primitive.
- `components/admin/fields/Textarea.astro`
  - Same pattern as Input.
- `components/admin/fields/Select.astro`
  - Same pattern, plus density support.
- `components/admin/fields/ToggleRow.astro`
  - Useful boolean row primitive, though visual treatment is minimal.
- `components/admin/fields/ColorField.astro`
  - Domain-ish field primitive for color picker + text input.
- `components/admin/cards/Card.astro`
  - Basic admin card shell.
- `components/admin/alerts/Alert.astro`
  - Status primitive with admin status tokens.
- `components/admin/layout/Section.astro`
  - Simple grouped section wrapper.
- `components/admin/layout/Toolbar.astro`
  - Reusable toolbar shell.

### Admin patterns

These are more pattern-level than primitive-level:

- `components/admin/layout/PageHeader.astro`
  - Admin page title/back-link pattern.
  - Currently uses hardcoded slate colors instead of theme/admin tokens.
- `components/admin/cards/SummaryPanel.astro`
  - Reusable summary/grid pattern used by Site Config-adjacent admin pages.
  - It has a Site Config-specific data attribute escape hatch: `data-site-config-summary-value`.
- `components/admin/actions/Action.astro`
  - Save/apply action row pattern.
  - Useful, but currently hardcodes slate button colors instead of using button/admin action tokens.

### Public patterns

Current public patterns are mostly not under `components/public`:

- `features/pages/sections/public/PageSectionsRenderer.astro`
  - Public page-section wrapper/dispatcher.
  - Uses alternating section background on `.page-sections-v1 > section:nth-child(even)`.
- `features/pages/templates/home/sections/public/HeroSection.astro`
- `features/pages/templates/home/sections/public/ImageLinkTextSection.astro`
- `features/pages/templates/content/sections/public/ContentHeroSection.astro`
- `features/pages/templates/content/sections/public/RichTextSection.astro`
- `features/pages/templates/content/sections/public/ImageLinkTextSection.astro`
- `features/pages/templates/contact/sections/public/ContactIntroSection.astro`
- `features/pages/templates/contact/sections/public/ContactDetailsSection.astro`
- `features/pages/templates/contact/sections/public/ContactFormBlockSection.astro`

These contain repeated section shell, container, text, image, and button patterns that should later become public building blocks.

### Domain-specific assemblies

These should probably stay feature/domain-owned, while consuming shared primitives later:

- `features/pages/sections/admin/PageSectionsEditor.astro`
- `features/pages/sections/admin/SectionLibraryShell.astro`
- `features/pages/sections/admin/SectionEditorShell.astro`
- `features/pages/sections/admin/SectionActions.astro`
- `features/pages/sections/admin/pageSectionsEditorClient.ts`
- template-owned section registries/defaults/admin/public implementations under `features/pages/templates/*/sections/`
- `features/media/images/admin/components/ImagePathPicker.astro`
- Site Config card components under `features/siteConfig/admin/components/`
- Header Nav/Footer/Media page assemblies

The page-section editor is a domain assembly. It should not become a low-level component primitive, but it should use shared card, field, action row, image field, and section-list primitives later.

### Duplicate/confusing/misleading

- `components/ui/Panel.astro`
  - Uses `--panel`, `--txt`, `--bd`, which are not part of the current Site Config emitted token set.
  - Appears unused in active references.
- `components/ui/BtnLk.astro`
  - Name is abbreviated and unclear.
  - Uses `--txt` rather than `--site-color-*` tokens.
  - Looks like an old public button/link primitive, but it is not aligned with current public section buttons.
- `components/ui/Container.astro`
  - Usable, but hardcodes `max-w-4xl p-10` instead of using current `--site-container-width` / `--site-content-width` token flow.
- `components/admin/actions/Action.astro`
  - Singular name is misleading for a row that contains an action button and status text.
  - Hardcoded slate colors bypass active button/admin tokens.
- `components/admin/layout/PageHeader.astro`
  - Uses hardcoded slate colors while most other admin pieces use theme/admin tokens.
- `components/admin/cards/SummaryPanel.astro`
  - General name, but contains `data-site-config-summary-value`, which is Site Config-specific.
- `features/pages/sections/admin/SectionListViewer.astro`
  - Looks like an active shared section-list component but is not imported by `PageSectionsEditor`; similar list markup is now embedded in `SectionEditorShell.astro`.
  - Likely stale or removable later after confirming no references.

### Dead or likely removable later

- `components/ui/Panel.astro`
  - No active import found in the searched frontend source and uses legacy tokens.
- `features/pages/sections/admin/SectionListViewer.astro`
  - Present but not used by the active `PageSectionsEditor` path.
  - Duplicates list-summary logic in `SectionEditorShell.astro`.

These should not be removed during this audit pass. They are candidates for a small cleanup or first component-system slice after confirmation.

## 4. Token/theme flow audit

### Where Site Config affects styling now

Site Config theme data flows through:

```text
frontend/src/features/siteConfig/core/types.ts
frontend/src/features/siteConfig/core/theme/defaults.ts
frontend/src/features/siteConfig/core/theme/resolver.ts
frontend/src/features/siteConfig/core/theme/styleVars.ts
frontend/src/layouts/BaseLayout.astro
frontend/src/styles/global.css
```

Current flow:

1. `BaseLayout.astro` loads Site Config through admin or public SSR loaders.
2. `resolveSiteTheme(siteConfig.theme)` resolves theme input into a complete `ResolvedSiteTheme`.
3. `siteThemeStyleVars(resolvedTheme)` serializes the resolved theme into CSS custom properties.
4. `<html lang="en" style={themeVars}>` applies the runtime theme variables.
5. A global root fallback is written with `DEFAULT_SITE_THEME`:
   - `<style is:global set:html={`:root { ${defaultThemeVars}; }`}></style>`
6. `global.css`, header/footer, admin components, and public sections consume those variables.

### Current emitted Site Config variables

`siteThemeStyleVars()` emits:

```text
--site-font-body
--site-font-heading
--site-font-siteName
--site-font-nav
--site-color-bg
--site-color-panel
--site-color-text
--site-color-text-muted
--site-color-border
--site-color-border-soft
--site-color-header-bg
--site-color-header-text
--site-color-header-border
--site-color-footer-bg
--site-color-footer-text
--site-color-footer-border
--site-color-button-bg
--site-color-button-bg-hover
--site-color-button-text
--site-color-button-text-hover
--site-container-width
--site-content-width
--site-radius-card
--site-radius-button
--site-radius-input
```

Admin-only status/control variables live in `global.css` under `:root`:

```text
--admin-color-error-*
--admin-color-success-*
--admin-color-warning-*
--admin-color-danger-*
--admin-color-focus-ring
--admin-color-disabled-*
--admin-color-field-*
```

### What public uses

Public sections already use many Site Config variables:

- `--site-container-width`
- `--site-content-width`
- `--site-color-text`
- `--site-color-text-muted`
- `--site-color-border-soft`
- `--site-color-panel`
- `--site-color-button-*`
- `--site-radius-button`
- `--site-radius-card`

This is healthy. Public section rendering is already closer to the future token model than the older `components/ui` folder.

### What admin uses

Admin components use a mix:

- Site Config variables for card/panel/text/radius:
  - `--site-color-panel`
  - `--site-color-text`
  - `--site-color-text-muted`
  - `--site-color-border-soft`
  - `--site-radius-card`
  - `--site-radius-input`
- Admin-only field/status tokens:
  - `--admin-color-field-*`
  - `--admin-color-error-*`
  - `--admin-color-success-*`
  - `--admin-color-warning-*`
- Hardcoded Tailwind/slate/white/border utilities in some shared admin and section editor components.

The admin currently inherits a lot from public Site Config. That may be acceptable for this CMS, but the component rebuild should make the boundary explicit: which tokens are site/public theme tokens, which are protected-admin shell tokens, and which admin controls intentionally mirror the site theme.

### What is hardcoded

Common hardcoded styles include:

- `bg-white`
- `text-slate-950`, `text-slate-700`, `text-slate-600`
- `bg-slate-950`, `hover:bg-slate-800`
- `rounded border px-3 py-2`
- `rounded-md`
- `border-red-200`, `text-red-700`
- fixed spacing such as `px-6 py-20`, `p-4`, `gap-4`, `max-w-4xl`
- fixed public type scale classes such as `text-4xl`, `md:text-5xl`, `leading-8`

Some hardcoding is fine for layout rhythm, but repeated hardcoded control/card styles are exactly what the component rebuild should extract.

### Missing or inconsistent theme flow

- `components/ui/Panel.astro` and `components/ui/BtnLk.astro` use legacy `--panel`, `--txt`, and `--bd` variables instead of current `--site-*` variables.
- `pages/admin/auth.astro` also uses `--panel`, `--txt`, `--bd`, and `--bg` directly.
- There is no emitted `--site-color-bg-soft`, but several section components use `var(--site-color-bg-soft)`. Unless this is defined elsewhere at runtime, that variable is missing from the Site Config resolver/style-var output.
- `PageHeader` and `Action` bypass the current token system with slate colors.
- `SectionLibraryShell`, `SectionEditorShell`, and the template-owned section editors use raw `rounded border px-3 py-2` controls instead of `AdminInput`, `AdminSelect`, `AdminField`, or a future section field primitive.
- Public button/link styling is repeated in section renderers instead of flowing through a public button/link primitive.

## 5. Pages section-system usage audit

The active Pages section system is under:

```text
frontend/src/features/pages/sections/
frontend/src/features/pages/templates/home/sections/
frontend/src/features/pages/templates/content/sections/
frontend/src/features/pages/templates/contact/sections/
```

This matches the previous Pages rebuild direction: shared section engine plus template-owned registries/defaults/admin/public implementations.

### Repeated admin UI the section system manually builds

The Pages section editor currently hand-builds these patterns:

- section picker card shell
- section editor card shell
- section summary cards/list rows
- active/selected card state
- move/delete action rows
- layout select controls
- label + input/textarea/select rows
- image field groups
- image click-target/link field groups
- primary/secondary action field groups
- empty state panel
- small status chips for image/link state
- layout preview/wireframe

Some of those patterns also exist as admin primitives already (`AdminField`, `AdminInput`, `AdminSelect`, `AdminCard`, `AdminActions`), but the section editor does not consistently use them.

### Admin components worth extracting from Pages later

- `AdminCardShell` or strengthened `AdminCard`
- `AdminFieldGroup`
- `AdminInput`, `AdminTextarea`, `AdminSelect` usage inside section editors
- `AdminActionRow` / `AdminButton` variants
- `AdminEmptyState`
- `AdminStatusChip`
- `AdminSummaryCard`
- `SectionPickerCard`
- `SectionSummaryCard`
- `SectionEditorPanel`
- `ImageFieldGroup` / `ImagePickerField`
- `ActionLinkFields` for CMS-page/external links

### Public wrappers/patterns worth extracting

Public section renderers repeat these patterns:

- full-width section wrapper: `w-full px-6 py-*`
- inner container: `mx-auto ... max-w-[var(--site-container-width)]`
- content-width container: `max-w-[var(--site-content-width)]`
- two-column media/text layout
- centered/left/right alignment variants
- eyebrow/headline/body typography groups
- square image figure with optional link
- primary button styling
- secondary text-link styling
- panel-like contact blocks

Good future public primitives:

- `PublicSectionShell`
- `PublicContainer`
- `PublicContentColumn`
- `PublicEyebrow`
- `PublicHeading`
- `PublicBodyText`
- `PublicButton` / `PublicLinkButton`
- `PublicImageFigure`
- `PublicTwoColumnMediaText`
- `PublicPanel`

## 6. Repeated patterns worth extracting

### Admin card shells

Already partly exists as `components/admin/cards/Card.astro`, but many sections and feature pages still hand-code card shells:

```text
rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-white p-4
rounded-[var(--site-radius-card)] border border-[var(--site-color-border-soft)] bg-[var(--site-color-panel)] p-4
```

The rebuild should decide whether admin card surfaces use `bg-white`, `--site-color-panel`, or dedicated `--admin-color-surface-*` tokens.

### Field groups

`AdminField`, `AdminInput`, `AdminTextarea`, and `AdminSelect` are healthy, but Pages section editors and the dynamic section client duplicate label/control markup directly.

Extract later:

- field wrapper
- compact field row
- nested field group/panel
- action/link field group
- image picker field group

### Action rows and buttons

`components/admin/actions/Action.astro` exists, but it is too narrow and hardcoded. Section actions use inline buttons. Public sections repeat button classes.

Extract later:

- admin primary button
- admin secondary button
- admin danger button
- admin icon/text action row
- public primary button
- public secondary/text link button

### Empty states

Current empty states are hand-coded in section editor, media/site-profile controllers, and other admin screens. A shared `AdminEmptyState` would reduce drift.

### Summary cards / status chips

Section summaries, Site Config summary panels, media cards, and dashboard cards all use similar label/value/status patterns. Current `SummaryPanel` is close but tied to Site Config data attributes.

### Section wrappers

Public section wrappers repeat width and vertical rhythm. Admin section editor blocks also repeat shells. Both should become explicit public/admin section wrappers, not one generic component that mixes contexts.

### Container/layout primitives

Public renderers use `--site-container-width` and `--site-content-width` directly. `components/ui/Container.astro` does not. The rebuild should prefer tokenized public layout primitives over the old generic container.

### Buttons/inputs/selects/textarea patterns

Admin inputs already have component files, but not all admin domains use them. Public buttons are repeated in every section renderer.

## 7. What appears healthy already

- The Site Config theme resolver is a good foundation:
  - `defaults.ts`
  - `resolver.ts`
  - `styleVars.ts`
  - `types.ts`
- `BaseLayout.astro` already applies resolved theme vars consistently to the document.
- The `--site-*` CSS variable vocabulary is understandable and already used by public sections.
- Admin field primitives (`Field`, `Input`, `Textarea`, `Select`, `ColorField`, `ToggleRow`) are a good starting point.
- `AdminCard`, `AdminSection`, `AdminToolbar`, and `AdminAlert` are useful starter components.
- The Pages section-system architecture is basically healthy:
  - shared `page.sections.v1` core types/normalizer
  - shared editor/renderer shell
  - template-owned registries/defaults/admin/public implementations
- Template-scoped section type identity is already documented in `features/pages/sections/core/types.ts`.
- Public Home/Content sections already use tokenized public colors, radii, and container widths in many places.
- The image picker remains shared instead of forked per template, which matches the desired media direction.

## 8. What is duplicated or confusing

### Misleading names

- `BtnLk.astro` is abbreviated and unclear.
- `Action.astro` sounds like a single action but renders an action row with status.
- `SummaryPanel.astro` sounds general but contains a Site Config-specific data attribute.
- `SectionListViewer.astro` sounds active but appears bypassed by `SectionEditorShell.astro`.
- `components/ui` sounds like the shared primitive foundation, but it is older and token-inconsistent.

### Overlapping responsibilities

- `components/admin/cards/Card.astro` and many feature files both define card shells manually.
- `components/admin/fields/*` exist, but Pages section editors hand-code fields.
- `components/ui/Container.astro` exists, but public sections use direct max-width token classes instead.
- Public button/link styles are repeated in public section components instead of using a shared public button primitive.
- Section component dispatch is shared, but template-owned component ownership is only partial: `PageSectionsRenderer.astro` and `SectionEditorShell.astro` import every Home/Content/Contact component directly.

### Repeated UI that should later be unified

- admin page cards
- admin field rows
- nested field panels
- section summary cards
- status chips
- move/delete action rows
- action/link field groups
- image field groups
- public section wrappers
- public two-column media/text sections
- public hero/content heading groups
- public buttons

### Admin/public concerns mixed poorly

- Admin components intentionally use some `--site-*` variables, which may be acceptable, but the token boundary is not explicit.
- Some protected admin UI uses public theme surface/text variables; other admin UI uses hardcoded slate/white values; fields use `--admin-color-field-*`.
- The old generic `components/ui` folder is neither clearly public nor clearly admin.
- `PageSectionsRenderer` is a public renderer but has hard-coded imports for all template-owned public section components.
- `SectionEditorShell` is a shared admin engine component but imports every template-owned admin editor.

### Areas where section/public rendering bypasses the shared component idea

- Public section renderers directly build section shells, containers, headings, copy, images, and buttons.
- Admin section editors directly build form fields instead of using the existing admin field primitives.
- Dynamically added section editors are generated from HTML strings in `pageSectionsEditorClient.ts`, duplicating the Astro editor markup.
- `SectionListViewer.astro` duplicates summary-list ideas but is not in the active path.

## 9. Small cleanup worth doing before the rebuild

Keep these tiny. Do not turn this into the component rebuild.

1. Confirm whether `components/ui/Panel.astro` is truly unused; if yes, remove it or mark it as legacy during the first cleanup slice.
2. Confirm whether `features/pages/sections/admin/SectionListViewer.astro` is unused; if yes, remove it before building on the section editor structure.
3. Add `--site-color-bg-soft` to the Site Config theme resolver/style-var output or replace current uses with an existing token.
4. Rename or wrap `components/admin/actions/Action.astro` as a clearer `ActionRow` / `AdminActionRow` in the rebuild; before then, avoid spreading the old name further.
5. Replace remaining legacy `--panel`, `--txt`, `--bd`, and `--bg` usage with current `--site-*` variables or explicit admin tokens.
6. Avoid adding new raw `rounded border px-3 py-2` fields in Pages; even before the rebuild, new admin fields should use existing field primitives where practical.

## 10. Risks

- If the rebuild starts from `components/ui`, it may inherit legacy variables and unclear public/admin boundaries.
- If the rebuild ignores the existing Site Config resolver, it may create a second token source of truth instead of extending the current one.
- If `--site-color-bg-soft` is not resolved, components that reference it can silently fall back poorly or render inconsistently.
- If section editor fields keep being duplicated between Astro components and `pageSectionsEditorClient.ts`, new section types will drift quickly.
- If shared section dispatch stays hard-coded in `SectionEditorShell` and `PageSectionsRenderer`, adding templates will keep expanding central switch files and weaken template ownership.
- If admin and public components share one vague primitive layer, admin styling may leak into public sections or public theme choices may make protected admin controls less usable.
- If the component rebuild refactors Media at the same time, scope will expand beyond the current section/token foundation and risk destabilizing working media flows.
- If the rebuild starts by redesigning Site Config, it may break the current apply/save workflow and delay the component foundation.

## 11. Suggested first real component-system build slice

The first implementation slice should probably target the admin primitives used by Pages, not public rendering first.

Recommended first slice:

1. Establish/align admin control primitives:
   - field wrapper
   - input
   - textarea
   - select
   - button/action row
   - card/surface
   - empty state
   - status chip
2. Update the Pages section editor to consume those primitives where server-rendered Astro can do so safely.
3. Keep the saved `page.sections.v1` contract unchanged.
4. Do not redesign Site Config or Media in this slice.

Reason: the Pages section editor currently has the highest duplication pressure, and improving it will provide reusable admin building blocks without forcing a public visual redesign too early.

The next slice after that should likely define public section primitives:

- public section shell
- public container/content width
- public text stack
- public button/link
- public image figure
- public two-column media/text layout

## Evidence reviewed

Primary docs:

```text
orion/workflows/page-rebuild-plan.md
orion/workflows/page-sections-system-audit.md
orion/workflows/site-config-theme-system.md
orion/workflows/site-config-card-apply-system.md
```

Primary component/theme paths:

```text
frontend/src/components/admin/*
frontend/src/components/ui/*
frontend/src/features/siteConfig/core/types.ts
frontend/src/features/siteConfig/core/theme/*
frontend/src/layouts/BaseLayout.astro
frontend/src/styles/global.css
frontend/src/features/pages/sections/*
frontend/src/features/pages/templates/home/sections/*
frontend/src/features/pages/templates/content/sections/*
frontend/src/features/pages/templates/contact/sections/*
```
