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

1. the admin edits the real admin card fields
2. shared page preview should only update when the card is applied
3. the admin clicks the card's `Apply` button
4. the admin page writes that card state into shared Orion workflow state
5. the assistant reacts to that state change and advances to the next card
6. `SAVE SETTINGS` remains the only persistence boundary

### Important current UX rule

For Site Config:

- the admin page is the real working surface
- `SAVE SETTINGS` should remain available even during preview/staged draft states
- assistant card apply moves workflow context forward
- page save persists whatever is currently shown in the admin page

## Current Branding, Typography, Theme, and Components flow

Branding, Typography, Theme, and Components now use this pattern.

### User flow

1. Orion returns a card draft-ready message
2. the admin reviews or edits that card in `/admin/site`
3. the shared preview does not update while typing
4. the admin clicks that card's `Apply` button
5. the card values are written into shared Orion state
6. the assistant updates to the next card
7. the next card scrolls into view

### Important behavior

- the assistant no longer owns `Apply branding`, `Apply typography`, `Apply theme`, or `Apply components`
- the admin cards own those apply actions
- repeated card applies refresh the same assistant handoff instead of stacking duplicate messages
- `Go back` from a handoff returns assistant context to the previous card and scrolls that admin card into view
- `Clear` resets Step 02 back to Branding and scrolls the Branding card into view

## Source-of-truth split

### Assistant UI

Assistant responsibilities:

- explain the current card
- tell the admin what information is needed
- react when a card is applied
- announce the next card

Assistant should not:

- be the only place where apply happens
- permanently own the editable values for a card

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
- update status text
- keep `SAVE SETTINGS` available as the real page-save boundary
- push resolved theme vars into the page
- update summary panel values
- listen for shared Orion state changes
- route Site Config focus events through the shared fixed top-offset card focus helper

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
9. replace the assistant handoff message
10. replace the assistant Typography entry message
11. save Orion state
12. scroll the Typography card into view using the shared fixed top-offset focus helper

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

- `site-config-card-handoff`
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

SEO does not yet fully use the same admin-owned apply system.

So the current flow is intentionally mixed:

- Branding is card-owned
- Typography is card-owned
- Theme is card-owned
- Components is card-owned
- later cards still need to be migrated

## Recommended next migration order

1. SEO

SEO is the best next target because it now sits directly behind the Components handoff and is the last remaining Site Config card still using assistant-owned apply behavior.

## Rule of thumb going forward

If a card is admin-owned:

- the assistant should explain it
- the admin card should own the `Apply`
- the shared draft should update on card apply
- the assistant should advance only after that apply

That is the pattern the Branding, Typography, Theme, and Components implementations now establish for the rest of Site Config.
