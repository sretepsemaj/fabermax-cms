---
kind: reference
domain: none
status: current
---

# Admin Component Audit

## 1. Purpose

This is an audit-only pass for the current admin component layer on the `components-rebuild` branch.

Scope reviewed:

```text
frontend/src/components/admin/
frontend/src/components/admin/actions/
frontend/src/components/admin/alerts/
frontend/src/components/admin/cards/
frontend/src/components/admin/fields/
frontend/src/components/admin/layout/
frontend/src/pages/admin/auth.astro
frontend/src/pages/admin/index.astro
frontend/src/pages/admin/site-profile.astro
frontend/src/pages/admin/site.astro
frontend/src/features/siteProfile/admin/components/
frontend/src/features/siteConfig/admin/components/
frontend/src/components/ui/
```

This document does not refactor components, migrate pages, change backend behavior, redesign tokens, commit, or push.

The goal is to retire old admin internals in a controlled way, rebase useful admin patterns onto the new primitive layer, and migrate pages safely starting with auth login.

## 2. Current state summary

The admin component layer already contains useful small pieces, but most of them are pre-primitive wrappers. They directly own visual classes and token choices instead of composing the newer shared primitives:

```text
Button
Input
Select
Textarea
Surface
Container
```

The current `frontend/src/components/ui/` layer now includes those primitives, plus compatibility-oriented `Panel.astro` and the still-specific `BtnLk.astro`.

The safest direction is not to preserve every current admin component as a permanent wrapper. Instead:

1. Keep the genuinely useful admin patterns.
2. Rebase them onto primitives.
3. Rename or replace misleading wrappers.
4. Use temporary shims only to avoid breaking high-use pages during migration.
5. Retire compatibility wrappers once their call sites are migrated.

## 3. Admin component inventory and classification

| Component | Classification | Why | Eventual primitive mapping |
| --- | --- | --- | --- |
| `actions/Action.astro` | Replace with a new cleaner wrapper | It renders an action row, not a single action. It hardcodes slate button/status styles and is used widely enough that a cleaner `ActionRow`/`SaveBar` wrapper is better than preserving the old name indefinitely. | `Button` for submit/action control; optional `Surface` only if the row needs a bordered/sticky shell. No `Panel`. |
| `alerts/Alert.astro` | Keep and rebase onto primitives | The alert abstraction is valid and intentionally admin/status-specific. It should stop hand-owning the whole surface style and use a primitive surface shape with status token classes. | `Surface` for radius/border/padding; status/admin tokens for variant color. |
| `cards/Card.astro` | Keep and rebase onto primitives | The admin card shell is useful and heavily imported. It should become an admin pattern over `Surface`, not a standalone surface implementation. | `Surface` with admin card defaults. No `Panel`. |
| `cards/SummaryPanel.astro` | Replace with a new cleaner wrapper | The summary grid is useful, but the current general name hides a Site Config-specific data attribute escape hatch. It should become a generic summary/list pattern or a Site Config-owned wrapper. | `Surface` for the shell; possibly `Container` only if used as a page-width summary section. No `Panel`. |
| `fields/ColorField.astro` | Keep and rebase onto primitives | It is a real admin/domain field pattern: label + color picker + text value + sync script. Keep it, but base the text input on the primitive input styling/API. | `Input` for the text field; `Field`/future `FieldGroup` wrapper; native color input kept local; no `Panel`. |
| `fields/Field.astro` | Keep and rebase onto primitives | Label/help/slot wrapper is a useful admin pattern and appears in many domains. It should remain small and not become a generic form framework. | No direct low-level primitive required; compose with `Input`, `Select`, `Textarea` children. Use `Container` only at page/form layout level, not inside fields. |
| `fields/Input.astro` | Temporary compatibility shim | A shared primitive `ui/Input.astro` already exists. The admin wrapper can briefly preserve imports while delegating to the primitive, then be retired or kept only if it adds admin-specific defaults. | `Input`. |
| `fields/Select.astro` | Temporary compatibility shim | A shared primitive `ui/Select.astro` already exists. Current admin wrapper has density support and a style prop; those should become primitive props only if generally needed. | `Select`. |
| `fields/Textarea.astro` | Temporary compatibility shim | A shared primitive `ui/Textarea.astro` already exists. Keep only as a bridge while call sites are migrated. | `Textarea`. |
| `fields/ToggleRow.astro` | Replace with a new cleaner wrapper | This is a boolean-row admin pattern, not just a primitive field. It currently uses a raw checkbox and loose layout. Rebuild as a small admin toggle pattern rather than forcing it into `Input`. | `Input` only if the primitive grows checkbox support; otherwise native checkbox plus `Surface`/field-row styling. No `Panel`. |
| `layout/PageHeader.astro` | Keep and rebase onto primitives | Admin page title/back-link pattern is valid and already used by first migration targets. It currently hardcodes slate classes. | `Container` at page shell level if page header owns width; `Button` or plain anchor for back link; text tokens. No `Panel`. |
| `layout/Section.astro` | Keep and rebase onto primitives | Simple titled section grouping is useful across Site Config, Footer, Header Nav, Media, and Pages. It should stay lightweight and avoid domain logic. | Usually no primitive for the section wrapper; optional `Surface` only for bordered section variants. |
| `layout/Toolbar.astro` | Keep and rebase onto primitives | Sticky toolbar shell is useful, especially for Media and future editors. It should become a toolbar pattern over `Surface`. | `Surface` for shell; `Button` for actions inside; optional sticky behavior remains local. |

## 4. Classification totals

Keep and rebase onto primitives:

- `alerts/Alert.astro`
- `cards/Card.astro`
- `fields/ColorField.astro`
- `fields/Field.astro`
- `layout/PageHeader.astro`
- `layout/Section.astro`
- `layout/Toolbar.astro`

Temporary compatibility shim:

- `fields/Input.astro`
- `fields/Select.astro`
- `fields/Textarea.astro`

Replace with a new cleaner wrapper:

- `actions/Action.astro`
- `cards/SummaryPanel.astro`
- `fields/ToggleRow.astro`

Retire/delete later:

- None of the reviewed `components/admin/*` files should be deleted immediately before call sites are migrated.
- The old names most likely to retire after migration are `actions/Action.astro` and the direct admin field shims if call sites move to `ui/Input`, `ui/Select`, and `ui/Textarea` or to clearer admin field-group wrappers.

## 5. Primitive mapping details

### Button

Use for:

- replacement for the button inside `actions/Action.astro`
- admin home card links currently hand-coded in `pages/admin/index.astro`
- auth login submit button
- PageHeader back link only if it should look button-like; otherwise a plain link is fine
- future save/apply/danger action rows

Avoid keeping old raw button class strings inside wrappers once `Button` supports the needed variants.

### Input

Use for:

- `fields/Input.astro` compatibility shim
- text side of `fields/ColorField.astro`
- auth login username/password fields
- Site Profile and Site Config text fields
- Page editor/settings fields

The admin wrapper can exist briefly to preserve imports, but the low-level input style should live in `ui/Input.astro`.

### Select

Use for:

- `fields/Select.astro` compatibility shim
- Site Profile type/template selectors
- Site Config typography/layout selectors
- Header/Footer/Media selectors

If density remains necessary, decide whether `ui/Select.astro` owns a `density` prop or whether density is applied by a higher-level admin wrapper.

### Textarea

Use for:

- `fields/Textarea.astro` compatibility shim
- SEO fields
- Footer content/link fields
- page content/editor fields

### Surface

Use for:

- `cards/Card.astro`
- `alerts/Alert.astro`
- `layout/Toolbar.astro`
- replacement summary panel wrappers
- auth login form shell
- admin home cards and status chips where appropriate

`Surface` should become the default shell primitive. Avoid `Panel` for new admin work.

### Container

Use for:

- page-level admin width/gutter layout
- auth login page shell
- admin landing/admin home shell
- site profile and site config page shells

Do not bury `Container` inside every card or field; keep it at page/shell boundaries.

### BtnLk

Use only if truly needed for a distinctive public-style text button/link. It should not be the default admin action primitive and should not be used for auth/admin migration unless the design explicitly calls for that uppercase link treatment.

### Panel

Use only as compatibility if a legacy call site already imports it. `Panel.astro` currently delegates to `Surface.astro`; treat it as a transition alias, not a second surface system.

## 6. First migration target audit

### Auth login page: `frontend/src/pages/admin/auth.astro`

Current observations:

- It does not use the admin shared components yet.
- It uses old variables: `--txt2`, `--bd`, `--panel`, `--bg`, `--txt`, `--btn`, `--btn-txt`, `--btn-h`, `--btn-txt-h`.
- It hand-builds page header, alert/error text, form shell, labels, inputs, and submit button.
- It has a small surface area and no complex domain children.

Recommended migration:

1. Wrap page content with `Container`.
2. Use `PageHeader` after it is token-aligned, or migrate auth to the future page header wrapper in the same pass.
3. Use `Alert` for login errors.
4. Use `Surface` or rebased `AdminCard` for the form shell.
5. Use `Field` + `Input` for username/password.
6. Use `Button` for submit.

This should be the first page migration because it removes the clearest legacy token usage with low blast radius.

### Admin landing / admin home: `frontend/src/pages/admin/index.astro`

Current observations:

- Already uses `Container`, `AdminCard`, and `AdminActions`.
- Still hand-builds alert messages instead of `AdminAlert`.
- Hand-builds card action links instead of `Button`.
- Uses repeated status-chip/list-item shell classes.
- Uses `AdminActions`, which should be replaced by a clearer action-row wrapper.

Recommended migration:

1. Keep page structure intact.
2. Rebase `AdminCard` first, then the page benefits automatically.
3. Replace inline alerts with `Alert`.
4. Replace card action anchors with `Button href=...`.
5. Introduce a small status chip/summary row only if repetition remains after primitive migration.

This should follow auth because it exercises card/action/link patterns without the deeper form complexity of Site Config.

### Site Profile: `frontend/src/pages/admin/site-profile.astro` and `features/siteProfile/admin/components/*`

Current observations:

- Page shell already uses `PageHeader` and `Alert`.
- Feature page uses `AdminCard`, `AdminActions`, `Field`, and `Select`.
- It is a moderate migration target because it has feature-owned sections and a display controller.
- It should keep domain-specific Site Profile assembly in `features/siteProfile/*`; only shared wrappers should move/rebase.

Recommended migration:

1. Rebase `PageHeader`, `Alert`, `AdminCard`, `Field`, and `Select` first.
2. Replace `AdminActions` with the new `ActionRow`/`SaveBar` wrapper.
3. Do not move Site Profile domain sections into shared components.
4. Verify the display-controller data attributes still remain exactly where needed.

### Site Config: `frontend/src/pages/admin/site.astro` and `features/siteConfig/admin/components/*`

Current observations:

- Uses `PageHeader`, `Alert`, `AdminCard`, `AdminActions`, `SummaryPanel`, `Section`, `Field`, `Input`, `Select`, `Textarea`, and `ColorField`.
- It is the richest consumer of the admin component layer.
- It includes Site Config summary data attributes and staged display-controller behavior.
- It should not be the first migration target because it is easy to mix component cleanup with token/theme behavior changes.

Recommended migration:

1. Migrate only after auth, admin home, and Site Profile prove the wrappers.
2. Replace `SummaryPanel` with a cleaner summary wrapper or move Site Config-specific data attributes to a Site Config-owned adapter.
3. Rebase `ColorField` carefully because it has client-side sync behavior.
4. Keep token redesign out of this pass; consume the existing primitive token API.
5. Preserve `data-site-config-*` attributes used by the display controller.

## 7. Recommended migration order

1. Auth login page
   - Lowest blast radius.
   - Removes legacy `--panel`, `--txt`, `--bd`, `--bg`, and `--btn*` usage from an important page.
   - Validates `Container`, `Surface`, `Field`, `Input`, `Button`, and `Alert` on a small form.

2. Admin landing / admin home
   - Exercises cards, action links, alerts, and status chips.
   - Helps settle the replacement for `actions/Action.astro`.
   - Still mostly page-local and easy to inspect.

3. Site Profile
   - Exercises PageHeader, Alert, Card, Field, Select, and ActionRow across feature-owned sections.
   - Safer than Site Config because it has less theme/token coupling.

4. Site Config
   - Richest and riskiest admin consumer.
   - Should come after the wrappers are proven.
   - Requires careful handling of SummaryPanel, ColorField, and display-controller data attributes.

This order deliberately starts with cleanup of old internals, not with the deepest page.

## 8. Shim policy

### Acceptable short-lived shims

Shims are acceptable when they reduce migration risk across many existing imports and have a clear removal path.

Acceptable briefly:

- `fields/Input.astro` delegating to `ui/Input.astro`
- `fields/Select.astro` delegating to `ui/Select.astro`
- `fields/Textarea.astro` delegating to `ui/Textarea.astro`
- `Panel.astro` delegating to `Surface.astro` only for legacy `components/ui/Panel.astro` import compatibility
- A transitional `actions/Action.astro` wrapper that delegates to a new `ActionRow` while existing imports are replaced

### Shims to avoid

Avoid shims that create a permanent wrapper maze or hide domain behavior in shared components.

Avoid:

- Keeping both `AdminCard` and `Panel` as competing long-term surface systems.
- Adding a second admin-specific `Button` that reimplements `ui/Button.astro`.
- Hiding Site Config-specific `data-site-config-*` behavior inside a generic `SummaryPanel`.
- Making `Field` responsible for every possible form layout variant.
- Moving Site Profile or Site Config feature assemblies into `components/admin/` just because they contain cards/fields.
- Using `BtnLk` as a generic admin action/link replacement.

### Removal expectation

Each shim should have one purpose: keep the site stable while imports move. Once auth, admin home, Site Profile, and Site Config have migrated, remove or collapse the shims that no longer add admin-specific value.

## 9. Suggested next implementation pass

Recommended next coding pass:

1. Create or rework the shared admin wrappers on top of the new primitives:
   - `AdminCard` -> `Surface`
   - `AdminAlert` -> `Surface` + status tokens
   - `AdminField` remains a small label/help wrapper
   - `AdminInput`/`AdminSelect`/`AdminTextarea` delegate to `ui/*` or are replaced at call sites
   - introduce clearer `ActionRow`/`SaveBar` over `Button`
   - update `PageHeader` to tokenized text/link behavior
2. Migrate `frontend/src/pages/admin/auth.astro` first.
3. Verify visually/functionally that login still posts to `/admin/action/auth/login` and error display still works.
4. Then migrate admin home, replacing inline alert/action/card-link patterns.

Do not start by migrating Site Config. It should validate the system after the smaller pages prove it.

## 10. Notes for implementation boundaries

- No backend changes are needed for this component cleanup.
- No saved data contracts should change.
- No token redesign is needed in the first admin migration pass; consume the current primitive variables and only add tiny missing compatibility variables if required.
- Feature/domain code should remain under `features/*`.
- Shared admin components should own layout/presentation patterns only, not Site Profile or Site Config workflow rules.

## 11. Definition of done check

This audit satisfies the requested audit deliverables:

1. `orion/workflows/admin-component-audit.md` exists.
2. Every current admin shared component listed in the brief is classified.
3. Primitive mapping is documented.
4. Migration order is documented.
5. Shim policy is documented.
6. Recommended next implementation pass is documented.

## Evidence reviewed

Primary planning docs:

```text
orion/workflows/component-system-audit.md
orion/workflows/component-system-plan.md
```

Admin shared components:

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
```

First migration targets:

```text
frontend/src/pages/admin/auth.astro
frontend/src/pages/admin/index.astro
frontend/src/pages/admin/site-profile.astro
frontend/src/pages/admin/site.astro
frontend/src/features/siteProfile/admin/components/SiteProfilePage.astro
frontend/src/features/siteConfig/admin/components/SitePage.astro
```

Primitive layer checked:

```text
frontend/src/components/ui/Button.astro
frontend/src/components/ui/Input.astro
frontend/src/components/ui/Select.astro
frontend/src/components/ui/Textarea.astro
frontend/src/components/ui/Surface.astro
frontend/src/components/ui/Container.astro
frontend/src/components/ui/Panel.astro
frontend/src/components/ui/BtnLk.astro
```
