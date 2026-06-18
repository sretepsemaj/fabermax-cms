# Site Config Card Apply System

This note explains the current Site Identity & Theme card-apply workflow and the split between the admin page UI and the Orion assistant UI.

It documents the system as it exists now, with Branding, Typography, Theme, and Components moved into the card-owned apply pattern.

Related handoff UI spec:

- `orion/workflows/orion-handoff-card-system.md`

## Goal

Make the admin page the real source of truth for editable card state while keeping Orion useful as:

- a guide
- a card explainer
- a next-step narrator

The assistant should help the admin use the admin UI, not secretly own the final editable state.

## Core principle

For card-owned flow:

1. Orion suggests values by populating the real admin card fields
2. the admin reviews or edits those real fields
3. shared page preview should only update when the card is applied
4. the admin clicks the card's `APPLY` button
5. the admin page writes that card state into shared Orion workflow state
6. the assistant reacts to that state change and advances to the next card
7. `SAVE SETTINGS` remains the only persistence boundary

### Important current UX rules

For Site Config:

- the admin page is the real working surface
- `SAVE SETTINGS` should remain available even during preview/staged draft states
- Orion can populate fields, but Orion does not own the final apply boundary
- card `APPLY` moves workflow context forward
- page save persists whatever is currently shown in the admin page
- `/admin/site` preview should use Site Config as the global theme source for header, main, and footer during Step 02

## Current Branding, Typography, Theme, and Components flow

Branding, Typography, Theme, and Components now use this pattern.

### User flow

1. Orion returns a card draft-ready message
2. Orion-populated values appear in the real admin card fields
3. the admin reviews or edits that card in `/admin/site`
4. the shared preview does not update while typing
5. the admin clicks that card's `APPLY` button
6. the card values are written into shared Orion state
7. the assistant updates to the next card
8. the next card scrolls into view

### Important behavior

- the assistant no longer owns `Apply branding`, `Apply typography`, `Apply theme`, or `Apply components`
- the admin cards own those apply actions
- repeated applies for the same card refresh that card's handoff instead of stacking duplicates
- `Go back` from a handoff returns assistant context to the previous card and scrolls that admin card into view
- `Clear` resets Step 02 back to Branding and scrolls the Branding card into view
- the assistant draft-ready review card should be replaced by the applied handoff card when `APPLY` is clicked
- the preview shell should render from committed card state, not the latest assistant suggestion

## Source-of-truth split

### Assistant UI

Assistant responsibilities:

- explain the current card
- tell the admin what information is needed
- populate the real admin card fields with suggested values
- react when a card is applied
- announce the next card

Assistant should not:

- be the only place where apply happens
- permanently own the editable values for a card
- directly commit preview state before the admin clicks `APPLY`

Primary file:

- `frontend/src/features/orion/admin/assistant/assistantController.ts`

### Admin page UI

Admin page responsibilities:

- render the real card fields
- own card apply buttons
- render staged/applied page state
- write page-driven card state into Orion shared state

Primary files:

- `frontend/src/features/siteConfig/admin/controllers/displayController.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/index.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/shared.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/brandingCard.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/typographyCard.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/themeCard.ts`
- `frontend/src/features/siteConfig/admin/controllers/display/componentsCard.ts`

### Shared Orion state

The assistant and the admin page communicate through shared Orion state stored in frontend storage.

That means:

- the admin page does not directly call assistant UI functions
- the admin page updates shared Orion state
- the assistant listens for Orion state changes and rerenders

Primary files:

- `frontend/src/features/orion/core/storage.ts`
- `frontend/src/features/orion/core/types.ts`

## Current controller structure

To keep the public import path stable, Site Config still imports:

- `frontend/src/features/siteConfig/admin/controllers/displayController.ts`

That file is now only a facade:

- re-exports `initDisplayController`

The real logic is split into:

### `display/index.ts`

Page-level composition layer.

Responsibilities:

- build runtime context
- connect saved site data, labels, and DOM elements
- call render/binding layers

### `display/shared.ts`

Shared display/render logic.

Responsibilities:

- collect DOM elements
- render saved vs preview vs staged state
- split form-display state from committed preview state
- update status text
- keep `SAVE SETTINGS` available as the real page-save boundary
- push committed resolved theme vars into the page
- update summary panel values
- listen for shared Orion state changes
- route Site Config focus events through the shared fixed top-offset card focus helper
- keep Site Config color-field text inputs and picker swatches in sync

### `display/brandingCard.ts`

Branding card-specific logic.

Responsibilities:

- handle admin `Apply branding`
- collect current Branding field values
- write Branding draft state into shared Orion workflow state
- replace assistant handoff messages in place
- scroll Typography into view

### `display/typographyCard.ts`

Typography card-specific logic.

Responsibilities:

- handle admin `Apply typography`
- collect current Typography field values
- write Typography draft state into shared Orion workflow state
- replace the assistant Typography -> Theme handoff card in place
- scroll Theme into view

### `display/themeCard.ts`

Theme card-specific logic.

Responsibilities:

- handle admin `Apply theme`
- collect current Theme field values
- write Theme draft state into shared Orion workflow state
- replace the assistant Theme -> Components handoff card in place
- scroll Components into view
- use the explicit applied Theme fields as the source of truth when Theme is applied

### `display/componentsCard.ts`

Components card-specific logic.

Responsibilities:

- handle admin `Apply components`
- collect current Components field values
- write Components draft state into shared Orion workflow state
- replace the assistant Components -> SEO handoff card in place
- scroll SEO into view

### `assistantController.ts`

Relevant Site Config responsibilities now include:

- handling `Clear` as a reset-to-Branding action for `/admin/site`
- dispatching `orion:site-config-focus-card` so the admin page can visually return to Branding, Typography, Theme, or Components
- forwarding assistant action clicks into the Site Config domain controller with full shared-state context
- rendering handoff-card actions inside the handoff card itself

### `display/types.ts`

Shared runtime/types for the Site Config display layer.

Responsibilities:

- runtime object shape
- display labels
- element references
- saved display shape

## Branding apply algorithm

Current Branding apply flow in `brandingCard.ts`:

1. load current Orion state
2. resolve the current `/admin/site` workflow
3. fall back to a new Site Config workflow if needed
4. use existing draft summary if present
5. read:
   - `site_name`
   - `logo_path`
   - `logo_alt_text`
6. write those values into `draftSummary`
7. set:
   - `domain = site_config`
   - `step = collecting`
   - `activeCardKey = typography`
8. clear transient `summary` and `proposal`
9. remove the old draft-ready review card for Branding
10. insert or refresh the Branding -> Typography handoff card
11. remove the transient card-entry helper if present
12. save Orion state
13. scroll the Typography card into view using the shared fixed top-offset focus helper

## Current preview/apply split

Site Config now uses two render layers on `/admin/site`:

### Form display

This layer can reflect the latest assistant suggestion.

It is used to populate:

- Branding inputs
- Typography inputs
- Theme inputs
- Components inputs
- SEO inputs

### Committed preview

This layer reflects only:

- saved site config
- or card state that has already been committed by `APPLY`

It is used to drive:

- header preview
- main site preview
- footer preview
- branding text/logo shown in the shell
- global theme CSS variables

This means:

- Orion can populate fields before apply
- but the site shell should not change until the admin clicks `APPLY`

## Theme-specific preview rules

Theme required extra rules beyond Branding and Typography.

### Field population

Theme color suggestions should populate:

- the hex text inputs
- and the visible color picker swatches

at the same time.

### Theme apply

When `APPLY` is clicked on Theme:

- the applied Theme must use the explicit Theme field values
- not regenerate from older high-level draft values alone

### `/admin/site` header/footer inheritance

During Step 02 preview on `/admin/site`:

- header preview should inherit Site Config theme colors
- footer preview should inherit Site Config theme colors
- their own saved color overrides should be ignored on this page only

This keeps Step 02 acting as the global site theme source.

Outside `/admin/site`:

- Header Nav and Footer settings can still own their explicit overrides
- those overrides remain intact for their own pages and persisted data

## Why the assistant now updates after admin card apply

This required a second piece:

- the assistant controller had to start listening for shared Orion state changes triggered by the admin page

The assistant now listens for:

- `ORION_STATE_CHANGED_EVENT`
- `storage`
- `focus`

and on those events it:

- reloads Orion state
- updates visible workflow context
- rerenders assistant messages

Without that, the admin card could update state but the assistant UI would remain stale.

## Message replacement strategy

Repeated card applies should not stack duplicate assistant messages.

Card-owned handoffs use replaceable assistant status messages via:

- `replaceKey` on `OrionMessage`
- `upsertMessageAtPath(...)`

Current replace keys used for card handoffs:

- `site-config-branding-handoff`
- `site-config-typography-handoff`
- `site-config-theme-handoff`
- `site-config-components-handoff`
- `site-config-card-entry`

This keeps the assistant calm and avoids repeated stacked transition chatter.

The reusable handoff shape is documented in:

- `orion/workflows/orion-handoff-card-system.md`

## Preview boundary rule

For Branding, Typography, Theme, and Components, the shared shell now follows the same strategy as the top review/status card:

- typing into card inputs does not immediately update the shell
- clicking that card's `Apply` button causes the applied/staged state to render
- the page shell updates at that boundary

This gives each card-owned `Apply` button a clear meaning.

## Save boundary rule

`SAVE SETTINGS` is still the only persistence boundary for Step 02.

That means:

- card apply updates staged Orion/page draft state
- page save persists the full current admin page state
- `SAVE SETTINGS` stays available even when Orion is previewing or staging values
- saving mid-flow is allowed and should still produce the Step 03 assistant handoff

The assistant save-completion message:

- `Site Identity & Theme saved. Let’s move to Pages in Step 03.`

is controlled in:

- `frontend/src/features/orion/admin/assistant/assistantController.ts`

Specifically, it is triggered by the Site Config save completion handler looking for:

- `orion_site_config_saved=1`

## Current known limitation

Branding, Typography, Theme, and Components are migrated.

SEO intentionally does not fully use the same admin-owned apply system.

That is by design for the current MVP:

- Branding is card-owned
- Typography is card-owned
- Theme is card-owned
- Components is card-owned
- SEO is the final direct-edit card before `SAVE SETTINGS`

## Rule of thumb going forward

If a card is admin-owned:

- the assistant should explain it
- the admin card should own the `Apply`
- the shared draft should update on card apply
- the assistant should advance only after that apply

That is the pattern the Branding, Typography, Theme, and Components implementations now establish for the rest of Site Config.
