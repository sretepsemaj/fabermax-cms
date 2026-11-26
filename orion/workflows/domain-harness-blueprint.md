---
kind: reference
domain: none
status: current
---

# Orion Domain Harness Blueprint

This document turns the current Site Profile implementation into a reusable pattern for future Orion domains.

The goal is not to copy Site Profile blindly. The goal is to reuse the same harness shape:

- domain context
- decide router
- card registry
- compact proposal step
- save/apply step
- structured logs
- frontend forwarding flow

If we keep this shape stable, future domains become much easier for humans and agents to build.

## What a Domain Harness Is

A domain harness is the complete contract for one Orion domain.

Examples:

- `site_profile`
- `site_config`
- `header_nav`
- `footer`
- future customer-support or product-help domains

Each domain harness should answer:

1. what this domain is allowed to edit
2. how it decides what kind of admin request happened
3. how it routes card-specific updates
4. how it creates compact model payloads
5. how it saves approved results
6. how it logs request, payload, and response events

## Core Domain Pattern

The current recommended Orion pattern is:

1. `decide` sees the broad context
2. `decide` classifies the admin request
3. non-update modes end at `decide`
4. update modes forward a compact handoff to `proposal`
5. `proposal` uses card-specific compact context
6. `save-post` persists only approved proposal output

This keeps:

- broad routing in one place
- compact extraction in one place
- frontend mostly as a forwarding layer

## Route Convention

Recommended Orion domain routes:

- `POST /decide`
- `POST /proposal`
- `PUT /save-put` when the Orion save step persists through a PUT-style admin write contract
- `POST /save-post` when the Orion save step persists through a POST-style admin write contract

For migrations, prefer a compatibility-first rollout:

1. add the new canonical route
2. keep the legacy route temporarily as an alias
3. switch frontend to the canonical route
4. verify logs and production traffic
5. remove the legacy alias after validation

## Backend Blueprint

Recommended backend shape for a domain:

```text
backend/app/services/orion/<domain>/
  __init__.py
  page_context.py
  summary_state.py
  decide/
    __init__.py
    contract.py
    payload.py
    fallbacks.py
    logging.py
    service.py
  cards/
    __init__.py
    registry.py
    <card_a>/
      __init__.py
      contract.py
      summary.py
    <card_b>/
      __init__.py
      contract.py
      summary.py
  setup/
    __init__.py
    propose.py
    save_post.py
```

### File Roles

#### `page_context.py`

Owns domain-wide context and page-level instructions.

Examples:

- allowed templates
- card order
- page purpose
- setup step location

#### `summary_state.py`

Owns summary merge behavior.

Examples:

- which fields belong to which card
- how additive summary updates merge
- how active card is inferred from summary state

#### `decide/contract.py`

Owns router contract data:

- system prompt
- JSON schema
- valid modes
- valid card keys
- valid target domains
- proposal task mapping

#### `decide/payload.py`

Owns the broad context assembly for `decide`.

Examples:

- build decide model input
- resolve active card from the payload

#### `decide/fallbacks.py`

Owns non-model or post-model recovery logic:

- phrase aliasing
- guessed target card
- guessed target domain
- fallback answer shaping

#### `decide/logging.py`

Owns structured `decide` runtime events:

- payload log
- service response log

#### `decide/service.py`

Owns orchestration only:

1. build payload
2. log payload
3. call model
4. normalize output
5. apply fallbacks
6. emit final decision

#### `cards/registry.py`

Owns card resolution.

It should know:

- which cards exist
- each card contract
- each card fallback answer logic
- each card summary handler

This registry should be the backend source of truth for card routing.

#### `cards/<card>/contract.py`

Owns card rules and structure:

- allowed fields
- required fields
- field help
- fallback answer behavior
- optionally out-of-scope routing hints

#### `cards/<card>/summary.py`

Owns the card-specific compact proposal payload and summary result.

This is where we want future payload trimming to happen.

#### `setup/propose.py`

Owns proposal orchestration:

1. accept the compact handoff
2. resolve the card through registry
3. call the card summary handler
4. merge summary
5. derive final proposal
6. log payload and service response

#### `setup/save_post.py`

Owns persistence only:

- take approved proposal
- convert to domain write model
- save to the database

## Frontend Blueprint

Recommended frontend shape for a domain:

```text
frontend/src/features/orion/admin/api/<domain>.ts
frontend/src/features/orion/admin/assistant/steps/<domain>Step/
  index.ts
  submit.ts
  actions.ts
  workflow.ts
frontend/src/features/orion/core/workflow/<domain>/
  types.ts
  merge.ts
  messages.ts
  cards/
    index.ts
    <card_a>/
      definition.ts
      types.ts
      review.ts
    <card_b>/
      definition.ts
      types.ts
      review.ts
```

### Frontend Roles

#### `admin/api/<domain>.ts`

Owns the API transport only.

It should expose:

- `decide...Route(...)`
- `fetch...Proposal(...)`
- `savePosted...Proposal(...)`

#### `assistant/steps/<domain>Step/index.ts`

Owns the public controller object for the step.

Keep this file small.

#### `submit.ts`

Owns submit routing:

1. call `decide`
2. if not `update_card`, handle directly
3. if `update_card`, forward the compact handoff to proposal
4. merge summary and update workflow

#### `actions.ts`

Owns button and review actions:

- confirm
- edit
- apply

#### `workflow.ts`

Owns workflow transitions and shared helpers.

Examples:

- collecting state
- proposal ready state
- current card draft lookup
- confirm draft flow

#### `core/workflow/<domain>/cards/...`

Own card definitions:

- card key
- card title
- next card
- entry message
- success message
- `draftFromSummary(...)`

## Decision Contract

Recommended `decide` output shape:

```json
{
  "mode": "update_card",
  "domain_key": "site_profile",
  "card_key": "site_type",
  "topic": "primary_work",
  "should_change_draft": true,
  "message": "im a plumber and I need a website for online customers",
  "proposal_task": "site_profile_site_type_summary",
  "confidence": "high",
  "reason": "Admin provided primary work and business context for the active Site Type card.",
  "request_id": "req_...",
  "workflow_id": "wf_..."
}
```

### Why this shape works

It gives us:

- routing result
- compact training artifact
- future eval record
- stable handoff into proposal

### Decide Modes

The current stable set is:

- `update_card`
- `answer_question`
- `save_card`
- `switch_card`
- `redirect_domain`
- `off_topic`

These should be defined in the domain contract, not scattered through multiple files.

## Proposal Handoff Contract

Frontend should forward a compact proposal request, not rebuild broad meaning.

Example:

```json
{
  "mode": "update_card",
  "domain_key": "site_profile",
  "card_key": "site_type",
  "topic": "primary_work",
  "should_change_draft": true,
  "message": "im a plumber and I need a website for online customers",
  "proposal_task": "site_profile_site_type_summary"
}
```

Important principle:

- frontend forwards
- backend resolves

That means frontend should not know Python modules or card summary file paths.

## Compact Proposal Payload Rules

Proposal payloads should be smaller than `decide` payloads.

By the time proposal runs, we already know:

- which domain
- which card
- which task

So proposal usually does not need:

- broad page context
- broad domain context
- out-of-scope routing hints
- unrelated card rules

Proposal usually does need:

- current admin message
- current staged draft for the target card
- card-specific allowed fields
- required fields
- field help
- compact extraction rules
- output shape

### Current proven result

In Site Profile:

- `site_type` proposal payload dropped from about `1901` input tokens to about `1094`
- `starter_pages` proposal payload dropped from about `1902` to about `1148`, then lower again after trimming

That is the kind of win we want every domain harness to aim for.

## Logging Blueprint

Each domain should log these runtime layers:

```text
logs/runtime/orion/<domain>/setup/decide/endpoint/
logs/runtime/orion/<domain>/setup/decide/service/
logs/runtime/orion/<domain>/setup/decide/payload/
logs/runtime/orion/<domain>/setup/proposal/endpoint/
logs/runtime/orion/<domain>/setup/proposal/service/
logs/runtime/orion/<domain>/setup/proposal/payload/
```

### Meanings

#### `endpoint`

What came into the API boundary.

#### `service`

What the backend normalized and returned.

#### `payload`

What `model_input` was actually sent to the model.

This is the most important layer for cost and context analysis.

## Domain Build Checklist

When building a new domain, answer these in order.

### 1. Domain definition

- what is the domain key?
- what admin page/step owns it?
- what cards exist?
- what fields belong to each card?

### 2. Decide design

- what modes are allowed?
- what broad context does the router need?
- which modes terminate at `decide`?
- which modes continue to `proposal`?

### 3. Card contracts

- what fields are allowed?
- which are required?
- what is out of scope for routing?
- what fallback answer should this card give?

### 4. Proposal design

- what `proposal_task` labels exist?
- what compact payload does each card need?
- what output shape should each card summary return?

### 5. Summary merge behavior

- how do summaries merge?
- which fields are card-owned?
- when is additive merge allowed?

### 6. Save behavior

- what proposal fields persist?
- what is staging only?
- what data should not be saved yet?

### 7. Logs

- endpoint request log
- service response log
- payload log
- `Makefile` shortcuts for inspection

### 8. Validation

Test at least:

- update-like content turn
- question turn
- save-like turn
- switch-card turn
- off-topic turn
- one additive edit turn if relevant

And inspect:

- decision response quality
- payload size
- output quality

## When to Stop Adding Context

A good rule:

- `decide` gets broad context
- `proposal` gets narrow context

If a proposal payload starts looking like a second router payload, it is probably too big.

## Harness Quality Standard

A domain harness is in good shape when:

1. `decide` outputs are stable and loggable
2. proposal payloads are compact and card-specific
3. frontend mainly forwards and renders
4. card registry is the backend source of truth
5. logs make cost and behavior easy to inspect
6. another agent could copy the pattern without reverse-engineering the domain

## Current Reference Domain

Right now, `site_profile` is the best reference domain for this blueprint because it includes:

- modular `decide/`
- card registry
- compact proposal handoff
- proposal payload trimming
- structured runtime logging
- frontend forwarding flow

It should be the first domain we copy from when building the next one.
