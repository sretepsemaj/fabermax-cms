# Orion Site Settings readiness audit

Branch: `orion/site-settings-decide`

Scope reviewed:
- `frontend/src/features/orion/admin/assistant/`
- `frontend/src/features/orion/admin/api/`
- `frontend/src/features/orion/core/messages.ts`
- `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/core/workflow/`
- `backend/app/api/endpoints/orion/site.py`
- `backend/app/services/orion/site/`
- `backend/app/schemas/orion/site.py`

Constraint followed: no application code was modified.

## Executive summary

The refactor is a real improvement. The frontend is meaningfully easier to navigate than before, and Site Settings now has a recognizable end-to-end vertical slice:
- domain API file
- domain types
- domain messages
- domain step controller
- backend decide/summary/proposal/apply endpoints

That said, the structure is not fully settled yet. The main remaining issue is that Orion still has a partially shared, partially domain-local workflow model. Site Settings was split into better folders, but some orchestration still lives in cross-domain files with overlapping responsibilities.

My practical take:
- good enough structure to finish Site Settings now: yes
- good enough structure to scale to many more domains without another cleanup pass: not yet
- safest next move: finish Site Settings using the current shape, with only a few targeted boundary fixes

## 1. Did the frontend refactor create a clear enough structure for adding Site Settings?

Yes, mostly.

What is better now:
- `admin/assistant/` is a much clearer name than `admin/client/`. It tells you this is the UI/runtime orchestration layer, not just transport.
- `admin/api/siteSettings.ts` mirrors `admin/api/siteProfile.ts`, which makes the backend contract easy to follow.
- `core/workflow/siteSettings/` now owns Site Settings types/messages/merge logic, which is the right direction.
- `siteSettingsStep.ts` matches the same basic step-controller pattern as Site Profile.

Why I say “mostly” instead of “fully”:
- `core/messages.ts` still acts like a cross-domain message dispatcher even though message construction has already moved into domain folders.
- `core/types.ts` is still the central bucket for unrelated concerns: UI labels, chat messages, workflow unions, assistant state, and page context.
- `assistantController.ts` still contains the real domain orchestration decisions, including cross-step transitions.

So the structure is now clear enough to finish Site Settings, but not yet clean enough to call the pattern proven.

## 2. Are there stale imports, misleading names, or duplicated responsibilities left?

Yes.

### A. `core/messages.ts` is still too smart

It currently imports domain-specific message builders from:
- `workflow/siteProfile`
- `workflow/siteSettings`
- `workflow/contactPage`

and then re-dispatches through shared helpers like:
- `createSummaryMessage`
- `createConfirmedMessage`
- `createProposalMessage`
- `createApplySuccessMessage`

This is now an awkward middle state.

You already moved domain message builders into domain folders. The shared file is now mostly a router over domain routers. That adds:
- extra indirection
- runtime type-guard branching
- another place to update when adding a domain

Practical conclusion: keep `createSeedMessage` in shared if you want, but the domain-specific summary/proposal/confirmed/apply message routing should probably live with each step controller or each domain package, not in `core/messages.ts`.

### B. `core/types.ts` still mixes several layers

It currently contains:
- domain re-exports
- workflow domain/step/state unions
- assistant UI state
- message/review types
- label types
- a UI-facing `OrionPageContext`

This is better than the old monolith, but still too broad.

Most important issue: there are now two different `OrionPageContext` types.
- `frontend/src/features/orion/core/types.ts` defines the resolved UI shape
- `frontend/src/features/orion/core/pageContext.ts` defines the translation-key/fallback config shape

They have different fields but the same name. That is a strong “future confusion” signal.

### C. Some file names are still misleading

Backend:
- `backend/app/services/orion/site/queries.py` is not really just queries; it contains capabilities plus summary model orchestration.
- `backend/app/services/orion/site/commands.py` contains both proposal generation and DB apply logic.

This is survivable for now, but the names do not match the responsibilities well.

Frontend:
- `core/workflow/router.ts` exports only `./siteProfile/route`, which is misleading because it is named as if it is the router for all Orion workflow domains.

### D. There is still duplication across step controllers

`siteProfileStep.ts` and `siteSettingsStep.ts` are intentionally parallel, which is good. But they currently duplicate a lot of the same confirmation/proposal/apply flow code.

I would not abstract that yet, but it is still duplicated responsibility today.

### E. Likely stale/dead code already exists

These appear unused or only half-integrated:
- `core/workflow/siteProfile/route.ts` exports `routeSiteProfileMessage`, but the assistant controller does not use it
- `core/workflow/siteProfile/intents.ts` is empty
- `core/workflow/siteSettings/intents.ts` exports `isSeoDescriptionQuestion`, but I did not find a caller
- `core/messages.ts` exports `createPagesSeedMessage`, but I did not find a caller

That is not a crisis, but it is a sign the architecture is between phases.

## 3. Is `assistantController.ts` still doing too much, or is it acceptable for now?

It is still doing too much, but it is acceptable for now.

What it currently owns:
- bootstrapping context and labels
- state loading/saving
- workflow normalization
- workflow selection per pathname
- UI render cycle
- panel open/close/expand interactions
- form submit logic
- confirmation shortcuts
- site-profile-to-site-settings transition logic
- dispatch to each domain step controller
- action button handling

That is a large orchestration surface.

Why it is acceptable right now:
- it is still readable
- domain-specific work is mostly delegated into `siteProfileStep`, `siteSettingsStep`, and `contactPageStep`
- the app is still in the “prove the workflow” phase, not the “optimize orchestration purity” phase

Why I would not call it finished:
- it knows too much about cross-domain transitions (`site_profile -> site`)
- it contains routing and reset behavior that should eventually be extracted into a small workflow session layer
- it still couples seeded messages, workflow state, and visible context updates

Practical recommendation:
- do not try to replace it with a generic assistant engine yet
- do make a few targeted extractions after Site Settings works end to end

## 4. Does Site Settings have the same pattern as Site Profile where it matters?

Mostly yes, but not fully.

### Where the pattern matches well

Frontend:
- `admin/api/siteSettings.ts` mirrors `admin/api/siteProfile.ts`
- `admin/assistant/steps/siteSettingsStep.ts` mirrors `siteProfileStep.ts`
- `core/workflow/siteSettings/types.ts` mirrors the existence of domain-local types
- `core/workflow/siteSettings/merge.ts` mirrors domain-local merge logic
- `core/workflow/siteSettings/messages.ts` mirrors domain-local message formatting

Backend:
- `api/endpoints/orion/site.py` matches the same endpoint shape: decide, summary, proposal, apply
- `schemas/orion/site.py` mirrors the domain contract split
- `services/orion/site/decide.py` mirrors the “decision first” pattern

### Where it still does not match cleanly

- Site Profile has a domain-specific `route.ts`; Site Settings does not. Instead, Site Settings decision/routing behavior lives mostly in `siteSettingsStep.ts` plus a small `intents.ts` file.
- Site Profile has more mature display/review separation (`display.ts`, `review.ts`), while Site Settings is still simpler and text-oriented.
- Site Profile message generation is more directly domain-owned; Site Settings still partially routes through `core/messages.ts`.
- Site Profile has the cross-step transition behavior built around it because it is step 1; Site Settings is downstream of that transition and therefore not yet as self-contained.

Bottom line: the pattern matches enough to finish the feature, but Site Settings is still one half-step behind Site Profile in domain completeness.

## 5. What exact files should we touch next to finish the Site Settings flow?

If the goal is “finish Site Settings with minimal churn,” these are the highest-value files.

### Highest priority

1. `frontend/src/features/orion/admin/assistant/assistantController.ts`
- tighten Site Settings flow handoff after Site Profile apply
- verify submit/action/reset behavior around `site` domain
- reduce brittle inline transition logic if needed

2. `frontend/src/features/orion/admin/assistant/messages.ts`
- make sure seeded/reset messages follow the active workflow domain, not just the original page context
- this matters especially after transitioning from Site Profile into Site Settings in the same assistant session

3. `frontend/src/features/orion/admin/assistant/stepPromptContext.ts`
- align visible step/title/goal switching with the actual workflow domain
- this is already close, but it is part of the same transition correctness surface

4. `frontend/src/features/orion/admin/assistant/steps/siteSettingsStep.ts`
- finish the user-facing Site Settings conversation behavior
- confirm proposal/apply/edit/confirm states feel complete
- decide whether any extra answer/redirect handling is needed before calling summary

5. `frontend/src/features/orion/core/pageContext.ts`
- verify that path-based initial context still aligns with workflow domain rules
- especially important because page context uses `site_settings` while workflow domain uses `site`

### Medium priority cleanup directly related to finishing the flow

6. `frontend/src/features/orion/core/messages.ts`
- narrow it down to truly shared message helpers
- or at minimum stop expanding it further while Site Settings completes

7. `frontend/src/features/orion/core/types.ts`
- at least resolve the `OrionPageContext` naming collision
- full splitting can wait, but this specific confusion is worth fixing soon

### Backend files only if behavior gaps show up

8. `backend/app/services/orion/site/decide.py`
- touch only if decision routing is too weak in real use
- the shape is already reasonable

9. `backend/app/services/orion/site/commands.py`
- touch only if proposal generation or apply behavior is missing fields or producing weak defaults

10. `backend/app/schemas/orion/site.py`
- touch only if the frontend reveals a missing contract field

In short: the next work is mostly frontend orchestration, not backend schema surgery.

## 6. What should we avoid refactoring until after Site Settings works end to end?

Avoid these for now:

### A. Do not build a generic Orion step engine

It is too early.

Yes, the three step controllers share a pattern. But the differences still matter:
- Site Profile has cross-step transition behavior
- Site Settings has decide-before-summarize behavior
- Contact Page needs page context and page ID

A generic engine now would likely hide important differences and slow shipping.

### B. Do not over-normalize all decision types yet

You can already see overlap between:
- `OrionSiteProfileDecision`
- `OrionSiteDecision`

But only extract a shared decision type after at least one more domain uses the same fields without awkward exceptions.

### C. Do not reorganize backend `site/` files just for naming purity

Yes, `queries.py` and `commands.py` are imperfect names. But renaming them now does not help finish the flow. That can wait until the backend pattern is proven across more domains.

### D. Do not split `assistantController.ts` into many micro-files yet

Small extractions are okay. A big decomposition pass is not.

### E. Do not refactor `core/types.ts` into many files unless the split is obvious

One targeted cleanup is worthwhile now: fix the duplicate `OrionPageContext` naming.
A broad types refactor can wait until Site Settings is working and you know which shared types are truly stable.

## 7. Any risks with the current workflow domain routing?

Yes.

### A. Domain naming is still inconsistent

There are multiple names representing roughly the same concept:
- page context key: `site_settings`
- workflow domain: `site`
- backend route folder and endpoint: `site`
- UI labels/title: `Site Settings`

This works, but it increases cognitive overhead. The biggest practical risk is not runtime breakage today; it is future mistakes.

### B. Initial context vs active workflow can drift

The assistant starts from `data-page-context`, but the active step display is later rewritten by `contextForDomain()` based on workflow state.

That is okay in principle, but it means the correctness of:
- `messages.ts` seed/reset behavior
- `assistantController.ts` workflow changes
- `stepPromptContext.ts` visible card updates

all need to stay aligned.

The current setup is better than before, but still somewhat brittle because these responsibilities are spread across several files.

### C. `workflowDomainForPath()` is still a narrow routing rule

Current rules:
- `/admin/site*` -> `site`
- `/admin/pages/:id` -> `contact_page`
- everything else -> `site_profile`

Risks:
- any future page-editing path that is not exactly `/admin/pages/:id` will silently fall back to `site_profile`
- any future Orion domain added under a new admin path will require careful updates in multiple places

### D. `core/workflow/router.ts` is misleading

It exports only the Site Profile route helper, but the filename suggests a broader workflow routing abstraction.

That is a maintainability risk because future engineers will expect it to be authoritative when it is not.

## Recommended next-step checklist

Keep this scoped.

1. Finish the Site Settings user flow in `admin/assistant/assistantController.ts` and `steps/siteSettingsStep.ts`
2. Make seeded/reset assistant messages domain-aware in `admin/assistant/messages.ts`
3. Align page context naming and visible step context between:
   - `core/pageContext.ts`
   - `admin/assistant/stepPromptContext.ts`
   - `assistantController.ts`
4. Remove or stop relying on stale shared message routing in `core/messages.ts`
5. Fix the duplicate `OrionPageContext` naming collision before adding another Orion domain
6. Leave broader type unification and generic workflow abstractions for after Site Settings works end to end

## Practical recommendations by file

### Frontend

- `admin/assistant/assistantController.ts`
  - keep
  - finish flow behavior here
  - avoid major architectural rewrite now

- `admin/assistant/messages.ts`
  - likely next fix
  - make resets/seeds reflect active domain transitions

- `admin/assistant/stepPromptContext.ts`
  - keep
  - align naming with context source

- `admin/assistant/steps/siteSettingsStep.ts`
  - primary feature file for completion
  - keep matching Site Profile pattern where possible

- `core/messages.ts`
  - do not expand further
  - consider shrinking after Site Settings works

- `core/types.ts`
  - do one focused cleanup: resolve duplicate page-context naming
  - postpone bigger split unless the next domain proves it

- `core/workflow/router.ts`
  - either make it real later or rename/remove it later
  - not urgent for shipping Site Settings

### Backend

- `api/endpoints/orion/site.py`
  - good enough for now

- `services/orion/site/decide.py`
  - good enough for now
  - tune only if real conversations expose routing misses

- `services/orion/site/commands.py`
  - good enough for now
  - improve only if proposal/apply data quality is insufficient

- `schemas/orion/site.py`
  - good enough for now
  - avoid premature shared-decision abstraction

## Final recommendation

The current branch is in a good enough shape to finish Site Settings without another structural refactor first.

If you want the safest path:
- finish Site Settings in the current pattern
- make the transition/reset/context files consistent
- fix the `OrionPageContext` naming collision
- avoid generic abstraction until one full end-to-end Site Settings flow is working in real usage

That gets you a working feature and preserves enough signal to decide what should actually become shared next.
