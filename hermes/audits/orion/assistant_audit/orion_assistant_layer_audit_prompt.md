# Orion Assistant Layer Audit

## Scope

This audit reviewed the current Orion frontend assistant layer in:

- `frontend/src/features/orion/admin/assistant/`
- `frontend/src/features/orion/admin/components/OrionAssistant.astro`
- `frontend/src/features/orion/core/`
- `frontend/src/features/orion/core/workflow/`
- `frontend/src/features/orion/core/workflow/shared/`
- `frontend/src/features/orion/core/workflow/siteProfile/`
- `frontend/src/features/orion/core/workflow/siteConfig/`
- `frontend/src/features/orion/core/workflow/contactPage/`
- `frontend/src/features/orion/admin/api/`

Primary files inspected included:

- `frontend/src/features/orion/admin/assistant/assistantController.ts`
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `frontend/src/features/orion/admin/assistant/steps/siteConfigStep.ts`
- `frontend/src/features/orion/admin/assistant/steps/contactPageStep.ts`
- `frontend/src/features/orion/admin/assistant/cards/siteProfile/**`
- `frontend/src/features/orion/admin/assistant/cards/siteConfig/**`
- `frontend/src/features/orion/admin/assistant/messages.ts`
- `frontend/src/features/orion/admin/assistant/stepPromptContext.ts`
- `frontend/src/features/orion/admin/assistant/pageContext.ts`
- `frontend/src/features/orion/core/messages.ts`
- `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/core/storage.ts`
- `frontend/src/features/orion/core/workflow/index.ts`
- `frontend/src/features/orion/core/workflow/router.ts`
- `frontend/src/features/orion/core/workflow/shared/confirmation.ts`
- `frontend/src/features/orion/core/workflow/shared/text.ts`
- `frontend/src/features/orion/core/workflow/shared/display.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/**`
- `frontend/src/features/orion/core/workflow/siteConfig/**`
- `frontend/src/features/orion/core/workflow/contactPage/**`

This is a frontend architecture audit, not a backend API audit, but frontend API clients were checked where they reveal workflow shape drift.

## Executive Summary

The current Orion frontend is halfway through a good architectural transition, but it is still carrying a lot of transitional structure from the earlier single-flow era.

The clearest direction already visible is:

- a shared assistant shell in `admin/assistant/`
- domain-local workflow logic in `core/workflow/<domain>/`
- step controllers that orchestrate domain actions
- card-oriented flows, especially in `site_profile` and `site_config`
- frontend-owned in-memory workflow and draft state

That direction is correct.

The main problem is that ownership is still split across too many fake-global files:

- `core/messages.ts` is a cross-domain dispatcher that should mostly disappear.
- `core/types.ts` is carrying too many domain contracts and action unions.
- `assistantController.ts` still knows too much about domain routing, transition rules, action ids, and workflow reset behavior.
- `admin/assistant/cards/...` and `core/workflow/<domain>/cards/...` duplicate card concepts, but each side owns only half the behavior.
- page context is split across `pageContext.ts`, `stepPromptContext.ts`, `workflow/state.ts`, and ad hoc domain transitions.

Short version:

- Keep the assistant shell.
- Keep step controllers.
- Move more domain ownership into `core/workflow/<domain>/`.
- Reduce `core/messages.ts` to near-zero or remove it.
- Shrink `core/types.ts` to shell/UI primitives and small shared contracts only.
- Make card definitions domain-owned and complete, instead of split between assistant folders and workflow folders.
- Treat `site_profile` as the reference for endpoint flow shape, but not yet as the final reference for frontend file ownership.
- Treat `site_config` as more advanced in card UX, but more polluted by transitional layering.

## What Is Working

### 1. The shell vs workflow split exists and is salvageable

`frontend/src/features/orion/admin/components/OrionAssistant.astro` is a thin mount point.

`frontend/src/features/orion/admin/assistant/render/*`, `panel.ts`, `drag.ts`, and `elements.ts` are real shell/UI concerns. That is a good foundation.

### 2. Step controllers are the right orchestration shape

The `*Step.ts` files are doing real orchestration work:

- call domain decision/summarize/propose/apply APIs
- update workflow state
- append assistant messages
- convert domain decisions into UI behavior

That is a useful boundary and should remain.

### 3. Domain-local workflow folders already exist

The presence of:

- `core/workflow/siteProfile/`
- `core/workflow/siteConfig/`
- `core/workflow/contactPage/`

is exactly the right architectural direction for multi-domain Orion.

### 4. `site_profile` is already closer to the intended backend flow

`frontend/src/features/orion/admin/api/siteProfile.ts` already uses:

- `POST /orion/v1/site-profile/decide`
- `POST /orion/v1/site-profile/post-proposal`
- `POST /orion/v1/site-profile/proposal`
- `POST /orion/v1/site-profile/apply`

This is much closer to the stated future model than `site_config` or `contact_page`.

### 5. `site_config` proves the card pattern can be useful

`siteConfigStep.ts` plus `admin/assistant/cards/siteConfig/*` shows a meaningful multi-card setup flow with:

- active card tracking
- switch-card behavior
- card-specific review/save moments
- per-card patching rules

This is the strongest proof that future domains like `header_nav`, `footer`, and other setup flows should be card-aware.

### 6. Frontend state ownership is already on the client

`core/storage.ts` and local workflow state in `assistantController.ts` already reflect the decision that the frontend owns in-memory workflow and draft state. That is the correct product direction.

## What Is Transitional or Legacy

### 1. `core/messages.ts` is a legacy dispatch hub

`frontend/src/features/orion/core/messages.ts` is doing all of these at once:

- seed message creation
- summary message dispatch by domain
- proposal message dispatch by domain
- confirmed/apply/edit message selection by domain
- type narrowing using shape checks
- transition message construction

That file is not core infrastructure. It is an old global orchestration layer pretending to be shared.

### 2. `core/types.ts` is overloaded

`frontend/src/features/orion/core/types.ts` currently mixes:

- shell UI types (`OrionMessage`, `OrionReviewCard`, `OrionPageContext`)
- workflow engine types (`OrionWorkflowState`, `OrionWorkflowStep`)
- domain unions (`OrionWorkflowSummary`, `OrionWorkflowProposal`)
- domain exports from site profile/site config/contact page
- giant translation label contract
- action ids for domain-specific card switching

That file will become a choke point every time a new domain lands.

### 3. `assistantController.ts` is still a multi-domain traffic cop

`frontend/src/features/orion/admin/assistant/assistantController.ts` currently owns too much:

- workflow initialization and normalization
- path -> domain mapping behavior
- visible page context updates
- shell UI open/close/expand state
- message persistence and reset logic
- confirmation shortcut handling
- domain transition behavior (`site_profile` -> `site`)
- action routing across all domains
- hardcoded action whitelist for every domain
- admin-home route behavior
- contact-page context loading

That is beyond a shell controller.

### 4. Card ownership is split in the wrong direction

Today card concepts are split between:

- `admin/assistant/cards/...` for runtime card definitions, entry messages, patch builders, next-card sequencing, summary extraction
- `core/workflow/<domain>/cards/...` for draft types and review rendering

That split is backwards. Cards are domain workflow units, not assistant-shell units.

### 5. Page context is still partly hardcoded frontend prose

`admin/assistant/pageContext.ts` and `admin/assistant/stepPromptContext.ts` hardcode titles, prompts, goals, steps, and even future domains.

That is acceptable for bootstrap, but not as the long-term source of truth once `/context` becomes standard.

### 6. `site_config` still shows endpoint and flow drift

`frontend/src/features/orion/admin/api/siteConfig.ts` still uses:

- `POST /orion/v1/site-config/summary`
- `POST /orion/v1/site-config/proposal`
- `POST /orion/v1/site-config/patch`
- `POST /orion/v1/site-config/patch/apply`

This works, but it does not align cleanly to the intended public shape of `/context`, `/decide`, `/post-proposal`, and `/apply`.

### 7. `contact_page` is a different generation of pattern

`core/workflow/contactPage/messages.ts` still renders long text blocks instead of review-card structures. It is not wrong, but it is structurally older and less reusable than the card-oriented pattern.

## Boundary Problems

### 1. Shell ownership is mixed with domain ownership

Real shell concerns currently living in `assistantController.ts`:

- mount/init
- reading DOM datasets
- loading/saving local assistant UI state
- render loop
- input and button wiring
- drag/expand/collapse/open behavior
- generic dispatch to current domain controller

Domain concerns currently leaking into `assistantController.ts`:

- `site_profile` special transition to `site`
- `isSiteConfigIntent(text)` shortcut after `site_profile` apply
- per-domain `handleSubmit` / `handleAction` branching
- loading contact-page-specific context
- hardcoded message action ids including `switch_to_branding`, `switch_to_typography`, etc.
- knowledge of admin-home routing response shape

This is the biggest immediate boundary problem.

### 2. Workflow domain naming is inconsistent

There is visible drift between:

- `site_profile`
- `site_config`
- `site`
- `pages`
- `contact_page`

Examples:

- `pageContext.ts` uses `site_config` as page key, but workflow state uses domain `'site'`.
- `stepPromptContext.ts` converts workflow domain `'site'` into page context key `'site'`, while page bootstrap uses `'site_config'`.
- `workflowDomainForPath()` maps `/admin/site` to `'site'`.
- user-facing labels say `Site Identity & Theme`.

This will become painful fast once more domains are added.

Recommendation: choose one canonical domain key for workflow ownership. For this domain, use `site_config` everywhere on the frontend, even if the page slug remains `/admin/site`.

### 3. The action id system is too global

`core/types.ts` defines action ids like:

- `switch_to_branding`
- `switch_to_typography`
- `switch_to_theme`
- `switch_to_components`
- `switch_to_seo`

These are not shell-wide actions. They are `site_config` card actions.

If copied forward, every new domain adds more global action ids and more hardcoded checks in `assistantController.ts`.

### 4. Message ownership is upside down

Current message building is spread across:

- `core/messages.ts`
- domain-local message files
- step controllers with inline assistant text
- assistant-level seed/reset message behavior

The result is that message ownership is neither truly shared nor truly domain-local.

### 5. Card logic is duplicated across assistant and core workflow folders

For `site_config`, assistant card files own:

- `cardKey`
- `title`
- `entryMessage`
- `successMessage`
- `nextCardKey`
- `draftFromSummary`
- `isSummary`
- `patchFromSummary`

But core workflow card files own:

- draft types
- review card render data

For `site_profile`, the split is similar, just smaller.

That means a single conceptual card is split across two trees. That is exactly the kind of duplication that rots.

### 6. Shared helpers are not honestly classified

Real shared helpers:

- `core/workflow/shared/confirmation.ts`
- `core/workflow/shared/text.ts`
- `core/workflow/shared/display.ts`

Fake shared or over-shared pieces:

- `core/messages.ts`
- much of `core/types.ts`
- `core/workflow/index.ts`
- `core/workflow/router.ts`

`core/workflow/router.ts` is especially telling: it only re-exports `./siteProfile/route`. That is not a router layer. It is leftover scaffolding.

### 7. Page context ownership is split and redundant

Current page context is defined or mutated in several places:

- `admin/components/OrionAssistant.astro`
- `admin/assistant/pageContext.ts`
- `admin/assistant/stepPromptContext.ts`
- `core/workflow/state.ts`
- domain transitions inside `assistantController.ts`

This is too many owners for one concept.

### 8. There is at least one concrete code-health sign of drift

`frontend/src/features/orion/core/workflow/siteConfig/review.ts` contains obviously transitional/broken code:

- duplicate `const style = ...` declarations
- reference to `titleCaseToken` immediately followed by a second `style` declaration using `humanizeToken`

That file reads like an unresolved merge or partial refactor. It is a symptom of the broader structural churn around `site_config`.

## Standardization Recommendations

### 1. Make the assistant shell deliberately dumb

Long-term `assistantController.ts` should own only:

- DOM bootstrap and shell event binding
- local assistant UI state (`open`, `expanded`, `position`)
- load/save of persisted shell conversation/workflow state
- current page key/domain resolution handoff
- dispatch to the active domain controller
- generic action click delegation
- render loop

It should stop owning:

- domain transitions like `site_profile` -> `site_config`
- card action enumerations
- per-domain confirmation shortcuts
- contact-page-specific context loading
- admin-home-specific route interpretation
- domain-specific action/result branching

Add a small domain registry layer instead of hardcoded `if (domain === ...)` chains.

Example target shape:

- `admin/assistant/controller.ts` or `assistantController.ts` = shell runtime
- `admin/assistant/domainRegistry.ts` = map page/domain key -> controller adapter
- `core/workflow/<domain>/controller.ts` = domain runtime adapter

### 2. Keep the step-controller pattern, but standardize it harder

Yes, the `*Step.ts` pattern is still correct.

Every step controller should own:

- domain-local submit handling
- domain-local action handling
- domain-local draft merge rules
- domain-local summary/proposal/apply API calls
- domain-local transition decisions
- domain-local message construction calls
- domain-local card switching behavior
- domain-local context loading requirements

Standardize across all step controllers:

- a single controller interface with `handleSubmit`, `handleAction`, `seedMessage?`, `loadContext?`, `getVisibleContext?`, `createInitialWorkflow?`
- a uniform result shape for actions/submits such as:
  - workflow update
  - messages to append
  - visible-context change
  - optional route instruction
  - optional reload/apply side effect
- no direct controller-specific branching in the shell

Keep domain-specific:

- decision payload shape
- card sequencing
- apply behavior
- draft merge logic
- proposal/review rendering details
- page-context enrichment requirements

### 3. Move card definitions into domain workflow folders

The best consistent file shape is:

- `core/workflow/<domain>/cards/<cardKey>/index.ts`
- `core/workflow/<domain>/cards/<cardKey>/types.ts`
- `core/workflow/<domain>/cards/<cardKey>/review.ts`
- `core/workflow/<domain>/cards/<cardKey>/definition.ts` or `card.ts`

Each domain card folder should own the full card contract:

- card key
- title
- entry message
- success message
- next card key
- draft extraction from summary/context
- card summary recognition
- review card builder
- patch/apply payload builder if relevant

That means the current assistant-level card files in:

- `admin/assistant/cards/siteProfile/...`
- `admin/assistant/cards/siteConfig/...`

should move into:

- `core/workflow/siteProfile/cards/...`
- `core/workflow/siteConfig/cards/...`

The assistant shell should not own card definitions. It should only consume them.

### 4. Split shared helpers honestly

Keep in `core/workflow/shared/` only helpers that are genuinely domain-agnostic.

Keep shared now:

- `confirmation.ts`
- `text.ts`
- `display.ts`

Maybe add small shared primitives there:

- generic record/string/list guards if they are actually reused everywhere
- generic review-card row helpers only if two or more domains truly need the same shape

Do not keep domain-dispatch helpers there.

Files pretending to be shared but really domain-specific:

- `core/messages.ts`
- parts of `core/types.ts`
- `core/workflow/router.ts`

### 5. Remove the global message hub

`core/messages.ts` should not continue in its current form.

Split it into:

- `admin/assistant/messages.ts` for shell seed/reset/persistence behavior only
- `core/workflow/siteProfile/messages.ts`
- `core/workflow/siteConfig/messages.ts`
- `core/workflow/contactPage/messages.ts`
- future domain-local message builders under their own domains

Each domain should own:

- summary message builders
- proposal message builders
- confirmed/edit/apply messages
- review-card rendering helpers or imports for them

Tiny message primitives that can remain shared:

- `createPageSeedMessage(context)` if it is truly generic
- maybe `createRouteOfferMessage(...)` if admin-home and future routing pages share the exact same primitive

But even seed messages may be better split into shell seed vs domain seed.

### 6. Separate shell types from workflow contracts

What should remain in `core/types.ts` or a renamed shell types file:

- `OrionMessage`
- `OrionReviewCard`
- `OrionReviewSection`
- `OrionReviewRow`
- maybe `OrionAssistantState` shell UI fields
- maybe a very small `AssistantPageContext` shell shape

What should move out into domain workflow folders:

- `OrionSummary`
- `OrionSiteProfileProposal`
- `OrionSiteSummary`
- `OrionSiteProposal`
- `OrionSitePatchProposal`
- `OrionContactSummary`
- `OrionContactProposal`
- all domain decisions
- all domain card draft types

What should stop being broad shared unions:

- `OrionWorkflowSummary`
- `OrionWorkflowProposal`
- giant `OrionMessageAction['id']` global union

Those unions are already becoming risky because every new domain expands them.

Recommended split:

- `core/assistantTypes.ts` or `admin/assistant/types.ts` for shell/UI types
- `core/workflow/shared/types.ts` only for tiny workflow primitives
- `core/workflow/<domain>/types.ts` for all domain contracts

### 7. Make page context assistant-layer owned, but backend-fed over time

Yes: page-context bootstrap should live in assistant-layer files, not in generic `core`.

Frontend-owned context should include:

- current pathname
- current page key/domain key
- visible shell title/step/goal/prompt fallback
- allowed local UI actions
- loaded current workflow state
- page id parsed from route
- active card key

Backend `/context` should eventually provide domain context such as:

- available cards
- current saved card data
- allowed transitions
- domain-specific instructions
- capabilities/limits
- page template capabilities
- existing saved values relevant to the current domain

The frontend should stop hardcoding:

- long prompt prose in `pageContext.ts`
- future-domain placeholders as if they are real runtime context
- domain transition prompts inside `assistantController.ts`
- card-entry copy buried in assistant-only files if cards are domain-owned

### 8. Converge `site_profile` and `site_config` on one explicit structure

Best convergence target:

- `core/workflow/<domain>/types.ts`
- `core/workflow/<domain>/messages.ts`
- `core/workflow/<domain>/controller.ts`
- `core/workflow/<domain>/context.ts`
- `core/workflow/<domain>/cards/<cardKey>/*`
- `admin/api/<domain>.ts`
- thin shell adapter only if needed

`site_profile` is cleaner than `site_config` in:

- public backend endpoint naming
- smaller domain surface
- clearer domain-local message ownership
- less card sprawl

`site_config` is better than `site_profile` in:

- richer multi-card orchestration
- explicit card progression
- better proof of future multi-card pattern
- more realistic card-specific save/apply behavior

What both should converge on:

- domain-owned cards
- domain-owned messages
- domain-owned context loaders
- domain-owned action ids or action objects
- domain-local controller interface consumed by shell
- consistent endpoint vocabulary

### 9. Prepare for future domains by standardizing card-first multi-step domains now

For future domains like:

- `header_nav`
- `footer`
- more page-template domains
- other setup flows with multiple review/save checkpoints

The clean scaling pattern is:

- one assistant shell
- one domain controller per domain
- optional card registry per domain
- domain-local context loading
- domain-local draft merge logic
- shell-agnostic review-card rendering primitives

Patterns that will become painful if copied forward:

- global action id unions for every card in every domain
- global message dispatch hub
- shell controller branching by domain everywhere
- duplicated card definitions split between assistant and workflow folders
- page context duplicated in bootstrap file plus workflow transitions plus controller logic

## Proposed Target File Shape

```text
frontend/src/features/orion/
  admin/
    components/
      OrionAssistant.astro
    assistant/
      assistantController.ts          # shell runtime only
      domainRegistry.ts               # page/domain -> controller adapter
      state.ts                        # local persisted assistant state helpers
      pageContext.ts                  # shell bootstrap + fallback page metadata only
      render/
        messageRenderer.ts
        reviewCardRenderer.ts
        actionRenderer.ts
      ui/
        elements.ts
        panel.ts
        drag.ts
      messages.ts                     # shell seed/reset helpers only
      types.ts                        # shell-only UI/runtime types
    api/
      adminHome.ts
      siteProfile.ts
      siteConfig.ts
      pages/
        contact.ts

  core/
    workflow/
      shared/
        confirmation.ts
        text.ts
        display.ts
        types.ts                      # only tiny true shared workflow primitives
      adminHome/
        types.ts
        controller.ts
        messages.ts
      siteProfile/
        types.ts
        controller.ts
        context.ts
        messages.ts
        merge.ts
        cards/
          index.ts
          siteType/
            definition.ts
            types.ts
            review.ts
      siteConfig/
        types.ts
        controller.ts
        context.ts
        messages.ts
        merge.ts
        cards/
          index.ts
          branding/
            definition.ts
            types.ts
            review.ts
          typography/
            definition.ts
            types.ts
            review.ts
          theme/
            definition.ts
            types.ts
            review.ts
          components/
            definition.ts
            types.ts
            review.ts
          seo/
            definition.ts
            types.ts
            review.ts
      contactPage/
        types.ts
        controller.ts
        context.ts
        messages.ts
        cards/                        # only if/when page flow becomes card-based
```

Important rule in that target tree:

- assistant layer owns shell runtime
- workflow domain folders own domain behavior
- cards live with their domain, not with the shell
- shared stays tiny

## Migration Order

### 1. Fix naming and ownership seams before adding more domains

Do now:

- pick canonical frontend domain keys (`site_config`, not mixed `site`/`site_config`)
- remove `core/workflow/router.ts` or replace it with a real registry if needed
- document shell vs domain ownership rules

### 2. Move card definitions into domain workflow folders

Move first:

- `admin/assistant/cards/siteConfig/**` -> `core/workflow/siteConfig/cards/**`
- `admin/assistant/cards/siteProfile/**` -> `core/workflow/siteProfile/cards/**`

Then update step controllers to import cards only from domain workflow folders.

This is the most valuable structural cleanup because it removes the biggest split-brain ownership.

### 3. Collapse `core/messages.ts`

Refactor usages so:

- `siteProfileStep.ts` imports only domain-local message builders
- `siteConfigStep.ts` imports only domain-local message builders
- `contactPageStep.ts` imports only domain-local message builders
- shell seed/reset behavior stays in assistant-layer message helpers

After that, delete or reduce `core/messages.ts` to tiny shell-level primitives only.

### 4. Introduce a domain controller registry

Replace hardcoded branching in `assistantController.ts` with a registry such as:

- current domain -> controller
- controller handles submit/action/context/visible title changes

This is where `contact_page` special context loading should move out of the shell.

### 5. Split shell types from domain types

Move domain contracts out of `core/types.ts`.

Keep shell render/message primitives separate from workflow contract types.

### 6. Standardize `site_config` endpoint vocabulary toward the intended model

Frontend should eventually converge `site_config` toward:

- `GET /context`
- `POST /decide`
- `POST /post-proposal`
- `POST /apply`

with optional internal card-summary behavior hidden behind the domain controller/client, not leaked into shell structure.

### 7. Upgrade `contact_page` only after the shell/domain/card split is cleaned up

Do not force `contact_page` into fake cards immediately.

First clean shell/domain boundaries. Then decide whether `contact_page` really needs card-based structure or should stay a smaller single-proposal domain.

## Risks If We Do Nothing

### 1. Every new domain will expand the shell controller

If copied forward, `assistantController.ts` becomes the place that knows every domain, every card action, and every transition. That will turn the shell into the real app layer.

### 2. `core/types.ts` will become an unmaintainable contract dump

Every new proposal, summary, decision, action id, and label will widen the same shared file.

### 3. Card duplication will rot fast

A card split across assistant folders and workflow folders will drift in:

- key names
- draft extraction
- review rendering
- patch behavior
- entry/success copy

That gets worse with each new domain.

### 4. The fake-global message layer will keep blocking domain cleanup

As long as `core/messages.ts` remains the message router, domain-local ownership will stay blurry.

### 5. Inconsistent domain keys will produce routing and state bugs

The `site` vs `site_config` mismatch is exactly the kind of thing that causes subtle workflow resets, wrong seed messages, and future backend/frontend contract confusion.

### 6. Future domains will inherit the wrong pattern

Without cleanup now, `header_nav`, `footer`, and future page-template domains will copy:

- giant action unions
- shell-level domain branching
- split card ownership
- fake shared files

That is the right moment to stop the pattern spread.

## Direct Answers

### 1. Assistant shell boundaries

What should `assistantController.ts` own long-term?

- shell mount/init
- DOM event wiring
- persisted shell UI state
- generic message rendering
- generic action click delegation
- current controller lookup
- state save/apply loop

What should it stop owning?

- domain transitions
- per-domain action switches
- domain-specific context loading
- confirmation semantics
- card switching semantics
- admin-home route semantics
- text-intent shortcuts like `isSiteConfigIntent`

Which current responsibilities are real shell concerns?

- `readJson(...)`
- element wiring
- `renderMessages()`
- `applyState()` shell parts
- open/close/expand/clear button events
- drag binding

Which current responsibilities are domain logic and should move elsewhere?

- `site_profile` apply transition to site config
- `handleAction()` branching by workflow domain
- `handleSubmit()` branching by workflow domain
- hardcoded action id enumeration
- contact-page context loading
- visible workflow context mutation based on active domain

### 2. Step controller pattern

Is the `*Step.ts` controller pattern still the right orchestration layer?

Yes.

If yes, what should every step controller own?

- submit handling
- action handling
- domain state transitions
- message generation calls
- draft merge logic
- API sequencing
- domain-specific context loading and visible-context calculation

What should be standardized across all step controllers?

- common controller interface
- common result contract for submit/action
- consistent context loader hook
- consistent initial workflow hook
- consistent action dispatch shape

What should stay domain-specific?

- decision modes
- card graphs
- summary/proposal schemas
- apply logic
- routing suggestions
- saved-value / patch behavior

### 3. Card system structure

What is the best consistent file shape for frontend domain cards?

Per card:

- `definition.ts` or `card.ts`
- `types.ts`
- `review.ts`

Under:

- `core/workflow/<domain>/cards/<cardKey>/`

How should assistant card files and workflow card files relate?

They should not be separate peers long-term. Assistant should consume domain cards, not define them.

What should live in `admin/assistant/cards/...`?

Ideally nothing domain-specific long-term. If anything remains, it should be shell-only adapters, not card definitions.

What should live in `core/workflow/<domain>/cards/...`?

- complete card definitions
- draft extraction
- card review builders
- patch/apply payload builders
- sequencing metadata
- type guards

What is duplicated today?

- card keys
- draft extraction logic
- summary identification
- card-specific review ownership
- card progression metadata
- local guard helpers

What should be standardized before we build more cards?

- one card definition shape
- one place for card ownership
- one review-card output pattern
- one way to map summary/model input -> active card

### 4. Shared helpers vs domain files

Which helpers are truly shared and should remain in `core/workflow/shared/`?

- `confirmation.ts`
- `text.ts`
- `display.ts`
- maybe tiny generic guard helpers if reused broadly

Which files currently pretend to be shared but are really domain-specific?

- `core/messages.ts`
- much of `core/types.ts`
- `core/workflow/router.ts`

Which repeated helpers should be centralized now?

- small `isRecord` / `stringValue` / list parsing helpers if actually reused
- possibly generic review value formatting helpers

Where should generic display, text, and confirmation utilities live?

- `core/workflow/shared/`

### 5. Message and review ownership

Should `core/messages.ts` continue to exist?

Not in its current form.

If not, how should message builders be split?

- shell seed/reset helpers in assistant layer
- domain messages in each `core/workflow/<domain>/messages.ts`
- review builders near the cards or near domain review files

Should each domain own summary/proposal/confirmed/edit/apply/review helpers?

Yes.

What tiny message primitives, if any, should remain shared?

- maybe generic shell seed/route-offer helpers only
- no domain dispatch

### 6. Page context ownership

Should page-context bootstrap live in assistant-layer files instead of `core`?

Yes.

What context should be frontend-owned?

- pathname
- page/domain key
- shell title/goal/prompt fallback
- current page id
- active card key
- in-memory workflow state

What context should eventually come from backend `/context`?

- current saved values
- card capabilities
- allowed transitions
- domain-specific instructions
- page-template capabilities
- domain entry message and review metadata where useful

What should the frontend stop hardcoding?

- full prompt prose for mature domains
- card progression copy inside shell files
- future-domain placeholders as if they are real runtime context
- domain transition text in `assistantController.ts`

### 7. Type ownership

What should remain in `frontend/src/features/orion/core/types.ts`?

Only shell-level and tiny shared UI/workflow primitives.

What should move into domain workflow folders?

- all summaries
- all proposals
- all decisions
- all card drafts
- domain-specific actions if they remain string-based

What unions or broad shared types are becoming risky?

- `OrionWorkflowSummary`
- `OrionWorkflowProposal`
- global action id union
- giant `OrionLabels` type as one monolith

How should shared UI shell types be separated from domain workflow contracts?

- shell/UI types in assistant-layer or shell core file
- domain contracts in `core/workflow/<domain>/types.ts`
- tiny shared workflow primitives only in shared types

### 8. Site Profile vs Site Config consistency

Which parts of `site_profile` are already cleaner than `site_config`?

- backend endpoint naming
- domain-local message ownership
- simpler domain story
- less global dispatch reliance

Which parts of `site_config` are still the better pattern?

- multi-card sequencing
- active card behavior
- switch-card behavior
- card-specific save/review checkpoints

What exact frontend structure should both domains converge on?

- shell runtime in assistant layer
- domain controller in workflow domain folder
- domain-local messages/types/context
- domain-owned cards under `core/workflow/<domain>/cards/`
- thin API client under `admin/api/`

What should be fixed now before more domains are added?

- unify `site` vs `site_config`
- move cards into domain folders
- collapse `core/messages.ts`
- shrink `core/types.ts`
- remove domain branching from shell controller

### 9. Future domain readiness

What structure would scale cleanly to `header_nav`, `footer`, more page-template domains, and other multi-card flows?

- shell controller + domain registry
- one domain controller per domain
- optional domain card registry
- domain-local context loader
- domain-local messages/review builders
- tiny shared primitives only

What current patterns will become painful if copied forward?

- shell-level `if/else` for every domain
- global action unions for every card
- split assistant/core card ownership
- fake-global message/type hubs
- inconsistent domain key naming

## Verification Performed

- Read and compared assistant shell entrypoints, step controllers, card folders, workflow folders, shared helpers, and API client files.
- Checked actual file tree layout under the Orion frontend feature folders.
- Verified the requested output file path exists in the repo at:
  - `/home/aaron/workspace/repos/joycerobins/hermes/audits/orion/assistant_audit/orion_assistant_layer_audit_prompt.md`
- Attempted a TypeScript check, but the session environment does not have `pnpm` installed, so no project-wide compile verification was possible from this shell.
