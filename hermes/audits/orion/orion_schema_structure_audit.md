# Orion schema and file structure audit

## Scope

Reviewed with focus on future domain growth:

- `backend/app/schemas/orion.py`
- `backend/app/services/orion/site_profile/`
- `backend/app/services/orion/site/`
- `backend/app/services/orion/pages/contact/`
- `backend/app/api/endpoints/orion/`
- `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/core/workflow/`
- `frontend/src/features/orion/admin/client/steps/`

## Executive summary

Short version: yes, the current structure works for the first few Orion flows, but it is already showing the shape of future confusion.

The main issue is not just file size. It is that Orion currently mixes three different axes in a single place:

1. domain contracts (`site_profile`, `site`, `pages/contact`)
2. workflow contracts (`summary`, `decision`, `proposal`, `apply`, `capabilities`)
3. cross-cutting workflow/UI types (`message`, `labels`, `workflow state`, step controllers)

That mix is manageable with 2-3 domains. It gets noisy quickly once Orion adds more page domains, more site-level setup domains, or any reusable workflow behavior.

My recommendation:

- split backend schemas by domain now
- extract only a small shared Orion workflow layer now
- keep most proposal/summary payloads domain-specific
- split frontend domain types now as well
- avoid building a deeply generic "one Orion engine to rule them all" until at least one more page/settings domain proves the pattern

## Current observations

### Backend

#### `backend/app/schemas/orion.py`

This file is already carrying all of the following:

- site profile summary/capabilities/decision/proposal/apply models
- site settings summary/capabilities/decision/proposal/apply models
- contact page summary/capabilities/proposal/apply models
- shared literals like confidence

At 282 lines, size alone is not alarming. The structural smell is stronger than the line count:

- the file is organized by feature domain, but all domains are co-located
- the summary/decision/proposal/apply pattern repeats across domains
- domain-specific enums and shared workflow concepts live side by side
- every endpoint/service imports from the same broad module: `app.schemas.orion`

That means each new Orion domain increases:

- import crowding
- merge conflict likelihood
- mental load when searching types
- temptation to over-generalize too early

#### Backend service layout

Current backend domain folders are directionally good:

- `services/orion/site_profile/`
- `services/orion/site/`
- `services/orion/pages/contact/`

This is the strongest part of the current design. It already hints at domain separation.

But the internal naming is slightly uneven:

- `site_profile` uses `summary.py`, `decide.py`, `commands.py`, `capabilities.py`, `queries.py`, `pages.py`
- `site` uses `queries.py`, `decide.py`, `commands.py`
- `pages/contact` uses `queries.py`, `commands.py`

The intent is understandable, but "queries" currently means more than data reads. For example:

- `site/queries.py` contains capability construction and summarization logic
- `pages/contact/queries.py` contains capability construction and summary creation, not persistence/data queries

That naming will get more misleading as domains grow.

#### Backend endpoint layout

`backend/app/api/endpoints/orion/` is mostly aligned with domain boundaries:

- `site_profile.py`
- `site.py`
- `pages/contact.py`

This is a reasonable route layout.

But the package export file is a smell:

- `backend/app/api/endpoints/orion/__init__.py` currently only exports `site_profile`

That suggests the endpoint package structure has not yet been normalized as Orion expanded.

### Frontend

#### `frontend/src/features/orion/core/types.ts`

This file is doing too much. It currently mixes:

- site profile domain types
- site settings domain types
- contact page domain types
- workflow state unions
- assistant UI message/review types
- labels for every domain

This creates a few problems:

- domain-specific types become global by default
- workflow unions must be edited every time a new domain is added
- step controllers import a giant type barrel
- UI concerns and API/domain concerns are tightly coupled

`OrionLabels` is especially large and likely to keep growing with every new domain.

#### Frontend workflow organization

There is a good start here:

- `core/workflow/siteProfile/`
- `core/workflow/siteSettings/`
- `core/workflow/contactPage/`
- `core/workflow/shared/`

This is the right direction.

But there are still signs of partial migration / mixed abstraction levels:

- site profile has a richer local module surface (`display`, `intents`, `merge`, `messages`, `review`, `route`, `types`)
- site settings has only `intents` and `merge`, while generic message rendering lives elsewhere
- contact page has almost no local workflow structure yet
- `core/workflow/router.ts` exports only `./siteProfile/route`
- `core/messages.ts` contains branching logic for all domains instead of domain-owned presenters
- `admin/api.ts` centralizes all domain API calls in one file

So the frontend is halfway between:

- a domain-split architecture
- and a global Orion-core architecture

That is exactly the point where it is worth choosing a cleaner long-term pattern.

#### Frontend step controllers

The three step files are substantial and highly parallel:

- `siteProfileStep.ts` (240 lines)
- `siteSettingsStep.ts` (244 lines)
- `contactPageStep.ts` (213 lines)

This duplication is not automatically bad. Right now it provides clarity.

But it does reveal repeatable concepts worth extracting carefully:

- confirm -> propose -> apply lifecycle
- action handling for `confirm_summary`, `edit_summary`, `apply_proposal`
- per-domain summary/proposal type guards
- repeated try/catch UI flows

The danger is extracting too much too soon and hiding real domain differences behind generic callbacks.

## Answers to the requested questions

## 1. Is `backend/app/schemas/orion.py` becoming too large for future Orion domains?

Yes.

Not because 282 lines is inherently too large, but because it is becoming the wrong aggregation boundary.

It is already the single contract module for three different domains:

- `site_profile`
- `site`
- `pages/contact`

If Orion adds more domains like:

- home page
- content page
- images page
- footer/header setup
- navigation setup
- SEO setup
- business info/contact details

then `schemas/orion.py` becomes the dumping ground for every setup workflow contract.

That makes the file a scaling bottleneck even before it becomes numerically large.

Conclusion: split now, before more domains land.

## 2. Should Orion schemas be split by domain?

Yes.

Recommended split:

- `schemas/orion/site_profile.py`
- `schemas/orion/site.py`
- `schemas/orion/pages/contact.py`
- shared workflow/request metadata in a small common module

Good candidates for shared extraction:

- decision confidence
- model metadata payload shape
- possibly generic wrapper types for `*Data` if you want them
- possibly base request shapes like `message + current_summary/current_draft`, but only if it actually reduces duplication without obscuring meaning

What should not be forced into shared models yet:

- `Summary`
- `Proposal`
- `Capabilities`
- domain-specific decision `mode` enums
- page-specific content schemas

Because those are where real domain divergence will happen.

## 3. What backend structure would best support many future Orion domains without confusion?

Use domain-first organization, with a thin shared Orion workflow layer.

Recommended backend shape:

```text
backend/app/
  schemas/
    orion/
      __init__.py
      shared.py
      site_profile.py
      site.py
      pages/
        __init__.py
        contact.py

  services/orion/
    shared/
      __init__.py
      model_metadata.py
      decisions.py
      prompts.py           # only if prompt helpers become truly shared
      types.py             # only if needed; do not mirror schemas blindly
    site_profile/
      __init__.py
      capabilities.py
      decision.py
      summary.py
      proposal.py
      apply.py
      utils.py
      page_defaults.py
    site/
      __init__.py
      capabilities.py
      decision.py
      summary.py
      proposal.py
      apply.py
      utils.py            # optional; only if it appears
    pages/
      __init__.py
      contact/
        __init__.py
        capabilities.py
        summary.py
        proposal.py
        apply.py
        decision.py       # only when/if contact gets routing logic
        utils.py          # optional

  api/endpoints/orion/
    __init__.py
    site_profile.py
    site.py
    pages/
      __init__.py
      contact.py
```

Why this works:

- one place per domain for schemas
- one place per domain for behavior
- small shared layer for only truly common workflow concepts
- endpoint imports stay narrow and obvious
- page domains can scale under `pages/`

Naming note:

Prefer `decision.py`, `summary.py`, `proposal.py`, `apply.py` over `queries.py` and `commands.py` inside Orion.

Reason: Orion service files are not classic CRUD services. They are workflow stages. Naming them after workflow stage matches the actual architecture better.

## 4. Should the frontend Orion types also be split by domain?

Yes.

I would split frontend Orion types now.

Current `core/types.ts` is mixing:

- assistant UI types
- global workflow types
- site profile contracts
- site settings contracts
- contact page contracts
- large labels surface

Recommended frontend type structure:

```text
frontend/src/features/orion/
  core/
    types/
      assistant.ts       # OrionMessage, OrionReviewCard, OrionMessageAction
      workflow.ts        # OrionWorkflowDomain, OrionWorkflowStep, generic workflow state shells
      labels.ts          # shared labels only; domain labels split further if needed
      shared.ts          # DecisionConfidence, ModelMetadata, reusable request helpers
      index.ts
    workflow/
      shared/
        confirmation.ts
        text.ts
        controller.ts    # OrionStepController
      siteProfile/
        types.ts
        merge.ts
        messages.ts
        review.ts
        route.ts
        index.ts
      siteSettings/
        types.ts
        merge.ts
        messages.ts
        intents.ts
        index.ts
      contactPage/
        types.ts
        messages.ts
        merge.ts         # only if needed
        index.ts
    api/
      shared.ts          # generic response unwrap helpers if useful
      siteProfile.ts
      site.ts
      pages/
        contact.ts
      index.ts
```

That keeps global Orion core small, and pushes domain contracts back into domain modules.

## 5. Are there shared types/patterns we should extract now?

Yes, but only the stable ones.

### Extract now

#### Decision confidence

Backend and frontend both repeat:

- `low | medium | high`

This is safely shared.

#### Model metadata / model execution metadata

You already pass things like:

- `model_status`
- `model_input`
- nested `model.provider/name/usage`

This is a cross-cutting Orion concern. Give it a named shape instead of repeating ad hoc `dict[str, object]` / `Record<string, unknown>` everywhere.

Example conceptually:

- `OrionModelMetadata`
- `OrionModelTrace`
- `OrionModelExecution`

Even if fields stay loose, the concept should be named.

#### Shared workflow action IDs

Frontend `confirm_summary | edit_summary | apply_proposal` is stable enough to live in shared assistant/workflow UI types.

#### Generic controller interface

Frontend `OrionStepController` is a good shared abstraction already.

Keep it, but avoid making it more magical yet.

### Maybe extract soon, but only lightly

#### Summary request

There is a repeated pattern:

- `message`
- optional current summary/content/context

But the second field differs materially by domain:

- `current_summary`
- `page_id`
- `current_content`

So I would not over-genericize this into one universal request model yet. A tiny base like `OrionMessageRequest` is fine; a universal `OrionSummaryRequest[T]` is probably premature.

#### Proposal request

Pattern exists:

- mostly `summary`
- sometimes `content` too

You can share only a conceptual base if useful, not a mandatory generic contract.

#### Apply request
n
Pattern exists:

- some domains apply just `proposal`
- some need `page_id + proposal`

Again: share lightly if at all.

### Do not extract yet

#### Decision mode/operation as one universal enum

Operation is more shareable than mode.

- `create_draft`, `patch_draft`, `answer_question`, `redirect_to_step`, `confirm_draft`, `unknown` are currently shared
- `mode` is domain-phrased and likely to keep diverging

Recommendation:

- shared `operation`
- domain-specific `mode`

#### Universal summary/proposal/capabilities base classes

These look similar today, but they represent different kinds of business objects.

Shared inheritance here often causes future pain:

- optional-field sprawl
- `metadata` becoming a junk drawer
- fake uniformity across unlike domains

## 6. What should stay shared, and what should remain domain-specific?

### Keep shared

Backend and frontend:

- decision confidence
- maybe decision operation
- model metadata / model status shape
- message/review/action UI primitives
- workflow state shell (`domain`, `step`, `summary`, `proposal`)
- generic step controller interface
- helper text/list utilities
- maybe generic API unwrap helpers

### Keep domain-specific

- summary payloads
- proposal payloads
- capabilities payloads
- apply request payloads
- decision modes
- page content structures
- merge behavior
- review card rendering
- prompt/routing rules
- missing-field semantics
- labels that are specific to a domain/step

Rule of thumb:

If a type encodes business meaning, keep it domain-specific.
If a type encodes workflow plumbing or UI plumbing, consider sharing it.

## 7. What is the safest migration path from the current structure?

Use a staged, compatibility-first migration.

## Staged migration plan

### Stage 0: freeze the target pattern in Site Settings

Before broad refactors, agree on the target shape using the already-emerging domains:

- site profile
- site settings
- contact page

Document the intended boundaries first.

### Stage 1: split backend schemas without changing API behavior

Create new files:

- `backend/app/schemas/orion/shared.py`
- `backend/app/schemas/orion/site_profile.py`
- `backend/app/schemas/orion/site.py`
- `backend/app/schemas/orion/pages/contact.py`
- `backend/app/schemas/orion/__init__.py`

Then:

- move classes from `schemas/orion.py` into domain modules
- re-export them from `schemas/orion/__init__.py`
- temporarily preserve old import paths by keeping `schemas/orion.py` as a shim if needed

Safest compatibility shim example:

- old imports keep working short-term
- new code imports from `app.schemas.orion.site_profile`, etc.

Goal: no runtime behavior change, only file movement.

### Stage 2: normalize backend service file names

Without changing logic, rename workflow-stage files toward:

- `decide.py` -> `decision.py` (optional but recommended)
- `queries.py` -> `summary.py` and/or `capabilities.py`
- `commands.py` -> `proposal.py` and `apply.py`

Do this one domain at a time, starting with `site` or `contact`, since `site_profile` has the most accumulated surface area.

Goal: file names describe workflow stage, not generic service verb.

### Stage 3: split frontend types by concern

Create:

- `core/types/assistant.ts`
- `core/types/workflow.ts`
- `core/types/shared.ts`
- domain `types.ts` under each workflow domain

Then:

- move site profile types fully into `workflow/siteProfile/types.ts`
- create `workflow/siteSettings/types.ts`
- create `workflow/contactPage/types.ts`
- keep `core/types.ts` as a temporary barrel that re-exports old names

Goal: imports migrate incrementally instead of breaking all at once.

### Stage 4: split frontend API module by domain

Replace `frontend/src/features/orion/admin/api.ts` with:

- `admin/api/siteProfile.ts`
- `admin/api/site.ts`
- `admin/api/pages/contact.ts`
- `admin/api/index.ts`

This keeps API contracts aligned to domain modules and reduces giant import surfaces.

### Stage 5: move domain presentation logic beside each domain

Current `core/messages.ts` branches on domain. Gradually move that to domain-owned modules:

- site profile already mostly does this
- add `siteSettings/messages.ts`
- add `contactPage/messages.ts`

Then shrink `core/messages.ts` into either:

- a tiny dispatcher, or
- remove it entirely if the step controller owns message creation

### Stage 6: only after two+ domains stabilize, extract deeper shared abstractions

After at least one more page/settings domain exists, reevaluate whether to share:

- generic decision request/result helpers
- generic summary/proposal/apply patterns
- common domain registration/router tables

Do not extract these before the pattern is proven.

## 8. What should we avoid refactoring until the pattern is proven through Site Settings?

Avoid these premature abstractions now:

### 1. A universal `OrionDomain` base model hierarchy

Do not create:

- `BaseOrionSummary`
- `BaseOrionProposal`
- `BaseOrionCapabilities`

unless two or three additional domains prove the exact same field contract.

Today they only look similar because the workflow stages are similar.
The data itself is not similar enough yet.

### 2. A single generic backend workflow engine

It will be tempting to create a meta-service like:

- register schema
- register prompts
- register decision rules
- register apply callback

This usually becomes harder to debug than straightforward domain modules.

Right now the explicit files are easier to reason about.

### 3. One giant frontend generic step runner

The three step controllers have repetition, but the repetition is still readable.

Extract helper utilities, yes.
Replace everything with configuration objects and callback matrices, no.

Especially avoid hiding domain behavior inside:

- giant switch registries
- stringly typed domain maps
- over-generic render/apply pipelines

### 4. A single shared labels mega-type that keeps growing

`OrionLabels` is already broad.

If more domains land, this should likely become:

- shared/common labels
- site profile labels
- site settings labels
- page-domain labels

Do not keep piling every future label into one global type forever.

### 5. Premature normalization of contact page into the same decision flow

Contact currently lacks a decision route and is simpler.
That is okay.

Do not force it into the exact `site_profile`/`site` routing lifecycle until another page domain shows the same need.

Its simpler flow may be the correct shape for page content domains.

## Recommended target file tree

This is the structure I would aim for once the pattern is established.

```text
backend/app/
  schemas/
    orion/
      __init__.py
      shared.py
      site_profile.py
      site.py
      pages/
        __init__.py
        contact.py

  services/orion/
    shared/
      __init__.py
      model_metadata.py
      decisions.py
    site_profile/
      __init__.py
      capabilities.py
      decision.py
      summary.py
      proposal.py
      apply.py
      utils.py
      page_defaults.py
    site/
      __init__.py
      capabilities.py
      decision.py
      summary.py
      proposal.py
      apply.py
    pages/
      __init__.py
      contact/
        __init__.py
        capabilities.py
        summary.py
        proposal.py
        apply.py

  api/endpoints/orion/
    __init__.py
    site_profile.py
    site.py
    pages/
      __init__.py
      contact.py
```

```text
frontend/src/features/orion/
  core/
    types/
      assistant.ts
      workflow.ts
      shared.ts
      labels.ts
      index.ts
    workflow/
      shared/
        confirmation.ts
        controller.ts
        text.ts
      siteProfile/
        types.ts
        merge.ts
        messages.ts
        review.ts
        route.ts
        index.ts
      siteSettings/
        types.ts
        merge.ts
        messages.ts
        intents.ts
        index.ts
      contactPage/
        types.ts
        messages.ts
        index.ts

  admin/
    api/
      siteProfile.ts
      site.ts
      pages/
        contact.ts
      index.ts
    client/
      steps/
        types.ts
        siteProfileStep.ts
        siteSettingsStep.ts
        contactPageStep.ts
      workflowGuards.ts
      render/
        actionRenderer.ts
        messageRenderer.ts
        reviewCardRenderer.ts
```

## Specific callouts and risks

### 1. `schemas/orion.py` is a future hotspot

Even if left alone for another release, it should be treated as transitional.
Adding more domains there will increase the eventual migration cost.

### 2. `frontend/core/types.ts` is already too central

It is becoming the frontend equivalent of `schemas/orion.py`.
This should be split before more page domains arrive.

### 3. `core/messages.ts` is carrying domain presentation branching

That is okay temporarily, but it is a sign that domain-owned presentation logic is not consistently located.
The site profile domain is more mature here than site settings or contact.

### 4. `admin/api.ts` will become a second monolith

As Orion domains expand, this file will turn into a long endpoint catalog with mixed domain concerns.
Split by domain before that growth happens.

### 5. `queries.py` / `commands.py` naming obscures intent

For Orion, the real workflow stages are:

- capabilities
- decision
- summary
- proposal
- apply

Naming files after those stages will help future contributors much more than generic service naming.

### 6. Page domains may not want the same workflow depth as setup domains

Site profile and site settings already have:

- decide
- summarize
- propose
- apply

Contact currently has a simpler model.
That may be a feature, not an inconsistency.

If future page domains also stay simpler, do not force them into a heavier shared lifecycle just for symmetry.

## Recommended next moves

1. Split backend Orion schemas by domain first.
2. Add a backend `schemas/orion/shared.py` for only the truly stable shared types.
3. Split frontend Orion types by concern and by domain.
4. Split `frontend/.../admin/api.ts` by domain.
5. Normalize service filenames to workflow stages when touching those files next.
6. Wait for one more Orion domain beyond Site Settings before extracting deeper generic workflow abstractions.

## Bottom line

The current architecture is good enough for first growth, but it is already signaling where future confusion will come from:

- monolithic schema aggregation
- monolithic frontend type aggregation
- partial domain separation with partial global orchestration

Best move now:

- split by domain
- keep shared abstractions small
- preserve explicit domain modules
- avoid building a generic Orion framework until at least one more domain proves the pattern
