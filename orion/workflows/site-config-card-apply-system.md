---
kind: reference
domain: none
status: current
---

# Site Config Card Apply System

This note documents the current Site Identity & Theme workflow and the pattern Header Nav should follow next.

The important split is simple:

- Orion proposes, explains, routes, and reacts.
- The admin page owns editable card state and card apply buttons.
- The domain service owns durable persistence through `SAVE SETTINGS`.

Related workflow docs:

- `orion/workflows/orion-handoff-card-system.md`
- `orion/workflows/language.md`

## Goal

Keep the admin page as the real working surface while keeping Orion useful as a guide.

Orion should help the admin understand each card, suggest good values, and move through the setup flow. It should not secretly save Site Config or be the only place where apply happens.

## Source Of Truth

### Orion Assistant

Orion is responsible for:

- explaining the current card
- collecting rough intent from the admin
- proposing draft values
- populating the real admin UI fields
- telling the admin to review the admin page
- reacting when an admin-page card is applied
- showing the handoff to the next setup step

Orion is not responsible for:

- directly saving Site Config
- owning the final editable form state
- keeping separate assistant-only versions of the card fields
- exposing assistant-side `Apply` buttons for Site Config cards

### Admin Page UI

The admin page is responsible for:

- rendering the real editable fields
- owning card-level `APPLY` buttons where a visual preview step is useful
- staging applied card state into shared Orion state
- keeping `SAVE SETTINGS` as the durable persistence boundary
- showing the saved and previewed Site Config state

Current card behavior:

- Branding uses admin-page `APPLY`.
- Typography uses admin-page `APPLY`.
- Theme uses admin-page `APPLY`.
- Components uses admin-page `APPLY`.
- SEO is edited on the admin page and persisted by `SAVE SETTINGS`; it does not need an assistant-side save path.

### Domain Service

The Site Config domain service is responsible for durable writes.

The real save path is:

```text
/admin/action/site/save
/admin/v2/site-config
backend/app/services/site_config/commands.py
```

Do not add an Orion direct-save endpoint for this flow.

## Current Flow

1. The admin lands on `/admin/site`.
2. The admin page loads protected admin data, not public site data.
3. Orion starts Step 02 and asks for Branding details.
4. The admin answers in chat or edits the fields directly.
5. Orion proposes draft values and populates the real admin card fields.
6. Orion shows a short review message that tells the admin to inspect the admin page.
7. The admin can edit the real admin fields.
8. For visual cards, the admin clicks that card's `APPLY` button.
9. The admin card writes the applied card state into shared Orion state.
10. Orion hears the state change and advances to the next card.
11. After the final card, Orion shows the transfer card to Header & Navigation.
12. The admin clicks `SAVE SETTINGS` to persist the durable Site Config values.

This keeps the preview/apply loop fast while keeping persistence explicit.

## Removed Legacy Path

The old assistant-owned save path has been removed for Site Config.

Removed concepts:

- `/orion/v1/site-config/save-put`
- `backend/app/services/orion/site_config/setup/save_put.py`
- `applySiteProposal()` in the frontend Orion API client
- `OrionSiteApplyRequest`
- `apply_mode`
- assistant-side Site Config apply buttons

If future domains need the same pattern, they should not recreate those pieces. Use admin-page apply and domain-owned save instead.

## Card Definitions

Site Config card definitions are structural only.

They should describe card keys and fields, not own visible UI copy.

Do not put these in card definitions:

- `entryMessage`
- `successMessage`
- `saveLabel`
- translated button labels
- admin-facing instructional copy

Visible Site Config assistant copy should come from:

```text
backend/app/i18n/{locale}/admin/orion/site_config.json
frontend/src/features/orion/admin/assistant/siteConfig/context/labels.ts
frontend/src/features/orion/core/workflow/siteConfig/labels.ts
```

This mirrors the translation ownership rules in `orion/workflows/language.md`.

## Shared State Mechanics

The admin page and Orion communicate through shared Orion state. The admin page does not call assistant UI functions directly.

Important pieces:

- Shared storage lives in `frontend/src/features/orion/admin/assistant/shared/storage/orionState.ts`.
- The assistant listens for shared state changes and rerenders.
- Admin card apply handlers update the Site Config workflow state.
- Applied card state replaces or refreshes the current handoff card instead of stacking duplicate cards.
- `Go back` returns Orion context to the previous card and focuses that admin card.
- `Clear` resets Step 02 back to Branding and focuses the Branding card.

Useful state fields:

- `domain`
- `step`
- `activeCardKey`
- `summary`
- `draftSummary`
- `proposal`
- `draftProposal`

The key idea is that draft/proposal state can help Orion guide the UI, but the admin page and final save own the actual settings.

## File Map

Backend Orion Site Config:

```text
backend/app/api/endpoints/orion/site_config.py
backend/app/services/orion/site_config/context.py
backend/app/services/orion/site_config/decide.py
backend/app/services/orion/site_config/setup/proposal.py
backend/app/schemas/orion/site_config.py
```

Backend durable Site Config:

```text
backend/app/api/endpoints/admin/site_config.py
backend/app/services/site_config/commands.py
backend/app/services/site_config/queries.py
```

Frontend Orion Site Config assistant:

```text
frontend/src/features/orion/admin/assistant/siteConfig/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/workflow/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/actions/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/submit/index.ts
frontend/src/features/orion/admin/assistant/siteConfig/messages/bootstrap.ts
frontend/src/features/orion/admin/assistant/siteConfig/context/labels.ts
```

Frontend Site Config workflow/core:

```text
frontend/src/features/orion/core/workflow/siteConfig/messages.ts
frontend/src/features/orion/core/workflow/siteConfig/displayState.ts
frontend/src/features/orion/core/workflow/siteConfig/cards/types.ts
frontend/src/features/orion/core/workflow/siteConfig/cards/*/definition.ts
```

Frontend admin page display/apply system:

```text
frontend/src/features/siteConfig/admin/controllers/display/index.ts
frontend/src/features/siteConfig/admin/controllers/display/shared.ts
frontend/src/features/siteConfig/admin/controllers/display/brandingCard.ts
frontend/src/features/siteConfig/admin/controllers/display/typographyCard.ts
frontend/src/features/siteConfig/admin/controllers/display/themeCard.ts
frontend/src/features/siteConfig/admin/controllers/display/componentsCard.ts
```

Admin protected layout loading:

```text
frontend/src/layouts/BaseLayout.astro
frontend/src/layouts/admin/ssr.ts
frontend/src/layouts/public/ssr.ts
```

## Protected Admin Loading

Admin pages should use protected admin endpoints for admin shell data.

Current admin layout sources:

- `/admin/v2/site-config`
- `/admin/v1/header-nav`
- `/admin/v1/footer`
- `/admin/v1/pages`

Public pages should keep using public endpoints through the public SSR loader.

This matters because the admin UI should see draft/admin-owned settings even when public output has a different publication boundary.

## Header Nav Blueprint

Header Nav should follow this same pattern.

Recommended rules:

- Keep Header Nav domain persistence in the Header Nav service and admin endpoint.
- Let Orion explain navigation structure and suggest draft nav items.
- Populate the real Header Nav admin UI fields from Orion drafts.
- Let the admin page own visual apply/staging.
- Keep `SAVE SETTINGS` as the durable persistence boundary.
- Do not create an Orion direct-save endpoint.
- Keep card definitions structural only.
- Put Header Nav assistant copy in `backend/app/i18n/{locale}/admin/orion/header_nav.json`.
- Put Header Nav admin page/action copy in a Header Nav-owned admin namespace.

A good mental model:

```text
Orion says: "Here is the navigation I recommend. Review it on the page."
Admin UI says: "Apply this navigation preview."
Domain save says: "Persist this navigation when SAVE SETTINGS is clicked."
```

## Verification Checklist

For a domain using this pattern, check:

- Orion has no direct-save endpoint for the domain setup flow.
- Assistant review cards tell the admin to inspect the page UI.
- Admin card apply buttons update shared Orion state.
- `SAVE SETTINGS` is the only durable persistence boundary.
- Card definitions do not own visible translated copy.
- Domain assistant copy lives in `admin/orion/{domain}.json`.
- Admin page/action copy lives in that page or domain namespace.
- Admin pages load protected admin data, not public data.
- Frontend build passes.
- Backend import smoke tests pass for changed Orion/domain modules.
