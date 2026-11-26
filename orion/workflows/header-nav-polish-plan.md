---
kind: reference
domain: none
status: current
---

# Header Nav Polish Plan

This doc transfers the context needed to build Step 03: Header & Navigation quickly and safely.

Use these companion docs first:

- `orion/workflows/header-edit-contract.md` for the Header Nav domain edit guardrails.
- `orion/workflows/site-config-card-apply-system.md` for the assistant/admin apply-state pattern.
- `orion/workflows/language.md` for translation ownership rules.

## Product Goal

Step 03 should help the admin shape the site header and navigation after Site Profile and Site Config are saved.

The admin should be able to:

- choose a header layout/preset
- review logo/site-name display behavior
- adjust nav item labels/order/visibility if supported by current contracts
- adjust header colors, spacing, sticky behavior, borders, and typography-related settings already supported by the domain
- preview changes in the real admin page
- save through the Header Nav page's `SAVE SETTINGS` button

Orion should:

- explain the current Header Nav card or section
- suggest a sensible header/navigation setup based on saved Site Profile and Site Config
- populate the real admin UI fields when possible
- tell the admin to review the admin page UI
- react when the admin-page apply/stage action happens
- hand off to the next setup step when Header Nav is saved

Orion should not:

- directly save Header Nav settings
- own an assistant-only copy of the final editable state
- create a separate Orion direct-save endpoint
- duplicate Header Nav domain rules inside Orion

## Source Of Truth Split

### Domain Service

Header Nav domain persistence belongs here:

```text
backend/app/services/header_nav/commands.py
backend/app/services/header_nav/queries.py
backend/app/services/header_nav/_normalizers.py
backend/app/services/header_nav/_serializers.py
backend/app/models/header_nav.py
backend/app/schemas/header_nav.py
```

Admin and public API boundaries are already split:

```text
backend/app/api/endpoints/admin/header_nav.py
backend/app/api/endpoints/public/header_nav.py
```

The admin save action is:

```text
frontend/src/pages/admin/action/header-nav/save.ts
```

Keep `SAVE SETTINGS` as the durable persistence boundary.

### Admin Page UI

The real Header Nav working surface lives here:

```text
frontend/src/pages/admin/headerNav.astro
frontend/src/features/headerNav/admin/ssr.ts
frontend/src/features/headerNav/admin/api.ts
frontend/src/features/headerNav/admin/components/HeaderNavPage.astro
frontend/src/features/headerNav/admin/components/HeaderNavLayoutSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBrandSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavNavigationSection.astro
frontend/src/features/headerNav/admin/components/HeaderNavBorderSection.astro
frontend/src/features/headerNav/admin/forms/headerNavForm.ts
frontend/src/features/headerNav/admin/forms/headerNavFields.ts
```

The admin page should own editable inputs, preview state, and any card/section apply buttons we add.

### Public Header

Public rendering lives here:

```text
frontend/src/features/headerNav/public/api.ts
frontend/src/features/headerNav/public/styles.ts
frontend/src/features/headerNav/public/layouts/desktop/*
frontend/src/features/headerNav/public/layouts/mobile/MobileHeaderNav.astro
frontend/src/features/pages/public/components/CmsHeaderNav.astro
```

Do not import admin-only logic into public rendering.

### Orion Assistant

Header Nav does not currently have a full Orion domain folder. Build it by following the Site Profile and Site Config shape.

Expected frontend folders:

```text
frontend/src/features/orion/admin/assistant/headerNav/
frontend/src/features/orion/core/workflow/headerNav/
```

Expected backend folder:

```text
backend/app/services/orion/header_nav/
```

Admin Home already has a thin overview step:

```text
backend/app/services/orion/admin_home/steps/header_nav.py
```

Keep that file thin. It should explain and route; it should not become the deep Header Nav domain context.

## Recommended Step 03 Cards

Start small. Header Nav should be useful without becoming a second full page builder.

Recommended first pass cards:

1. `layout`
2. `brand`
3. `navigation`
4. `style`

### `layout`

Purpose:

- choose a supported desktop/mobile header layout preset
- explain what each layout does in plain language
- help the admin choose based on the site's business type and visual style

Owned by domain/admin page:

- supported preset enum/list
- actual selected layout value
- save behavior

Orion can suggest, but must use supported options only.

### `brand`

Purpose:

- decide how the logo/site name should appear in the header
- adjust logo height or brand display settings if the domain already supports them

Important context:

- Site Config owns site name, logo path, and logo alt text.
- Header Nav owns how those values are displayed in the header.

Do not duplicate Site Config branding fields into Header Nav as new truth.

### `navigation`

Purpose:

- review visible navigation items
- explain that page truth belongs to Pages and navigation display belongs to Header Nav
- allow supported label/order/visibility adjustments if current contracts support them

Important context:

- Pages are the long-term owner of actual page records.
- Header Nav controls how navigation appears.
- Do not invent page creation inside Header Nav.

### `style`

Purpose:

- adjust header-specific styling already supported by Header Nav
- explain relation to Site Config global theme

Important context:

- Site Config owns global theme defaults.
- Header Nav can own explicit header overrides if the domain supports them.
- On the Header Nav admin page, previews should make it clear what is global theme inheritance vs header override.

## Apply And Save Pattern

Follow the Site Config pattern.

Recommended flow:

1. Orion asks about one Header Nav card.
2. The admin answers in chat or edits the admin page directly.
3. Orion proposes draft values and populates the real admin fields when possible.
4. Orion review card says to inspect the real admin page.
5. The admin page owns any `APPLY` button for that section/card.
6. The admin-page apply writes staged Header Nav workflow state into shared Orion state.
7. Orion hears the shared state change and advances to the next card.
8. The admin clicks `SAVE SETTINGS` to persist.
9. Orion shows the transfer/handoff card to the next setup step.

Do not add:

- `/orion/v1/header-nav/save-*`
- assistant-side direct-save behavior
- `apply_mode`
- card definitions with visible copy baked in

## Translation Plan

Header Nav already has admin page translations:

```text
backend/app/i18n/en/admin/header_nav/header.json
backend/app/i18n/en/admin/header_nav/layout.json
backend/app/i18n/en/admin/header_nav/brand.json
backend/app/i18n/en/admin/header_nav/navigation.json
backend/app/i18n/en/admin/header_nav/border.json
backend/app/i18n/en/admin/header_nav/options.json
backend/app/i18n/en/admin/header_nav/summary.json
backend/app/i18n/en/admin/header_nav/actions.json
backend/app/i18n/de/admin/header_nav/header.json
backend/app/i18n/de/admin/header_nav/layout.json
backend/app/i18n/de/admin/header_nav/brand.json
backend/app/i18n/de/admin/header_nav/navigation.json
backend/app/i18n/de/admin/header_nav/border.json
backend/app/i18n/de/admin/header_nav/options.json
backend/app/i18n/de/admin/header_nav/summary.json
backend/app/i18n/de/admin/header_nav/actions.json
```

Add Orion-specific Header Nav copy here:

```text
backend/app/i18n/en/admin/orion/header_nav.json
backend/app/i18n/de/admin/orion/header_nav.json
```

Use the Orion domain file for:

- Step 03 starter message
- card entry messages
- card draft-ready messages
- card return/go-back guidance
- card success/handoff messages
- transfer message and button to the next step
- route-offer labels that are specific to the Header Nav assistant flow

Keep generic assistant shell copy in:

```text
backend/app/i18n/{locale}/admin/orion/assistant.json
```

Keep admin page save notices in:

```text
backend/app/i18n/{locale}/admin/header_nav/actions.json
```

## Backend Orion Build Plan

Create a Header Nav Orion service that consumes the real Header Nav domain instead of re-owning it.

Suggested files:

```text
backend/app/services/orion/header_nav/__init__.py
backend/app/services/orion/header_nav/page_context.py
backend/app/services/orion/header_nav/summary_state.py
backend/app/services/orion/header_nav/setup/proposal.py
backend/app/services/orion/header_nav/decide/contract.py
backend/app/services/orion/header_nav/decide/payload.py
backend/app/services/orion/header_nav/decide/service.py
backend/app/services/orion/header_nav/decide/fallbacks.py
backend/app/services/orion/header_nav/cards/registry.py
backend/app/services/orion/header_nav/cards/layout/contract.py
backend/app/services/orion/header_nav/cards/layout/summary.py
backend/app/services/orion/header_nav/cards/brand/contract.py
backend/app/services/orion/header_nav/cards/brand/summary.py
backend/app/services/orion/header_nav/cards/navigation/contract.py
backend/app/services/orion/header_nav/cards/navigation/summary.py
backend/app/services/orion/header_nav/cards/style/contract.py
backend/app/services/orion/header_nav/cards/style/summary.py
```

Keep this MVP-friendly. If a file is not needed yet, do not create ceremony just for symmetry.

The page context should assemble from:

- Admin Home Step 03 overview copy
- saved Header Nav query data
- supported Header Nav presets/options from the real Header Nav domain/frontend contract where available
- saved Site Profile summary for business/site context
- saved Site Config summary for brand/theme context
- current Pages navigation candidates if the Header Nav card needs them

## Frontend Orion Build Plan

Follow the existing domain layout.

Suggested assistant files:

```text
frontend/src/features/orion/admin/api/headerNav.ts
frontend/src/features/orion/admin/assistant/headerNav/index.ts
frontend/src/features/orion/admin/assistant/headerNav/context/labels.ts
frontend/src/features/orion/admin/assistant/headerNav/context/pageContext.ts
frontend/src/features/orion/admin/assistant/headerNav/messages/bootstrap.ts
frontend/src/features/orion/admin/assistant/headerNav/actions/index.ts
frontend/src/features/orion/admin/assistant/headerNav/submit/index.ts
frontend/src/features/orion/admin/assistant/headerNav/workflow/index.ts
frontend/src/features/orion/admin/assistant/headerNav/controller/index.ts
frontend/src/features/orion/admin/assistant/headerNav/controller/completion.ts
```

Suggested core workflow files:

```text
frontend/src/features/orion/core/workflow/headerNav/index.ts
frontend/src/features/orion/core/workflow/headerNav/types.ts
frontend/src/features/orion/core/workflow/headerNav/labels.ts
frontend/src/features/orion/core/workflow/headerNav/messages.ts
frontend/src/features/orion/core/workflow/headerNav/displayState.ts
frontend/src/features/orion/core/workflow/headerNav/review.ts
frontend/src/features/orion/core/workflow/headerNav/cards/types.ts
frontend/src/features/orion/core/workflow/headerNav/cards/index.ts
frontend/src/features/orion/core/workflow/headerNav/cards/layout/definition.ts
frontend/src/features/orion/core/workflow/headerNav/cards/brand/definition.ts
frontend/src/features/orion/core/workflow/headerNav/cards/navigation/definition.ts
frontend/src/features/orion/core/workflow/headerNav/cards/style/definition.ts
```

Remember the Site Config cleanup rule:

- card definitions should be structural
- visible copy comes through labels/i18n
- assistant review cards should not show big duplicated field dumps unless there is a real reason

## Admin Page Apply/Staging Work

Inspect the current Header Nav admin page before deciding how many apply buttons it needs.

Possible MVP approach:

- keep the existing `SAVE SETTINGS` button as the only durable save
- add section-level apply/stage only where visual preview needs a clear boundary
- if the page already previews immediately, decide whether to preserve that behavior or introduce apply boundaries intentionally

If adding section apply buttons, mirror Site Config:

- section handler reads real form values
- handler writes staged Header Nav workflow state to shared Orion storage
- handler updates `activeCardKey`
- handler refreshes/replaces a handoff message instead of stacking duplicates
- handler focuses the next section

## Handoff Direction

Current Step 02 handoff says Header & Navigation is Step 03.

Header Nav should own the transfer message to the next domain.

Decide the next domain before implementation. Likely candidates:

- Pages
- Media
- Footer

Use key shape from `language.md`:

```text
admin.orion.header_nav.transfer.{next_domain}.message
admin.orion.header_nav.transfer.{next_domain}.label
```

## Acceptance Criteria

1. Header Nav keeps domain persistence in `backend/app/services/header_nav`.
2. Orion Header Nav has no direct-save endpoint.
3. Admin Header Nav page remains the real editable UI.
4. `SAVE SETTINGS` remains the durable persistence boundary.
5. Orion can explain and guide Header Nav setup in Step 03.
6. Orion card review messages direct the admin to inspect the admin UI.
7. Header Nav assistant copy loads from `admin/orion/header_nav.json`.
8. Header Nav admin page/action copy stays under `admin/header_nav/*`.
9. Card definitions are structural and do not own visible copy.
10. Admin/public Header Nav boundaries remain separate.
11. Public Header Nav rendering does not import admin-only code.
12. Frontend build passes.
13. Backend import smoke tests pass for changed Header Nav and Orion modules.

## Suggested Implementation Order

1. Read current Header Nav domain service, schemas, and admin page.
2. Confirm whether current admin page already has preview/apply behavior or immediate preview behavior.
3. Add/clean Header Nav admin action translations if needed.
4. Add `admin/orion/header_nav.json` in English and German.
5. Add backend Orion Header Nav page context and proposal/decision skeleton.
6. Add frontend Orion Header Nav domain folder and core workflow folder.
7. Register Header Nav in the assistant domain registry/state flow.
8. Connect Step 02 transfer card to Header Nav if not already wired.
9. Add admin-page shared-state apply/staging only where needed.
10. Run build and backend import smoke tests.

## Smoke Test Ideas

Backend import smoke:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend python3 - <<'PY'
from app.api.endpoints.admin import header_nav
from app.api.endpoints.public import header_nav as public_header_nav
from app.services.header_nav import commands, queries
print('header nav imports ok')
PY
```

Frontend checks:

```bash
cd frontend
npm run build
```

Manual UI checks:

- `/admin/headerNav` loads in English.
- `/admin/headerNav` loads in German.
- Admin Home route button for Header Nav is translated.
- Orion Step 03 starter card is translated.
- Orion answers in the user's language when the user writes in that language.
- Save notice uses `admin/header_nav/actions.json`.
- Public header still renders after save.
