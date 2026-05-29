# Orion frontend structure audit

## Scope

Reviewed on branch `orion/site-settings-decide`.

Files and areas inspected:

- `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/core/messages.ts`
- `frontend/src/features/orion/core/pageContext.ts`
- `frontend/src/features/orion/core/storage.ts`
- `frontend/src/features/orion/core/workflow/`
- `frontend/src/features/orion/admin/api.ts`
- `frontend/src/features/orion/admin/client/`
- `frontend/src/features/orion/admin/client/steps/`
- `frontend/src/features/orion/admin/components/OrionAssistant.astro`

## Executive summary

The frontend Orion layer is still understandable today, but it is already crossing the line from "small explicit implementation" into "mixed concerns with hidden coupling."

The biggest issues are not raw file size. They are boundary issues:

1. `core/types.ts` mixes UI primitives, workflow state, and multiple domain contracts.
2. `core/messages.ts` is acting as a cross-domain presentation switchboard.
3. `admin/api.ts` is already becoming the frontend endpoint catalog for every Orion domain.
4. page context and workflow domain selection are not aligned, which creates correctness risk.
5. `OrionAssistant.astro` owns a very large labels payload that will keep growing with each new domain.

The good news:

- step controllers are still explicit and readable
- domain folders already exist in `core/workflow/`
- client rendering is simple
- local page-scoped chat state is a sensible product direction

My recommendation:

- split frontend contracts by domain now
- split API calls by domain now
- fix workflow domain/page-context alignment now
- keep step controllers explicit for now
- do not build a generic Orion meta-framework yet

## Current structure assessment

## What is working

### 1. Domain folders already exist

The current layout has the right high-level intention:

- `core/workflow/siteProfile/`
- `core/workflow/siteSettings/`
- `core/workflow/contactPage/`
- `admin/client/steps/siteProfileStep.ts`
- `admin/client/steps/siteSettingsStep.ts`
- `admin/client/steps/contactPageStep.ts`

That is the correct long-term axis: Orion is multi-domain, but each domain should still be inspectable on its own.

### 2. Step controllers are explicit

The three step controllers are repetitive, but readable. A new engineer can open one file and follow the flow:

- summarize
- confirm
- propose
- apply
- append assistant messages
- update workflow state

That clarity is worth preserving.

### 3. Rendering is simple and low-risk

The renderers under `admin/client/render/` are generic in a healthy way:

- message renderer
- action renderer
- review-card renderer

These are real shared UI primitives, not premature domain abstraction.

## What is starting to hurt

## 1. `core/types.ts` is mixing too many concerns

Yes, this file is already doing too much.

It currently contains:

- page context type
- assistant message/action/review-card UI types
- workflow state types
- site settings domain types
- contact page domain types
- re-exported site profile domain types
- full assistant local-storage state
- giant labels type spanning all domains

This is the frontend equivalent of a schema monolith.

The problem is not 229 lines by itself. The problem is that every new domain adds pressure to the same shared file, even when the type is not truly shared.

This causes:

- broad imports from one central file
- frequent edits to the same type barrel
- hidden coupling between unrelated domains
- pressure to keep unions growing forever
- harder review because UI and API contract changes land together

### Specific smell: mixed contract fidelity

The frontend types are also inconsistent in how faithfully they mirror backend contracts.

Examples:

- `OrionContactSummary` includes `admin_message`, `page_id`, `capabilities`, `model_status`, `model_input`
- `OrionSiteSummary` includes only business fields + `missing_fields`
- `OrionSummary` for site profile also omits several backend-facing fields

That means the frontend is currently mixing two concepts without naming them:

- API DTOs
- UI/domain view models

That is survivable now, but it becomes a source of drift as more domains are added.

Recommendation:

- move domain contracts into domain folders
- decide per domain whether a type is an API DTO or a UI view model
- if both exist, name them separately

## 2. `admin/api.ts` is becoming a frontend API monolith

Yes.

At 220 lines, it is not huge yet, but it is already the single Orion API catalog for:

- site profile summary/decision/proposal/apply
- site settings summary/decision/proposal/apply
- contact page capabilities/summary/proposal/apply

That is exactly how a monolith starts.

Problems this will create as Orion expands:

- one file touched for every new domain
- mixed imports from many domain type locations
- API helpers become harder to scan
- page-domain and setup-domain calls get interleaved
- eventually, tests and mocks become harder to organize

Recommendation: split now while the file is still small.

## 3. `core/messages.ts` owns too much domain presentation logic

`core/messages.ts` currently does several jobs:

- generic seed message creation
- site settings summary/proposal rendering
- contact summary/proposal rendering
- domain branching for message creation
- transition message creation between domains

Meanwhile, site profile already has a richer local presentation layer:

- `siteProfile/messages.ts`
- `siteProfile/review.ts`

So the system is currently inconsistent:

- site profile owns more of its message/review logic
- site settings and contact depend on global branching in `core/messages.ts`

This is a maintainability smell. It means new domains have two possible places to put presentation code, and neither boundary is authoritative.

Recommendation:

- domain-specific message/review builders should live in each domain folder
- keep only tiny shared UI-format helpers in core
- keep transition messages in shared/core only if they are truly cross-domain

## 4. Workflow domain selection and page context are not aligned

This is the most important correctness risk I found.

### Evidence

`getOrionPageContext(pathname)` maps:

- `/admin/site*` -> Site Settings context
- `/admin/pages*` -> Pages context
- otherwise default Site Profile context

But `workflowDomainForPath(pathname)` maps:

- `/admin/pages/:id` -> `contact_page`
- everything else -> `site_profile`

So if the user opens `/admin/site`, the visible context says Site Settings, but the workflow domain defaults to `site_profile`.

That means the UI framing and the actual step controller can disagree.

This is not just a refactor concern. It is a correctness bug waiting to happen, if it is not already observable.

It also explains a deeper structural issue: page context and workflow routing are being modeled separately, but they are really part of the same domain registry.

Recommendation: fix this now, before adding more Site Settings logic.

## 5. `OrionAssistant.astro` is carrying too much domain config and labels

This component is doing more than rendering shell markup.

It currently owns:

- translation resolution
- all domain-specific labels
- site profile text
- site settings text
- page/contact text
- step metadata serialization
- UI shell markup
- all Orion assistant styles
- client bootstrap

This is okay for a prototype. It will become a maintenance burden as more domains add labels and prompts.

The biggest risk is that `OrionLabels` and the serialized `data-labels` payload turn into the second frontend monolith after `core/types.ts`.

Recommendation:

- keep shell markup here
- move label shaping into a dedicated module
- eventually split labels by domain/common concern
- avoid making this component the source of truth for every Orion copy string forever

## Answers to the requested questions

## 1. Is the frontend Orion layer currently understandable and maintainable as we add more domains?

Understandable today: yes, mostly.
Maintainable as more domains are added without refactor: no.

The current design is in the dangerous middle:

- explicit enough to follow
- but central enough that every new domain will expand the shared surface area

Without refactoring, the likely outcomes are:

- `core/types.ts` keeps growing
- `admin/api.ts` keeps growing
- `core/messages.ts` keeps accumulating domain branching
- `OrionAssistant.astro` keeps accumulating labels and prompt text
- domain-selection logic becomes harder to reason about

So it is maintainable for the current three-domain world, but not a good base for continued expansion.

## 2. Is `core/types.ts` becoming too large or mixing too many concerns?

Yes.

It is not just "a little large." It is the wrong boundary.

It currently mixes:

- assistant UI types
- workflow shell types
- local storage state
- domain contracts
- labels

These should not all grow together.

Recommendation:

Split by concern first, then by domain where appropriate.

Suggested split:

- `core/types/assistant.ts`
- `core/types/workflow.ts`
- `core/types/storage.ts`
- `core/types/labels.ts`
- domain `types.ts` under each workflow folder

## 3. Is `admin/api.ts` becoming a frontend API monolith?

Yes.

It should become domain API modules now, while the split is still easy.

Suggested shape:

- `admin/api/siteProfile.ts`
- `admin/api/siteSettings.ts`
- `admin/api/pages/contact.ts`
- `admin/api/index.ts`

This aligns the frontend API layer with backend domain splits.

## 4. Should frontend domain contracts move into domain folders?

Yes.

This is the right next step.

Recommended contract ownership:

- `core/workflow/siteProfile/types.ts`
- `core/workflow/siteSettings/types.ts`
- `core/workflow/contactPage/types.ts`

Then keep only truly shared types in core.

Also: decide whether each type is

- a transport contract, or
- a UI-facing contract

If there is a difference, reflect it in names instead of quietly trimming fields.

## 5. Should message/review card builders live inside each domain instead of `core/messages.ts`?

Mostly yes.

What should stay shared:

- `createSeedMessage`
- generic review-card rendering primitives
- maybe a small cross-domain transition-message helper

What should move into domains:

- site settings summary/proposal messages
- contact page summary/proposal messages
- any domain-specific review-card shaping

A good rule:

- if a builder knows business field names, it belongs to a domain
- if it only knows how to render a generic card or button list, it belongs to shared/core

## 6. Should step controllers stay explicit per domain, or should shared confirm/propose/apply helpers be extracted?

Keep step controllers explicit per domain for now.

That is the safest choice.

However, a few small shared helpers are justified soon:

- helper for optimistic workflow state transition to `confirmed`
- helper for proposal try/catch boilerplate
- helper for apply try/catch boilerplate
- helper for common `setWorkflow + appendMessage` patterns

What I would not do yet:

- replace step controllers with a fully generic registry-driven engine
- create one configurable super-controller with callbacks for every behavior
- hide domain branching in a meta-framework

Reason: the duplication is still buying clarity, and contact page already shows that not every domain has identical workflow depth.

## 7. Is the current storage/page-context model safe for page-local Orion chats?

Mostly safe as a product concept, but not fully safe as currently implemented.

### What is good

- localStorage-backed per-path chat state is a reasonable first implementation
- `messagesByPath` and `workflowsByPath` are conceptually simple
- page-local chats make sense for admin workflows

### Risks

#### A. Pathname-only keying is blunt

State is keyed by `pathname` only.

That means:

- same logical page under changed route loses history
- same route across environment changes still collides locally per browser origin rules
- no domain/version keying if contract shape changes

This is acceptable for now, but should be versioned more deliberately.

#### B. Page context and workflow domain can disagree

This is the bigger safety issue.

The page-local storage model only works if page identity, visible context, and workflow domain all resolve from the same source of truth.

Right now they do not.

#### C. Contact page detection is overly narrow

`workflowDomainForPath` assumes `/admin/pages/:id` is `contact_page`, but actual page type is only confirmed asynchronously via `loadContactPageContext()`.

That means routing is mixing:

- path shape assumptions
n- actual CMS template inspection

This is fragile if more page domains are added.

#### D. Global element IDs reduce composability

`getAssistantElements()` uses document-global IDs.

That is fine if there will only ever be one assistant instance on a page.
But it is brittle if the component is ever reused, embedded differently, or rendered multiple times.

### Conclusion

The page-local chat model is acceptable, but the page-context/domain-resolution mechanism needs refactoring now.

## 8. What should we refactor now before building more Site Settings logic?

These are the changes I would do now.

### Do now

#### 1. Fix workflow-domain resolution

Create one source of truth for page -> Orion domain mapping.

At minimum:

- `/admin` -> `site_profile`
- `/admin/site*` -> `site`
- `/admin/pages/:id` -> page domain, resolved safely

Do not let UI context and workflow domain be computed by separate logic trees.

#### 2. Split domain contracts out of `core/types.ts`

Do this now before more Site Settings types appear.

Add:

- `core/workflow/siteSettings/types.ts`
- `core/workflow/contactPage/types.ts`

and shrink `core/types.ts` to shared primitives only.

#### 3. Split `admin/api.ts` by domain

This is a low-risk, high-value refactor.

#### 4. Move domain message builders next to each domain

Site Settings and Contact should stop depending on global branching in `core/messages.ts`.

#### 5. Separate labels/common UI types from domain labels

At least split:

- common assistant labels
- site profile labels
- site settings labels
- contact/page labels

Even if you still serialize one object into the component, structure it in code by domain.

#### 6. Make storage/workflow state version-tolerant

Before more domains land, add a better migration boundary for persisted local state.

At minimum:

- keep the storage version key explicit
- normalize domain values carefully
- consider invalidating workflow state when domain contract changes materially

## 9. What should we avoid refactoring until Site Settings works end to end?

### Wait on these

#### 1. Do not build a generic Orion step engine yet

It is too early.

The current explicit controllers are easier to debug.

#### 2. Do not force all domains into identical summary/decision/proposal/apply depth

Site profile and site settings are similar.
Contact page is already different.
Future page domains may be simpler or richer in different ways.

#### 3. Do not invent a universal `OrionDomainContract` type hierarchy

That will likely create fake consistency and optional-field bloat.

#### 4. Do not over-generalize labels into one mega i18n object forever

But also do not spend time building a perfect localization framework just for Orion yet.

A simple domain-split labels structure is enough for now.

#### 5. Do not optimize render primitives that are already clean

`actionRenderer`, `messageRenderer`, and `reviewCardRenderer` are fine.
Leave them alone unless a real requirement appears.

## Recommended frontend file tree

This is the target shape I would move toward.

```text
frontend/src/features/orion/
  core/
    types/
      assistant.ts        # OrionMessage, OrionMessageAction, OrionReviewCard
      workflow.ts         # OrionWorkflowDomain, OrionWorkflowStep, shared workflow state shells
      pageContext.ts      # page-context types only, if kept separate
      storage.ts          # storage-state types only
      labels/
        common.ts
        siteProfile.ts
        siteSettings.ts
        contactPage.ts
        index.ts
      index.ts
    pageContext/
      registry.ts         # one source of truth: path/page -> domain + prompt context
      resolve.ts
    storage.ts
    workflow/
      shared/
        confirmation.ts
        controller.ts
        orchestration.ts  # tiny helpers only, not a generic engine
        text.ts
      siteProfile/
        types.ts
        apiTypes.ts       # only if DTO/UI split becomes useful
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
        review.ts         # only if needed
        index.ts
      contactPage/
        types.ts
        messages.ts
        index.ts

  admin/
    api/
      shared.ts
      siteProfile.ts
      siteSettings.ts
      pages/
        contact.ts
      index.ts
    client/
      assistantClient.ts
      cmsPageContext.ts
      drag.ts
      elements.ts
      labels.ts           # or remove after label shaping moves to core/admin api
      messages.ts
      panel.ts
      stepPromptContext.ts
      workflowGuards.ts
      render/
        actionRenderer.ts
        messageRenderer.ts
        reviewCardRenderer.ts
      steps/
        types.ts
        helpers.ts        # tiny shared confirm/propose/apply helpers only
        siteProfileStep.ts
        siteSettingsStep.ts
        contactPageStep.ts
    components/
      OrionAssistant.astro
```

## Staged migration plan

## Stage 1: correctness and boundary fixes

Do these first.

1. unify page-context and workflow-domain resolution
2. fix `/admin/site` to resolve directly to the Site Settings domain
3. keep contact-page routing explicit and safe
4. add a small normalization layer for persisted workflow state

Goal: prevent domain confusion before more logic lands.

## Stage 2: split API and contract files

1. split `admin/api.ts` by domain
2. create `siteSettings/types.ts`
3. create `contactPage/types.ts`
4. move shared-only types out of `core/types.ts`
5. leave a compatibility barrel temporarily if helpful

Goal: reduce monolith pressure without changing behavior.

## Stage 3: move domain presentation logic home

1. move site settings message builders into `core/workflow/siteSettings/messages.ts`
2. move contact page message builders into `core/workflow/contactPage/messages.ts`
3. shrink `core/messages.ts` to shared-only helpers
4. split labels into common + domain-specific shapes

Goal: make each domain understandable on its own.

## Stage 4: trim repeated step-controller boilerplate

Only after Site Settings flow works end to end:

1. extract tiny helper(s) for confirm/propose/apply boilerplate
2. keep each controller file explicit
3. do not replace controllers with a generic registry engine

Goal: reduce noise while preserving debuggability.

## Stage 5: only after another domain lands, revisit deeper abstractions

After another real domain is implemented, reevaluate:

- whether DTO vs UI type split is worth standardizing
- whether domain registry should become first-class
- whether shared step helpers should expand

Do not make those calls from one extra domain alone.

## Risks and premature abstraction traps

## Risk 1: central files continue growing because they are convenient

The current architecture has a few "easy to add one more thing" files:

- `core/types.ts`
- `core/messages.ts`
- `admin/api.ts`
- `OrionAssistant.astro`

Those files are the most likely to decay if not intentionally constrained.

## Risk 2: domain routing remains implicit and split across modules

Right now routing truth is spread across:

- `core/pageContext.ts`
- `core/workflow/state.ts`
- `admin/client/stepPromptContext.ts`
- `admin/client/cmsPageContext.ts`
- `assistantClient.ts`

That is too many places for domain selection and prompt framing.

This should be consolidated now.

## Risk 3: type guards based on property existence become brittle

`workflowGuards.ts` uses structural heuristics like:

- `'site_name' in summary`
- `'capabilities' in summary && template === 'contact'`
- `'default_seo_title' in proposal`

These work today, but become fragile as shapes overlap.

Safer long term options:

- domain-tagged workflow state
- explicit DTO/view-model discriminants
- domain-owned state containers

I would not redesign this immediately, but I would avoid adding many more heuristic guards.

## Risk 4: global DOM IDs limit future flexibility

The assistant component assumes a single instance via document-global IDs.

That is okay for now, but should remain an explicit assumption. If the assistant ever needs multiple instances, this must be revisited.

## Risk 5: over-generalizing step controllers too early

This is the biggest premature abstraction trap.

The repeated code is tempting, but right now it is doing valuable work: it keeps domain behavior inspectable.

Extract helpers, not a framework.

## Practical recommendations: do now vs wait

## Do this now

- fix domain resolution and page-context alignment
- split `admin/api.ts`
- split domain contracts out of `core/types.ts`
- move Site Settings and Contact message builders into domain folders
- split labels by concern/domain in code
- keep a small compatibility barrel during migration

## Wait until another Orion domain proves the pattern

- generic Orion step engine
- universal base contracts for summary/proposal/apply
- elaborate DTO/view-model framework across all domains
- heavy config-driven domain registration architecture
- aggressive deduplication of step controller logic

## Bottom line

The frontend Orion layer is close to a good long-term direction, but it is not there yet.

The right move now is not a giant rewrite. It is a boundary cleanup:

- make routing/domain selection authoritative and coherent
- move contracts back into their domains
- split API modules by domain
- move domain presentation logic out of shared monoliths
- keep step controllers explicit until another domain proves a stronger common pattern

That gives you a much safer base for expanding Site Settings and adding future Orion domains without turning the frontend into a second Orion monolith.
