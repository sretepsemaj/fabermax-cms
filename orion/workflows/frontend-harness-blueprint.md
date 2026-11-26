---
kind: reference
domain: none
status: current
---

# Orion Frontend Harness Blueprint

This document captures the frontend harness pattern that now drives Orion-assisted setup flows.

The goal is to keep frontend state, backend routing, and staged preview behavior in sync without letting proposal responses behave like saved data.

## Core Principle

The frontend must treat Orion responses as staged until the admin explicitly clicks the final apply button.

That means:

- summary responses update staged workflow state
- proposal responses update staged workflow state
- staged values may preview in the UI
- nothing persists until the final apply action runs

## Recommended Frontend Shape

```text
frontend/src/features/orion/admin/api/<domain>.ts
frontend/src/features/orion/admin/assistant/steps/<domain>Step/
  index.ts
  submit.ts
  actions.ts
  workflow.ts
frontend/src/features/orion/core/workflow/<domain>/
  types.ts
  messages.ts
  displayState.ts
  displayView.ts
  cards/
    index.ts
    <card>/definition.ts
```

## Frontend Responsibilities

### `admin/api/<domain>.ts`

Owns transport only:

- `decide...Route(...)`
- `fetch...Proposal(...)`
- `save...Proposal(...)`

No workflow branching should live here.

### `assistant/steps/<domain>Step/submit.ts`

Owns message submission and staged state updates.

Recommended flow:

1. call `decide`
2. short-circuit non-update answers
3. call `proposal` only for update modes
4. merge returned summary into workflow state
5. store returned proposal in workflow state
6. move workflow to `summary_ready`
7. render review actions

Important:

- proposal responses should not trigger persistence
- submit handlers should not auto-run `apply_proposal`

### `assistant/steps/<domain>Step/actions.ts`

Owns explicit user actions only.

Recommended actions:

- `confirm_summary`
- `edit_summary`
- `edit_<card>`
- `apply_proposal`

Important:

- only `apply_proposal` should call the save endpoint
- `confirm_summary` may advance cards or move to final proposal review, but it must not persist

### `assistant/steps/<domain>Step/workflow.ts`

Owns workflow transitions:

- collecting
- summary_ready
- proposal_ready
- applied

This file should be the human-readable state machine for the domain.

## Site Profile Reference Flow

Site Profile uses a two-card staged flow:

1. `site_type`
2. `starter_pages`
3. final `proposal_ready`
4. final `apply_proposal`

Recommended behavior:

1. admin sends a site-type message
2. frontend stores staged summary and proposal
3. assistant shows `Apply site type`
4. admin clicks `Apply site type`
5. workflow advances to starter pages
6. admin sends a starter-pages message
7. frontend stores staged summary and proposal
8. assistant shows `Apply starter pages`
9. admin clicks `Apply starter pages`
10. workflow moves to `proposal_ready`
11. assistant shows final `Apply site profile`
12. only that button persists to the backend

## Staged Preview Rules

`displayState.ts` and `displayView.ts` may project staged values into the admin UI, but only as preview state.

Recommended rules:

- staged summary may preview partial card changes
- staged proposal may preview final assembled data
- preview status text must make it clear the values are not persisted yet
- once workflow becomes `applied`, preview falls back to saved backend data

## Anti-Patterns To Avoid

Do not:

- auto-apply when a proposal response arrives
- auto-apply because the user typed a generic confirmation message
- treat `proposal_ready` as equivalent to saved state
- label intermediate card confirmations as `Save` when they only advance staged workflow state

## Label Guidance

For staged card review:

- use `Apply <card>`

For final persistence:

- use `Apply <domain>`

Examples:

- `Apply site type`
- `Apply starter pages`
- `Apply site profile`

This keeps the UI honest:

- card-level apply means “accept this staged card result”
- final apply means “persist the assembled domain result”

## Save Contract Rule

The frontend should assume exactly one persistence boundary per domain flow unless the domain is explicitly designed otherwise.

For Site Profile, that boundary is:

- final `apply_proposal`

## Reuse Guidance

When building future domains:

1. copy the same staged workflow shape
2. keep preview separate from persistence
3. keep action labels aligned with actual behavior
4. make `workflow.ts` the source of truth for state transitions
5. document any domain-specific exceptions directly in the domain step folder
