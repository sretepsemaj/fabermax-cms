---
kind: reference
domain: none
status: current
---

# Admin UI Ownership Plan

## 1. Purpose

This is an architecture/planning pass for the admin UI ownership model on the `components-rebuild` branch.

This document answers how to split responsibility between:

- global primitives
- shared admin wrappers
- admin page shell/layout
- card shell
- card internal layout
- optional token-driven personalization

This pass is documentation only. It does not refactor components, migrate pages, change backend behavior, implement tokens, commit, or push.

## 2. Current state observed

The repo is mid-migration toward a real component/token system.

Current useful foundation:

```text
frontend/src/components/ui/Button.astro
frontend/src/components/ui/Input.astro
frontend/src/components/ui/Select.astro
frontend/src/components/ui/Textarea.astro
frontend/src/components/ui/Surface.astro
frontend/src/components/ui/Container.astro
```

Current admin wrapper layer:

```text
frontend/src/components/admin/alerts/Alert.astro
frontend/src/components/admin/cards/Card.astro
frontend/src/components/admin/fields/Field.astro
frontend/src/components/admin/fields/Input.astro
frontend/src/components/admin/layout/PageHeader.astro
```

plus older/admin wrappers still awaiting cleanup:

```text
frontend/src/components/admin/actions/Action.astro
frontend/src/components/admin/cards/SummaryPanel.astro
frontend/src/components/admin/fields/Select.astro
frontend/src/components/admin/fields/Textarea.astro
frontend/src/components/admin/fields/ColorField.astro
frontend/src/components/admin/fields/ToggleRow.astro
frontend/src/components/admin/layout/Section.astro
frontend/src/components/admin/layout/Toolbar.astro
```

Current token foundation:

```text
frontend/src/components/tokens/
```

The active token mapper exposes broad `--site-*` variables for colors, typography, radii, spacing, layout, buttons, and inputs. Protected admin status/field colors still live in `frontend/src/styles/global.css` as `--admin-color-*` variables.

Important observation: current admin pages already consume a mix of public/site tokens and protected admin tokens. That can work, but only if ownership is explicit. Admin should feel connected to the configured site, but it should not become a fragile preview of public art direction.

## 3. Recommended ownership model

### A. Global primitives

Global primitives live in `frontend/src/components/ui/`.

They should own:

- low-level element rendering
- basic accessible states
- primitive variants
- token consumption
- no admin workflow logic
- no feature/domain semantics
- no page-specific layout decisions

Current examples:

- `Button`
- `Input`
- `Select`
- `Textarea`
- `Surface`
- `Container`

What should be globally fixed here:

- primitive API names and supported variants
- default focus behavior
- disabled behavior
- basic token hooks
- button-or-link rendering in `Button`
- field control affordances for `Input`, `Select`, and `Textarea`
- surface radius/border/padding mechanics
- container width/padding mechanics

What can be locally variable here:

- primitive props such as `variant`, `tone`, `width`, `padding`, `radius`, `bordered`
- classes passed for local layout
- CSS variable override hooks when a wrapper needs a status tone, as with alerts

What should not go here:

- `AdminCard`
- login form semantics
- Site Profile workflow details
- Site Config summary data attributes
- dashboard card content rules
- page-specific spacing stacks

### B. Shared admin wrappers

Shared admin wrappers live in `frontend/src/components/admin/`.

They should own reusable protected-admin patterns built from primitives.

Examples:

- `AdminCard`
- `AdminAlert`
- `AdminField`
- `AdminInput` as a temporary compatibility wrapper or thin admin default wrapper
- `AdminPageHeader`
- future `ActionRow` / `SaveBar`
- future `StatusChip`
- future `EmptyState`
- future `SummaryCard` if generic enough

What should be globally fixed here:

- admin card visual shell defaults
- admin alert role and status treatment
- label/help/content rhythm for fields
- admin page header title/description/back-link rhythm
- action row/save bar semantics
- protected admin status colors
- protected admin form readability defaults

What can be locally variable here:

- card contents
- action row alignment when needed
- optional compact/dense modes if shared and named explicitly
- status/tone variants
- classes for local grid/flex internals

What should not go here:

- feature-owned payload shaping
- Site Profile starter-page rules
- Site Config staged display-controller rules
- page-specific dashboard card copy/data
- template-specific page-section editors

Admin wrappers are the key boundary between consistency and flexibility: they keep the outer UI consistent while allowing each page/card to own its internal arrangement.

### C. Admin page shell

The admin page shell should own page-level frame decisions.

Examples:

- page width
- page gutter
- top/bottom page padding
- vertical spacing between page header, alerts, forms, cards, dashboards
- whether a page is `form`, `content`, `site`, or `full` width

Recommended shape:

- Use `Container` at the page boundary, not inside every card.
- Use a future `AdminPageShell` or consistent page-local pattern over `Container`.
- Use a small named width vocabulary instead of ad hoc `max-w-4xl p-6` everywhere.

Recommended page width modes:

- `form`: auth and narrow form pages.
- `content`: normal admin edit pages such as Site Profile and Site Config.
- `dashboard`: admin home / dashboard cards.
- `full`: rare heavy editor or media/grid pages.

What should be globally fixed here:

- all admin pages use the same page-frame concept
- same gutter scale
- same top/bottom page padding rhythm
- same default distance from header to first card/alert area
- named width modes rather than page-owned random widths

What can be locally variable here:

- which named width mode a page chooses
- whether a page has a secondary toolbar
- whether page content is one column, dashboard grid, or editor layout

What should not happen:

- every admin page manually invents `mx-auto max-w-* p-*`
- page shell settings are hidden inside `AdminCard`
- card internals decide the page width

### D. Card shell

The card shell should own the outer card surface.

Examples:

- padding
- radius
- border
- background
- text color baseline
- optional card header/title rhythm if generic

Recommended shape:

- `AdminCard` should be a thin, stable wrapper over `Surface`.
- `AdminCard` should not know whether its contents are a form, dashboard card, summary panel, or setup prompt.
- Card title rhythm can be a small shared pattern later, but it should not force all card internals into one layout.

What should be globally fixed here:

- default card background
- default card border
- default card radius
- default card padding
- default card text color
- card separation from page background

What can be locally variable here:

- additional class for internal layout (`grid gap-4`, dashboard grid, two-column rows)
- optional padding variants if needed (`compact`, `default`, `spacious`)
- optional tone if a card is informational, but keep this limited

What should not happen:

- cards choose page width
- cards hardcode domain data attributes except in feature-owned adapters
- cards own every possible layout variant
- cards become a generic wrapper maze over `Panel` plus `Surface` plus admin-specific surface copies

### E. Card internal layout

Card internals should generally be owned by the page or feature assembly.

Examples:

- one field per row
- two-column form rows
- dashboard four-up card grid
- summary rows
- action areas
- specialized Site Config sections
- Site Profile starter pages

What should be globally fixed here:

- repeated patterns that appear three or more times should be extracted into named admin wrappers
- field labels and controls should use shared field/control wrappers
- action areas should eventually use `ActionRow` / `SaveBar`
- dashboard status chips should eventually use a small shared `StatusChip` if repeated

What can be locally variable here:

- grid shape
- number of columns
- field grouping
- explanatory copy placement
- feature-specific data attributes
- conditional rows
- local action placement, as long as it uses shared controls

The key rule: card shell is shared; card internals are flexible but should consume shared small patterns instead of rebuilding controls by hand.

## 4. Consistency rule

Recommended system rule:

> Every admin page uses the same page-frame system and the same card shell system. Card internals may vary by page and feature, but repeated internal patterns must graduate into small shared admin wrappers instead of becoming one-off markup.

More concretely:

1. Same page frame everywhere:
   - page-level `Container` / future `AdminPageShell`
   - named width modes
   - consistent page gutter and vertical rhythm

2. Same card shell everywhere:
   - `AdminCard` over `Surface`
   - consistent default padding, radius, border, background

3. Different card internals allowed:
   - auth can be a single-column form
   - admin home can be a dashboard/card list
   - Site Profile can have feature-owned setup cards
   - Site Config can have multiple form sections and summary cards

4. Internals must still use shared pieces:
   - `AdminField`
   - primitive/admin controls
   - `Button`
   - `AdminAlert`
   - future `ActionRow`, `StatusChip`, `SummaryCard`, `EmptyState`

This gives the admin one visual system without forcing every card to be the same shape.

## 5. Personalization policy

Admin should be lightly personalized by tokens, not fully controlled by public theme styling.

### Token categories admin should consume

Admin should consume these safely:

- radii
  - card radius
  - button radius
  - input radius
- spacing, within constraints
  - page gutter
  - card padding
  - field gap
  - stack/inline gap
- typography, with guardrails
  - body font when readable
  - heading font only if it remains readable
  - base sizes/line heights from token defaults or constrained values
- button behavior
  - hover underline can be shared
  - button radius/padding can be shared
- semantic status intent
  - success/warning/danger may inform admin status tones, but protected admin status colors should remain available

### Token categories admin should constrain

Admin should constrain or mediate these:

- public background/panel/text colors
  - may be used for soft personalization, but must be contrast-checked or clamped to admin-safe values
- button colors
  - public button colors may be allowed for primary actions only if contrast is safe
  - dangerous/destructive/admin-critical actions should use protected admin tones
- extreme fonts
  - display/brand fonts should not be used for admin body text or form controls
- layout widths
  - public `--site-container-width` should not automatically make admin edit pages too wide or too narrow
  - admin should use named page width modes with safe min/max constraints

### Token categories admin should mostly ignore

Admin should mostly ignore these for protected workflow UI:

- header/footer-specific public colors
- highly decorative brand/font choices for controls
- public section spacing/art-direction values
- public content max width when it conflicts with form readability
- any public theme choice that makes form controls, alerts, focus rings, or dashboards hard to read

### Stable admin values

These should stay readable/stable even if the public site theme changes dramatically:

- form input background/text/border
- focus ring
- disabled state
- error/success/warning alert clarity
- destructive action color
- card boundary visibility
- page body text contrast
- admin dashboard status chips
- field label/help contrast
- Orion/admin assistant controls if present

The admin may look subtly related to the public site. It should not become the public site.

## 6. Admin readability guardrails

The admin needs protected readability rules.

Recommended guardrails:

1. Contrast
   - Admin text, field labels, controls, and alert text should maintain WCAG-like contrast against their surfaces.
   - Do not directly trust public `page.text` on public `page.panel` unless checked or constrained.

2. Focus states
   - Focus rings should remain visible regardless of theme.
   - Keep a protected fallback like `--admin-color-focus-ring` or map `--site-button-focus-ring` to a safe admin ring.

3. Form readability
   - Inputs/selects/textareas should keep stable light/dark readable background, text, placeholder, and border values.
   - Extreme site colors should not make inputs transparent, low contrast, or decorative.

4. Alert clarity
   - Error/success/warning alerts should use protected admin status colors or validated semantic status colors.
   - Do not allow public accent colors to make error messages look like normal content.

5. Card separation
   - Cards must remain distinguishable from page background.
   - If public background and panel colors are too close, admin should use a protected border/surface fallback.

6. Dashboard legibility
   - Dashboard cards and status chips should prioritize quick scanning over public branding.
   - Status chips should use protected text/background/border values or constrained semantic tokens.

7. Typography
   - Admin body and controls should use readable fonts.
   - Brand/display fonts may appear in small decorative places only if they do not harm scanning.

8. Width and density
   - Form pages should not stretch fields across the whole public container width.
   - Dense data pages may choose wider modes, but via named admin shell modes.

9. Avoid hidden token coupling
   - Do not let public header/footer choices indirectly change admin forms.
   - Keep admin-specific variables explicit.

10. Missing-token fallback
   - Avoid unresolved variables in admin wrappers. Current code has references such as `--admin-color-heading` and `--admin-color-body` in Site Profile components without matching definitions in `global.css`; those should be normalized to existing site/admin text tokens during migration.

## 7. Recommended component system shape

Recommended shape based on current repo structure:

```text
frontend/src/components/tokens/
  Token names, defaults, CSS var mapping, Site Config mapping.

frontend/src/components/ui/
  Button, Input, Select, Textarea, Surface, Container, and future tiny primitives.

frontend/src/components/admin/
  Shared protected-admin patterns composed from ui primitives.

frontend/src/components/admin/layout/
  PageHeader, Section, Toolbar, future AdminPageShell if added.

frontend/src/components/admin/cards/
  Card, future SummaryCard/StatusCard if generic.

frontend/src/components/admin/fields/
  Field and temporary compatibility wrappers over ui controls.

frontend/src/features/*
  Domain/feature assemblies, controllers, data attributes, forms, and workflows.
```

Do not move domain logic out of `features/*` as part of the admin system cleanup. Site Profile and Site Config should consume shared components; they should not become shared components.

Recommended new/clarified admin wrappers later:

- `AdminPageShell`
  - owns page frame, named width mode, page padding, and page vertical stack.
  - implemented in the first admin shell pass as `frontend/src/components/admin/layout/PageShell.astro`, composed over `Container` with `form`, `content`, `dashboard`, and `full` modes.
  - `content` and `dashboard` currently share a 56rem admin frame so admin home aligns with the legacy Site Profile/Site Config `max-w-4xl` width feel without coupling pages together.
- `ActionRow` / `SaveBar`
  - replaces `actions/Action.astro` as a clearer action pattern over `Button`.
- `StatusChip`
  - for dashboard/checklist/status rows if repetition remains.
- `SummaryCard` / `SummaryGrid`
  - only if it stays generic; Site Config-specific `data-site-config-*` should stay in a Site Config adapter.
- `EmptyState`
  - for repeated no-content states.

## 8. Concrete page mapping examples

### Auth page

Should be shared:

- page shell width/gutter via `Container` or future `AdminPageShell width="form"`
- `AdminPageHeader`
- `AdminAlert`
- `AdminCard`
- `AdminField`
- `AdminInput`
- primitive `Button`

Should be page-local:

- login form action
- username/password field order
- simple single-column form stack
- submit button placement

Should stay feature/domain-owned:

- auth route semantics
- `/admin/action/auth/login`
- notice resolution behavior

### Admin index / admin home

Should be shared:

- page frame via `Container` / `AdminPageShell width="dashboard"`
- `AdminCard`
- `AdminAlert` for URL/profile messages
- primitive `Button` for card links
- future `ActionRow` for language save
- future `StatusChip` for status/checklist rows if repeated

Should be page-local:

- dashboard card grid/list shape
- launch checklist layout
- ordering and copy for setup steps
- status-card internal layout

Should stay feature-owned:

- Orion activation card
- language section
- page/media/profile data loading
- business logic for launch checklist completion

### Site Profile

Should be shared:

- page frame via `AdminPageShell width="content"`
- `AdminPageHeader`
- `AdminAlert`
- `AdminCard`
- `AdminField`
- `AdminSelect`
- future `ActionRow` / `SaveBar`

Should be page-local:

- top-level page stack
- grouping of setup prompt, type selection, starter pages, save area

Should stay feature-owned:

- `SiteProfilePage.astro`
- `SiteProfileTypeSection.astro`
- `SiteProfileStarterPagesSection.astro`
- display-controller data attributes
- starter-page/template vocabulary logic

### Site Config

Should be shared:

- page frame via `AdminPageShell width="content"`
- `AdminPageHeader`
- `AdminAlert`
- `AdminCard`
- `AdminField`
- `AdminInput`, `AdminSelect`, `AdminTextarea`
- `AdminColorField`
- future `ActionRow` / `SaveBar`
- future generic summary grid only if Site Config-specific attributes are not hidden in it

Should be page-local:

- multi-section form order
- spacing between summary and form sections
- high-level grouping of branding, typography, theme, components, SEO

Should stay feature-owned:

- Site Config theme resolution
- summary item definitions
- `data-site-config-*` display-controller attributes
- theme color/layout/radius field definitions
- staged preview behavior

Site Config should be migrated after the wrappers prove themselves on auth, admin home, and Site Profile because it is the richest and most token-sensitive page.

## 9. Suggested implementation order

Recommended order after this planning pass:

1. Finalize admin shell rules in code
   - Add or standardize `AdminPageShell` only if it reduces repeated `Container`/`main` markup.
   - Define named width modes: `form`, `content`, `dashboard`, `full`.
   - Keep this small; do not build a layout framework.

2. Finish auth-level shared wrappers
   - `AdminCard` over `Surface`.
   - `AdminAlert` over `Surface` with protected status colors.
   - `AdminInput` over `ui/Input` as compatibility or migrate call sites directly.
   - `AdminPageHeader` token-aligned.

3. Migrate auth
   - This is the smallest proof that page shell, card shell, field/control, button, and alert all work together.

4. Migrate admin home
   - Replace inline alerts with `AdminAlert`.
   - Replace raw action links with `Button`.
   - Keep dashboard card internals page-local.
   - Introduce `StatusChip` only if it prevents repeated row/chip markup.

5. Migrate Site Profile
   - Keep feature assemblies in `features/siteProfile/*`.
   - Normalize any missing admin token references, such as `--admin-color-heading` and `--admin-color-body`, to known tokens.
   - Site Profile now uses `AdminPageShell width="content"` for the shared page frame and keeps its domain display-controller hooks in `features/siteProfile/*`.
   - Until a shared `ActionRow` / `SaveBar` exists, use the primitive `Button` plus the existing status span rather than the old `actions/Action.astro` wrapper.

6. Migrate Site Config
   - Rebase form controls and cards after earlier pages prove the model.
   - Site Config now uses `AdminPageShell width="content"` for the shared page frame.
   - `SummaryPanel` remains compatibility-safe but now delegates its surface to `Surface`; its `data-site-config-summary-value` hooks remain Site Config-owned.
   - `ColorField` keeps its native color-picker sync hooks and delegates the text input to `AdminInput`.
   - Preserve display-controller behavior and data attributes.

7. Continue with broader admin domains
   - Header Nav now uses `AdminPageShell width="content"`, keeps its editor assembly in `features/headerNav/*`, and replaces the old `actions/Action.astro` save row with primitive `Button` plus the existing `#status` hook.
   - Footer now uses `AdminPageShell width="content"`, keeps its editor assembly in `features/footer/*`, and replaces the old `actions/Action.astro` save row with primitive `Button` plus the existing `#status` hook.
   - Media now uses `AdminPageShell width="content"` for the media index, image browse/upload, and image edit views. Media keeps upload/search/edit/delete behavior in `features/media/images/*`, uses `ActionRow` for upload/save rows, `Toolbar` for browse filters, `ToggleRow` for booleans, and shared `Button` for search/clear/edit/delete controls.
   - Pages section editor

This order improves the shared system while avoiding a big-bang admin rewrite.

## 10. Should `component-system-plan.md` change?

No immediate update is required. The existing component-system plan already states the high-level layering:

- tokens
- shared UI primitives
- shared admin patterns
- shared public patterns
- feature/template assemblies

This document adds the admin-specific ownership detail: page shell/card shell/card internals/personalization/readability rules.

A future small update to `component-system-plan.md` could link to this file once the team wants the broader plan to reference the admin-specific decision.

## 11. Definition of done check

This plan satisfies the requested deliverables:

1. `orion/workflows/admin-ui-ownership-plan.md` exists.
2. Ownership is split across primitives, admin wrappers, page shell, card shell, and card internals.
3. Consistency rule is documented.
4. Personalization policy is documented.
5. Admin readability guardrails are documented.
6. Current page examples are mapped.
7. Recommended implementation order is documented.

## Evidence reviewed

Planning docs:

```text
orion/workflows/component-system-plan.md
orion/workflows/admin-component-audit.md
```

Primitive and admin component paths:

```text
frontend/src/components/ui/*
frontend/src/components/admin/*
frontend/src/components/tokens/*
```

Page examples:

```text
frontend/src/pages/admin/auth.astro
frontend/src/pages/admin/index.astro
frontend/src/pages/admin/site-profile.astro
frontend/src/pages/admin/site.astro
```

Feature assemblies sampled:

```text
frontend/src/features/siteProfile/admin/components/SiteProfilePage.astro
frontend/src/features/siteConfig/admin/components/SitePage.astro
```

Theme/token flow:

```text
frontend/src/components/tokens/types.ts
frontend/src/components/tokens/defaults.ts
frontend/src/components/tokens/cssVars.ts
frontend/src/components/tokens/siteConfig.ts
frontend/src/features/siteConfig/core/theme/defaults.ts
frontend/src/features/siteConfig/core/theme/resolver.ts
frontend/src/features/siteConfig/core/theme/styleVars.ts
frontend/src/layouts/BaseLayout.astro
frontend/src/styles/global.css
```
