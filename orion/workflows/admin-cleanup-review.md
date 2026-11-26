---
kind: reference
domain: none
status: current
---

# Admin Cleanup Review

## 1. Purpose

This is a cleanup review / audit pass for the shared admin and primitive layer on the `components-rebuild` branch.

Scope reviewed:

```text
frontend/src/components/ui/
frontend/src/components/admin/
frontend/src/pages/admin/auth.astro
frontend/src/pages/admin/index.astro
frontend/src/pages/admin/site-profile.astro
frontend/src/pages/admin/site.astro
frontend/src/pages/admin/headerNav.astro
frontend/src/pages/admin/footer.astro
```

This pass is review-only. It does not refactor code, migrate Pages, migrate Media, change backend behavior, redesign tokens, commit, or push.

## 2. Current shared-system status

The stable admin system is now visible enough to treat as a real baseline:

1. Page frame
   - Admin pages should use `AdminPageShell` at the route boundary.
   - Current width modes are `form`, `content`, `dashboard`, and `full`.
   - Migrated pages now use:
     - auth: `width="form"`
     - admin home: `width="dashboard"`
     - site profile, site config, header nav, footer: `width="content"`

2. Card shell
   - `AdminCard` is the stable admin card shell.
   - It delegates to `Surface` and should remain the default card wrapper for admin content.
   - Card internals remain page-owned or feature-owned.

3. Field/control layer
   - `AdminField` is stable as the label/help/slot wrapper.
   - `AdminInput`, `AdminSelect`, and `AdminTextarea` are thin shims over `ui/*` controls.
   - The shims are useful during migration because existing feature code imports admin controls, but they should stay thin.

4. Actions
   - Migrated pages have stopped using `AdminActions` for primary saves.
   - `ActionRow.astro` now exists as the preferred shared action-area wrapper over primitive `Button` plus an explicit status span.
   - `Action.astro` remains only as a compatibility bridge and should not be imported by new work.

5. Feature ownership
   - Site Profile, Site Config, Header Nav, and Footer keep their assembly and controller/data-hook behavior under `features/*`.
   - Shared admin components own only shell, card, field, alert, and control presentation.

## 3. Component classification refresh

| Component | Classification | What it currently does | Why / recommendation | Should Pages/Media depend on it? |
| --- | --- | --- | --- | --- |
| `ui/Button.astro` | stable, keep | Button/link primitive with variants, tones, disabled handling, token hover decoration, and `variant="text" tone="danger"` for destructive text actions. | Proven across auth, admin home, Site Profile, Site Config, Header Nav, Footer. Use destructive text actions for delete/remove controls that should not look like primary saves. | Yes. Use for primary actions and button-like links. |
| `ui/Input.astro` | stable, keep | Token-driven native input wrapper. | Good primitive base for admin and public consumers. | Yes, usually through `AdminInput` for admin. |
| `ui/Select.astro` | stable, keep | Token-driven native select wrapper with style passthrough. | Good primitive base; admin density currently lives in `AdminSelect`. | Yes, usually through `AdminSelect` for admin. |
| `ui/Textarea.astro` | stable, keep | Token-driven native textarea wrapper. | Good primitive base. | Yes, usually through `AdminTextarea` for admin. |
| `ui/Surface.astro` | stable, keep | Generic bordered/padded/radius surface primitive. | Core primitive for `AdminCard`, `AdminAlert`, `SummaryPanel`, and future `Toolbar`. | Yes indirectly through admin wrappers; direct use only for low-level shared wrappers. |
| `ui/Container.astro` | stable, keep | Generic width/padding primitive. | `AdminPageShell` composes it at the page boundary. | No direct Pages/Media use unless building shared shell/layout wrappers. |
| `ui/Panel.astro` | safe to retire after migration | Compatibility wrapper around `Surface`. | No in-scope imports were found. Keeping it as a transition alias is harmless but new work should not use it. | No. Avoid. Remove once legacy imports are confirmed absent. |
| `ui/BtnLk.astro` | keep but constrain usage | Public-style uppercase text link/button. | It is still used by the public home page and is not the admin action primitive. | No. Avoid in admin work. |
| `admin/layout/PageShell.astro` | stable, keep | Admin page frame over `Container`; owns width mode and vertical page rhythm. | Proven by migrated pages. | Yes. Pages/Media routes should adopt it. |
| `admin/layout/PageHeader.astro` | stable, keep | Page title, optional description, optional back link. | Simple and proven. | Yes. |
| `admin/cards/Card.astro` | stable, keep | Admin card shell over `Surface`. | Default shared card system. | Yes. |
| `admin/alerts/Alert.astro` | stable, keep | Status/error/warning alert over `Surface` with protected admin status vars. | Proven on migrated route-level notices. | Yes. |
| `admin/fields/Field.astro` | stable, keep | Label/help/slot wrapper. | Good ownership boundary; does not know control specifics. | Yes. |
| `admin/fields/Input.astro` | transitional shim | Thin wrapper over `ui/Input`. | Useful to preserve admin imports. It adds minimal admin API typing and passthrough. | Yes for now. Keep thin. |
| `admin/fields/Select.astro` | transitional shim | Thin wrapper over `ui/Select` with `density="compact"` support. | Density is currently useful for admin forms. Do not expand it into a form framework. | Yes for now. Keep thin. |
| `admin/fields/Textarea.astro` | transitional shim | Thin wrapper over `ui/Textarea`. | Useful bridge for existing imports. | Yes for now. Keep thin. |
| `admin/fields/ColorField.astro` | stable, keep | Admin color-picker + text input field with sync script. | Real reusable admin pattern. It now delegates text input to `AdminInput` while preserving color hooks. | Yes where color fields exist. |
| `admin/fields/ToggleRow.astro` | stable, keep | Boolean row with readable label/help structure, protected admin field surface, preserved hidden-false behavior, and focus styling. | Reworked before Pages/Media so boolean settings can safely depend on it. | Yes. Use for boolean settings; keep small. |
| `admin/layout/Section.astro` | stable but keep constrained | Section title/description + slot stack. | Works well for feature-owned form groupings. Should remain a lightweight grouping component only. | Yes. Do not make it own card/page layout. |
| `admin/layout/Toolbar.astro` | stable, keep | Toolbar shell over `Surface` with compact padding and optional sticky behavior. | Rebased before Media so filter/action bars align with the shared surface system. | Yes, especially for Media/filter bars. |
| `admin/actions/ActionRow.astro` | stable, keep | Shared action-area wrapper over `Button` plus optional status span and secondary slot. | Preferred action-row abstraction for save/apply/upload rows without page/domain logic. | Yes. Use instead of `Action.astro`. |
| `admin/actions/Action.astro` | safe to retire after migration | Compatibility wrapper over `ActionRow`. | Kept only to avoid breakage if an old import appears. Active Pages/Media imports now use `ActionRow`. | No. Avoid in new work. |
| `admin/cards/SummaryPanel.astro` | stable but rename later | Summary grid over `Surface`; still carries `data-site-config-summary-value` on every value cell. | Used by Site Config, Header Nav, Footer. The name is generic but the data attribute is Site Config-specific leakage. | Avoid for new Pages/Media work unless a route summary is needed; rename/split later. |

## 4. Transitional-wrapper review

### `AdminActions`

Do not use for new work.

`ActionRow.astro` is now the preferred replacement. Existing meaningful Pages/Media usages have been moved to `ActionRow`; `Action.astro` remains only as a compatibility bridge over `ActionRow`.

Current active usage now imports:

```text
features/pages/admin/components/createPage/PageCreateSection.astro -> ActionRow
features/pages/admin/components/editPage/PageEditorActions.astro -> ActionRow
features/media/images/admin/components/ImageMediaPage.astro -> ActionRow
features/media/images/admin/components/EditImageMediaPage.astro -> ActionRow
```

Recommendation:

- New work should import `components/admin/actions/ActionRow.astro`.
- Keep `Action.astro` temporarily for compatibility only.
- Retire `Action.astro` after final search confirms no legacy imports remain.

### `AdminSummaryPanel`

Use cautiously.

Current usage:

```text
pages/admin/site.astro or Site Config feature page
pages/admin/headerNav.astro
pages/admin/footer.astro
```

It is now visually aligned because it delegates to `Surface`, but it still includes `data-site-config-summary-value` in a generic component. That is acceptable as transitional compatibility for Site Config but not ideal for a general summary system.

Recommendation:

- Do not block Pages/Media on this unless those pages need summaries.
- Later split into either:
  - a generic `SummaryGrid` without feature-specific attributes, plus a Site Config adapter, or
  - keep `SummaryPanel` as compatibility and create a new generic name for new work.

### `Panel`

Avoid in all new work.

`Panel.astro` delegates to `Surface` and has no in-scope imports. It can be retired once a final search confirms no legacy call sites remain. Pages/Media should use `AdminCard`, `Surface`, or page-specific feature components instead.

### `BtnLk`

Avoid in admin work.

`BtnLk.astro` is a public-style uppercase text link/button. It remains used by `frontend/src/pages/index.astro`, so it should not be deleted casually, but it is not part of the admin system.

### Admin field shims

`AdminInput`, `AdminSelect`, and `AdminTextarea` are acceptable transitional shims and should be used by Pages/Media for now.

Rules:

- Keep them thin.
- Do not add domain behavior.
- Add only tiny generic passthrough props when needed.
- If a control needs complex behavior, build a named admin pattern or feature-owned component rather than bloating the shim.

### `ToggleRow`

Use for boolean admin settings.

It has been reworked into a stable admin boolean-row pattern with a protected field surface, readable label/help rhythm, preserved hidden-false behavior, and focus styling. Keep it small; do not turn it into a broader field framework.

### `Toolbar`

Use for local editor/filter toolbars.

It now composes `Surface`, preserving the optional sticky behavior while avoiding duplicated surface styling. Media can depend on it for filter/action bars during its migration.

## 5. Pages / Media readiness

### Pages admin readiness

Recommendation: Pages can proceed cleanly.

Pages can now use the current shared system for shell, card, header, field, input, select, textarea, alert, action rows, toggle rows, and buttons. The old `AdminActions` usage in create/edit components has already moved to `ActionRow`, so the Pages migration no longer needs to mix page-frame work with action-wrapper cleanup.

During Pages migration:

1. Adopt `AdminPageShell` at route boundaries.
2. Keep page/template editor behavior in `features/pages/*`.
3. Use `ActionRow` for save/create rows and `ToggleRow` for boolean template settings.

### Media admin readiness

Recommendation: Media has now completed its page-frame/shared-wrapper migration and should get only follow-up visual review or deeper feature-specific cleanup.

The shared blockers have been cleared and exercised:

- Media active save/upload rows use `ActionRow`.
- `AdminToggleRow` is used for boolean settings.
- `AdminToolbar` is used for browse filters.
- Media index, image browse/upload, and image edit views use `AdminPageShell width="content"`.

Media still has feature-specific follow-up candidates that do not block the shared admin system:

- raw file inputs remain native for upload behavior, with admin-safe styling
- image library row layout remains feature-owned
- image path picker remains a separate feature-owned picker component

## 6. Naming and ownership cleanup

Naming now worth fixing before Pages/Media:

1. `components/admin/actions/Action.astro`
   - Misleading because it is an action row, not an action.
   - Now a compatibility bridge over `ActionRow.astro`.
   - Do not import it in new work; retire after migration cleanup.

2. `components/admin/cards/SummaryPanel.astro`
   - Generic name but contains Site Config-specific data attribute behavior.
   - Do not rename immediately unless building a clean generic summary wrapper.
   - Safer later path: create `SummaryGrid.astro` and keep `SummaryPanel.astro` as compatibility if needed.

3. `components/ui/Panel.astro`
   - Now just a `Surface` alias.
   - Safe retirement target after legacy import search.

4. `components/ui/BtnLk.astro`
   - Name is old and style-specific.
   - Keep constrained to public legacy use; do not introduce into admin.

5. `components/admin/fields/ToggleRow.astro`
   - Name is acceptable, but implementation is not yet stable enough.
   - Rebase before increasing usage.

## 7. Suggested next coding pass

Recommended next implementation pass: Pages migration.

The small shared cleanup has been completed:

1. `ActionRow.astro` exists and active Pages/Media save/upload rows import it.
2. `Action.astro` is only a compatibility bridge.
3. `Toolbar.astro` composes `Surface`.
4. `ToggleRow.astro` is stable enough for boolean settings.
5. `SummaryPanel` remains unchanged unless a future target needs a generic summary wrapper.

Then migrate Pages before Media:

- Pages is smaller and should validate the cleaned action-row and toggle-row patterns in create/edit/template flows.
- Media is denser and should follow once Pages confirms the page-frame/action/control system still feels right.

## 8. Definition of done check

This review satisfies the requested audit deliverables:

1. `orion/workflows/admin-cleanup-review.md` exists.
2. Key shared wrappers are reclassified with current reality.
3. Transitional wrappers are explicitly evaluated.
4. Pages/Media readiness is documented.
5. Recommended next coding pass is documented.

## Evidence reviewed

Planning docs:

```text
orion/workflows/component-system-plan.md
orion/workflows/admin-component-audit.md
orion/workflows/admin-ui-ownership-plan.md
```

Shared primitives and admin wrappers:

```text
frontend/src/components/ui/Button.astro
frontend/src/components/ui/Input.astro
frontend/src/components/ui/Select.astro
frontend/src/components/ui/Textarea.astro
frontend/src/components/ui/Surface.astro
frontend/src/components/ui/Container.astro
frontend/src/components/ui/Panel.astro
frontend/src/components/ui/BtnLk.astro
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
frontend/src/components/admin/layout/PageShell.astro
frontend/src/components/admin/layout/Section.astro
frontend/src/components/admin/layout/Toolbar.astro
```

Migrated admin pages sampled:

```text
frontend/src/pages/admin/auth.astro
frontend/src/pages/admin/index.astro
frontend/src/pages/admin/site-profile.astro
frontend/src/pages/admin/site.astro
frontend/src/pages/admin/headerNav.astro
frontend/src/pages/admin/footer.astro
```

Upcoming migration targets sampled:

```text
frontend/src/pages/admin/pages.astro
frontend/src/features/pages/admin/components/createPage/PageCreateSection.astro
frontend/src/features/pages/admin/components/editPage/PageEditorActions.astro
frontend/src/features/media/images/admin/components/ImageMediaPage.astro
frontend/src/features/media/images/admin/components/EditImageMediaPage.astro
```
