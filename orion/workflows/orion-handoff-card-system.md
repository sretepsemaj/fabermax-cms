---
kind: reference
domain: none
status: current
---

# Orion Handoff Card System

This note defines the reusable assistant handoff pattern for card-to-card and step-to-step workflow transitions.

It exists separately from the card-apply note so we can keep:

- admin/card state architecture
- assistant handoff UI and copy rules

as two clean, reusable systems.

## Goal

Replace stacked transition chat bubbles with one reusable handoff card pattern that:

1. confirms what just happened
2. points to what is next
3. explains what the next card or step controls

The handoff card should feel more like workflow guidance than normal chat.

## Core principle

The assistant should not spam repeated transition messages.

Instead:

- one handoff card is shown for the current transition
- re-applying the same card should replace that handoff in place
- the assistant should stay calm and readable

## Two handoff types

### Card handoff

Used for transitions inside a step, for example:

- Branding -> Typography
- Typography -> Theme
- Theme -> Components
- Components -> SEO

Card handoffs should be minimal:

- no eyebrow
- headline
- body
- optional `Go back` action

### Step handoff

Used for transitions between major steps, for example:

- Site Profile -> Site Identity & Theme
- Site Identity & Theme -> Header & Navigation

Step handoffs may be a little more structured:

- eyebrow allowed
- headline
- body
- route/continue action

## Content rules

Each handoff should do exactly three things:

1. confirm the previous card or step was completed
2. name what comes next
3. explain what the next thing controls

Avoid:

- "You're on Typography"
- "Typography is now active"
- repeated status phrasing
- long instructional paragraphs

## Recommended structure

### Card handoff

- no eyebrow
- headline
- body

Example:

Headline:

`Branding applied. Next, choose the site typography.`

Body:

`This card sets the primary font, plus optional brand and nav fonts. Blank brand or nav fonts inherit the primary font.`

### Step handoff

- eyebrow
- headline
- body
- continue action

Recommended Step 02 -> Step 03 copy:

Eyebrow:

`Next step: Step 03`

Headline:

`Next, let’s set up the header and navigation.`

Body:

`This step controls the header layout, visible links, brand display, and how visitors move through the site.`

## `Go back` action

For card handoffs, the secondary action should be:

- `Go back`

This replaces the older assistant-side idea of:

- `Change something`

## Meaning of `Go back`

`Go back` should be lightweight.

It should:

- set assistant context back to the previous card
- let Orion answer questions from that previous card context
- let Orion suggest revisions for that previous card
- optionally scroll the previous admin card into view
- replace the current handoff card instead of appending a new chat bubble

It should not:

- delete later card values
- force rollback of later cards
- reset the full workflow

So the rule is:

`Go back` changes assistant context, not persisted truth.

### Current Site Config behavior target

For Site Config card handoffs:

- `Go back` should remove the current handoff card
- restore one previous-card context message
- scroll that previous admin card into view using the shared fixed top-offset focus helper
- not append repeated duplicate “You’re on ...” messages

## Replace behavior

Handoff cards should use replace keys instead of stacking duplicate messages.

Examples:

- `site-config-branding-handoff`
- `site-config-typography-handoff`
- `site-config-theme-handoff`
- `site-config-components-handoff`
- `site-config-step-handoff`

If Branding is applied multiple times:

- replace the existing Branding -> Typography handoff
- do not append repeated duplicate bubbles

Each Site Config card should own its own handoff replace key so:

- re-applying Branding refreshes only the Branding handoff
- re-applying Typography refreshes only the Typography handoff
- later card handoffs remain in the thread as part of the workflow record

If `Go back` is used:

- replace the handoff with the previous-card context message
- do not leave the old handoff card in the chat history

## Rendering behavior

Handoff cards should look distinct from normal assistant chat.

Suggested traits:

- subtle tinted background
- light border
- stronger headline
- short body copy
- structured spacing

### Visual rule

Card handoffs should feel lighter and simpler than step handoffs.

That means:

- card handoff: simpler, compact
- step handoff: slightly more structured, eyebrow allowed

## Message shape

Recommended message shape:

```ts
type OrionWorkflowHandoff = {
  kind: 'workflow_handoff';
  scope: 'card' | 'step';
  label?: string;
  headline: string;
  body: string;
};
```

Then assistant messages can carry:

```ts
type OrionMessage = {
  role: 'assistant' | 'user';
  text: string;
  handoff?: OrionWorkflowHandoff;
  actions?: OrionMessageAction[];
  replaceKey?: string;
};
```

This keeps handoff UI separate from:

- plain text messages
- review cards
- proposal cards

## Localization rule

The handoff renderer should not hardcode English text.

Instead:

- renderer owns structure and visuals only
- localized builders provide the copy

This keeps the system ready for:

- English
- German
- later locale-aware Orion guidance

The language-awareness problem can be solved later, but the handoff system should be built in a localization-safe way now.

## Site Config examples

### Branding -> Typography

Headline:

`Branding applied. Next, choose the site typography.`

Body:

`This card sets the primary font, plus optional brand and nav fonts. Blank brand or nav fonts inherit the primary font.`

Action:

- `Go back`

### Typography -> Theme

Headline:

`Typography applied. Next, choose the site theme.`

Body:

`This card sets the main site colors, including page, header, footer, and button styling.`

Action:

- `Go back`

Expected `Go back` behavior:

- return assistant context to Typography
- restore one Typography context message
- scroll the Typography admin card into view

### Theme -> Components

Headline:

`Theme applied. Next, choose the shared components style.`

Body:

`This card controls layout width plus shared corner styling for cards, buttons, and inputs.`

Action:

- `Go back`

### Components -> SEO

Headline:

`Components applied. Next, set the default SEO.`

Body:

`This card sets the default search title and description for the whole site.`

Action:

- `Go back`

### Step 02 save -> Step 03 Header & Navigation

Eyebrow:

`Next step: Step 03`

Headline:

`Next, let’s set up the header and navigation.`

Body:

`This step controls the header layout, visible links, brand display, and how visitors move through the site.`

Action:

- `Continue to Header & Navigation`

## Suggested file direction

The reusable handoff system should likely be split into:

- shared handoff message builder
- shared handoff renderer
- domain-specific localized copy builders

Possible homes:

- `frontend/src/features/orion/core/workflow/shared/handoff.ts`
- `frontend/src/features/orion/admin/assistant/render/workflowHandoffRenderer.ts`

## Recommended implementation order

1. add a reusable `handoff` message shape
2. add a dedicated handoff renderer
3. convert Branding -> Typography first
4. convert Typography -> Theme next using the exact same rules
5. convert the rest of Site Config card transitions
6. convert step-level save transitions

## Final rule

The assistant should use handoff cards to guide workflow progression, while the admin UI remains the place where real card values are reviewed and applied.
