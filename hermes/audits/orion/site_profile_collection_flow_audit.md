# Orion Site Profile Collection Flow Audit

## Observed Problem

The current Step 01 implementation is structurally split between a backend that already thinks in three cards and a frontend that still behaves like a mostly single-card, page-level collector.

The result is a broken collection/apply contract:

- Backend Site Profile supports three card summarizers:
  - `backend/app/services/orion/site_profile/cards/site_type/summary.py`
  - `backend/app/services/orion/site_profile/cards/starter_pages/summary.py`
  - `backend/app/services/orion/site_profile/cards/media/summary.py`
- Frontend Site Profile only registers one real card: 
  - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts` only includes `siteTypeCard`
- The first visible Step 01 prompt is still a bundled page prompt from:
  - `frontend/src/features/orion/admin/assistant/pageContext.ts`
- After any card update, frontend immediately calls `/post-proposal`, stores a step-wide proposal, and moves to `summary_ready`:
  - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `confirm_summary` currently means “show the final proposal/apply review”, not “save this card and move to the next card”:
  - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`

So the current UX is neither fully page-level nor fully card-level. It is a mixed transitional flow:

- page-level entry prompt
- card-level backend extraction
- step-level summary/review
- final apply available too early
- no clean frontend-owned multi-card progression

My opinionated conclusion: the correct target is your suspected option 4.

Site Profile should:
- collect cards explicitly, one card at a time
- keep Step 01 draft state in frontend workflow state while collection is in progress
- use `/post-proposal` after each card to update the draft/proposal scaffold
- only surface final Step 01 review/apply once required cards are sufficiently complete
- persist nothing until `/apply`

## Current Workflow Shape

Current public backend family is already in the intended Orion shape:

- `GET /orion/v1/site-profile/context`
- `POST /orion/v1/site-profile/decide`
- `POST /orion/v1/site-profile/post-proposal`
- `POST /orion/v1/site-profile/apply`

Entrypoints:

- Frontend step controller:
  - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- Frontend API client:
  - `frontend/src/features/orion/admin/api/siteProfile.ts`
- Backend endpoint:
  - `backend/app/api/endpoints/orion/site_profile.py`
- Backend decisioning:
  - `backend/app/services/orion/site_profile/decide.py`
- Backend proposal/update stage:
  - `backend/app/services/orion/site_profile/post_proposal.py`
- Backend final proposal builder:
  - `backend/app/services/orion/site_profile/proposal.py`
- Backend persistence:
  - `backend/app/services/orion/site_profile/apply.py`

But the workflow contract is inconsistent across layers.

1. Entry experience is page-level.
   - `frontend/src/features/orion/admin/assistant/pageContext.ts` seeds Site Profile with a bundled three-part prompt:
     - what kind of work/business/project
     - starter pages
     - media organization
   - `frontend/src/features/orion/admin/assistant/messages.ts` renders that as the initial assistant message.

2. Runtime processing is card-level on the backend.
   - `backend/app/services/orion/site_profile/page_context.py` defines card contracts for:
     - `site_type`
     - `starter_pages`
     - `media`
   - `backend/app/services/orion/site_profile/cards/registry.py` routes summary generation by `card_key`.

3. Runtime processing is only partly card-level on the frontend.
   - `siteProfileStep.ts` sends `card_key` and `current_card_draft` into `/decide` and `/post-proposal`.
   - But frontend only knows how to resolve one actual card object: `site_type`.
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts` exports only `siteTypeCard` in `SITE_PROFILE_CARDS`.

4. Proposal timing is step-wide, not card-completion-aware.
   - `backend/app/services/orion/site_profile/post_proposal.py` always returns both:
     - `summary`
     - `proposal`
   - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts` always stores both after any successful card update.

5. Apply timing is effectively available after the first meaningful card answer.
   - After first update, frontend has `summary` and `proposal`.
   - On confirm, `confirmSiteProfileDraft()` moves workflow to `proposal_ready` and shows apply UI.
   - There is no readiness gate tied to all Step 01 cards.

So the real current shape is:

- page-level intro
- active backend card inference/defaulting
- card extraction into a merged summary
- immediate whole-step proposal generation
- early proposal/apply availability

## Current Turn-by-Turn Behavior

### 1. Entering Step 01

Frontend files involved:
- `frontend/src/features/orion/admin/assistant/assistantController.ts`
- `frontend/src/features/orion/core/workflow/state.ts`
- `frontend/src/features/orion/admin/assistant/messages.ts`
- `frontend/src/features/orion/admin/assistant/pageContext.ts`

Backend files involved:
- none at runtime on first load for Site Profile context
- notably, `GET /context` exists in `backend/app/api/endpoints/orion/site_profile.py` but is not used by frontend

What happens:
- `workflowDomainForPath()` in `frontend/src/features/orion/core/workflow/state.ts` maps `/admin/site-profile` to `site_profile`.
- `createWorkflowForDomain('site_profile')` creates:
  - `domain: 'site_profile'`
  - `step: 'collecting'`
  - `summary: null`
  - `proposal: null`
  - no explicit `activeCardKey`
- `messagesForPath()` in `frontend/src/features/orion/admin/assistant/messages.ts` seeds the page with `createSeedMessage(context)`.
- The prompt shown is the page-level bundled Site Profile prompt from `frontend/src/features/orion/admin/assistant/pageContext.ts`.

State shape after load:
- local workflow only
- no backend draft
- no proposal
- no persisted data
- no explicit active card in state

Is it page-level or card-level?
- Visually: page-level
- Structurally: ambiguous
- Internally: backend will later default to card `site_type`

Why the first prompt sounds bundled instead of like a first-card prompt:
- Because the actual prompt is still the old page context fallback text in `pageContext.ts`, not `siteTypeCard.entryMessage`.
- `siteTypeCard.entryMessage` exists in `frontend/src/features/orion/core/workflow/siteProfile/cards/siteType/definition.ts`, but it is never used to bootstrap Step 01 entry.

### 2. Answering the first Site Profile prompt

Frontend files involved:
- `frontend/src/features/orion/admin/assistant/assistantController.ts`
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `frontend/src/features/orion/admin/api/siteProfile.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/merge.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`

Backend files involved:
- `backend/app/api/endpoints/orion/site_profile.py`
- `backend/app/services/orion/site_profile/decide.py`
- `backend/app/services/orion/site_profile/page_context.py`
- `backend/app/services/orion/site_profile/post_proposal.py`
- one of the card summarizers under `backend/app/services/orion/site_profile/cards/`
- `backend/app/services/orion/site_profile/proposal.py`

Actual flow:
1. User submits text.
2. `assistantController.ts` routes submit to `siteProfileStep.handleSubmit()`.
3. `siteProfileStep.ts` resolves active card with:
   - `getSiteProfileCard(workflow.activeCardKey)`
   - because `activeCardKey` is unset, frontend defaults to `siteTypeCard`
4. Frontend calls `/decide` with:
   - `message`
   - `current_draft` (usually null on first answer)
   - `card_key: 'site_type'`
   - `current_card_draft: null`
5. Backend `decide.py` builds a card-aware decision context using:
   - `site_profile_decide_context_for_model()` in `page_context.py`
6. If backend returns `should_change_draft = true` with `mode = 'update_card'`, frontend calls `/post-proposal`.
7. Backend `post_proposal.py`:
   - summarizes the active card with `summarize_site_profile_card(card_key, ...)`
   - merges with prior summary via `_merge_site_profile_summary()`
   - immediately builds a full proposal with `propose_site_profile_from_summary()`
8. Frontend stores:
   - `step: 'summary_ready'`
   - `activeCardKey: decision.card_key || activeCard.cardKey`
   - `summary: mergedSummary`
   - `proposal: result.proposal`
9. Frontend appends `createSiteProfileSummaryMessage()`.

Critical behavior after first answer:
- The user does not get a “Site Type saved, next is Starter Pages” handoff.
- The user gets a step-wide summary/review card from `frontend/src/features/orion/core/workflow/siteProfile/messages.ts` and `review.ts`.
- That review includes starter pages/media sections even if they are empty.

So after the first answer, the system is already acting like it has a whole-step review candidate, not like it is progressing to the next card.

Is anything persisted?
- No backend persistence yet.
- Only local frontend workflow state plus returned proposal JSON.

### 3. Answering the second prompt / second turn

There are two materially different second-turn paths.

#### Path A: user keeps editing without confirming

Frontend files involved:
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`

Backend files involved:
- `backend/app/services/orion/site_profile/decide.py`
- `backend/app/services/orion/site_profile/post_proposal.py`
- possibly another card summarizer, if switch succeeds semantically

What happens:
- Workflow is already `summary_ready`.
- Another text submit goes back through `/decide`.
- If backend returns another `update_card`, frontend calls `/post-proposal` again and overwrites `summary/proposal` with merged step state.

But the actual owner of card progression is unclear because:
- frontend still only has one registered Site Profile card object
- backend may return `switch_card` to `starter_pages` or `media`
- frontend tries `getSiteProfileCardByKey(decision.target_card_key)`
- that lookup fails for `starter_pages` and `media` because they are not registered in `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`

When that happens, the switch is dropped and the flow falls back into generic answer/edit behavior.

#### Path B: user confirms/saves after first card

Frontend files involved:
- `frontend/src/features/orion/admin/assistant/assistantController.ts`
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`

Backend files involved:
- none at confirm time

What happens:
- Text confirmation or confirm action hits `confirmSiteProfileDraft()` in `siteProfileStep.ts`.
- If `workflow.summary` and `workflow.proposal` exist, frontend moves directly to:
  - `step: 'proposal_ready'`
- It appends:
  - confirmed message
  - full proposal review message with `apply_proposal`

So “save card” does not mean “advance to next card”.
It means “promote current step-wide proposal to apply-ready”.

### 4. Reaching review/apply state

Frontend files involved:
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/review.ts`

Backend files involved:
- proposal already came from `backend/app/services/orion/site_profile/post_proposal.py`
- final persistence only on `backend/app/services/orion/site_profile/apply.py`

Review/apply availability now:
- review summary appears after the first successful card update
- apply becomes available after the first confirm, regardless of whether Step 01 is actually complete across cards
- `/apply` persists the whole `OrionSiteProfileProposal`

Persistence before final apply:
- none

Persisted on apply:
- `backend/app/services/orion/site_profile/apply.py` writes the final proposal to site profile storage and ensures default pages

## What Is Structurally Working

Several pieces are already pointed in the right direction.

1. Backend public endpoint family is already correct.
   - `backend/app/api/endpoints/orion/site_profile.py`
   - The domain already exposes the standard Orion surface: `/context`, `/decide`, `/post-proposal`, `/apply`.

2. Backend card contracts are real and useful.
   - `backend/app/services/orion/site_profile/page_context.py`
   - `backend/app/services/orion/site_profile/cards/registry.py`
   - `backend/app/services/orion/site_profile/cards/site_type/contract.py`
   - `backend/app/services/orion/site_profile/cards/starter_pages/contract.py`
   - `backend/app/services/orion/site_profile/cards/media/contract.py`
   - This is the correct direction for explicit card ownership.

3. Backend summarization is already card-specific.
   - `site_type/summary.py`
   - `starter_pages/summary.py`
   - `media/summary.py`
   - This is structurally better than a single monolithic Step 01 parser.

4. Backend apply boundary is still clean.
   - `backend/app/services/orion/site_profile/apply.py`
   - Nothing is persisted until `/apply`.
   - That part is good and should stay.

5. Frontend already passes card-specific context into `/decide` and `/post-proposal`.
   - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
   - That is the right API shape, even though the frontend state machine is not finishing the job.

6. Site Config is a useful structural reference for card-specific reviews.
   - `frontend/src/features/orion/core/workflow/siteConfig/messages.ts`
   - Site Config summary messages are card-aware and show “Save branding”, “Save typography”, etc.
   - Site Profile does not yet do this, but the comparison is helpful.

## Where Collection Ownership Is Unclear

This is the main architectural problem.

Current behavior is mixed/unclear collection, not clean card-level collection.

Why:

1. Entry ownership is still page-level.
   - `frontend/src/features/orion/admin/assistant/pageContext.ts` frames Site Profile as one bundled prompt.

2. Update ownership is backend-card-level.
   - `backend/app/services/orion/site_profile/cards/*`

3. Review ownership is step-level.
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   - After a single card update, Site Profile renders a step-wide review card instead of a card confirmation/next-card handoff.

4. Progression ownership is missing.
   - There is no trustworthy frontend state machine that says:
     - current card
     - completed cards
     - next card
     - readiness for final review
   - `OrionWorkflowState` in `frontend/src/features/orion/core/types.ts` only carries one `activeCardKey`, one `summary`, and one `proposal`.
   - There is no explicit `stepDraft`, `completedCardKeys`, or `readyToApply` contract.

5. Frontend card registry is incomplete.
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts` only knows `site_type`.
   - That alone prevents clean frontend-owned progression across `starter_pages` and `media`.

So the current owner of card progression is effectively “nobody”.

- backend knows cards exist
- frontend state shape does not fully model them
- frontend rendering does not honor them
- proposal/apply timing ignores them

## Decide Boundary

Current `decide.py` is mostly in the right category, but the surrounding flow makes its output do the wrong job.

Current responsibility:
- `backend/app/services/orion/site_profile/decide.py` classifies a user turn into:
  - `update_card`
  - `answer_question`
  - `save_card`
  - `switch_card`
  - `redirect_domain`
  - `off_topic`
- It also returns:
  - `card_key`
  - `target_card_key`
  - `target_domain_key`
  - `offer_navigation`
  - `should_change_draft`

That is basically the right kind of boundary.

What is good:
- it is routing/interpretation, not persistence
- it is card-aware
- it separates `switch_card` from `redirect_domain`
- it supports off-topic and explanatory turns

What is wrong around it:
- frontend cannot reliably consume `switch_card` for Site Profile because only one card is registered
- `save_card` is interpreted by frontend as “confirm step-wide draft/proposal”, not “commit current card and continue to next card”
- `decide` is therefore forced into a half-card, half-step lifecycle

Ideal responsibility for `decide` in Site Profile:
- recognize whether the message is:
  - question about active card/page
  - update to active card
  - explicit save/continue of active card
  - request to switch to another Site Profile card
  - request to leave Site Profile for another domain
- never decide proposal/apply readiness directly
- never implicitly collapse Step 01 into a final review state

Opinionated target:
- keep `decide.py` as routing/interpretation only
- let frontend own progression state
- let `/post-proposal` update draft/proposal artifacts
- let a separate readiness rule decide when final Step 01 review is available

## Post-Proposal Boundary

This is where the current contract is most structurally wrong.

Current behavior:
- `backend/app/services/orion/site_profile/post_proposal.py` always does all of this after any update:
  1. summarize active card
  2. merge into step-wide summary
  3. build full final proposal with `propose_site_profile_from_summary()`
  4. return both summary and proposal

That is workable as an internal implementation detail, but the frontend currently interprets it too strongly.

Current problem:
- `/post-proposal` is being treated as if “we now have a review/apply-ready Step 01 object.”
- For Site Profile, that is too early.

What `/post-proposal` should do after each card:

After first card (`site_type`):
- return updated step draft summary
- return a partial or provisional proposal scaffold
- return enough metadata for frontend to know:
  - active card saved
  - next card is `starter_pages`
  - final apply is not ready yet

After second card (`starter_pages`):
- return updated merged draft
- return refined proposal scaffold
- return next card `media`
- still not apply-ready unless your explicit readiness rule says otherwise

After third card (`media`):
- return final merged draft
- return reviewable proposal
- mark Step 01 ready for review/apply

So yes: `post_proposal.py` should absolutely be allowed to build a partial proposal throughout collection.
But the frontend must stop treating every returned proposal as final-review-ready.

Best contract:
- `/post-proposal` may always return `proposal`
- but it should also return explicit readiness/progression metadata, for example:
  - `active_card_key`
  - `next_card_key`
  - `completed_card_keys`
  - `step_ready_for_review`
  - `step_ready_for_apply`

Right now those fields do not exist in `backend/app/schemas/orion/site_profile.py`.
That is the main schema gap.

## Apply Boundary

Current apply boundary:
- `backend/app/services/orion/site_profile/apply.py` is clean
- persistence happens only here
- this should remain true

Current problem is not the write itself. It is when apply becomes available.

Current behavior:
- apply can become available after the first card, because the frontend already has a proposal and `confirm_summary` promotes it to `proposal_ready`

That is structurally wrong for Site Profile.

Best contract:
- `/apply` should be available only after all required Step 01 cards are sufficiently collected
- “required” should mean:
  - `site_type` completed to minimum structural threshold
  - `starter_pages` and `media` either completed or explicitly skipped/accepted with defaults

My opinionated recommendation:
- Do not allow final Step 01 apply after the first card.
- Do not allow apply after every card.
- Allow apply only after the full Step 01 collection state is reviewable.

Persistence timing should be:
- never persist on per-card save
- never persist on `/post-proposal`
- only persist on `/apply`

## Recommended Target Contract

The correct Step 01 architecture is:

1. explicit card-by-card collection
2. frontend-owned in-memory Step 01 draft/progression state
3. backend `/decide` for interpretation/routing only
4. backend `/post-proposal` for card summarization + merged draft + provisional proposal
5. final review/apply only after Step 01 readiness is reached
6. no persistence until `/apply`

Recommended UX:

1. Enter Step 01
   - show Site Type intro only
   - not the bundled three-part page prompt
   - use a real first-card prompt such as `siteTypeCard.entryMessage`

2. After `site_type` is completed
   - show card review for Site Type only
   - show action like `Save site type`
   - on save, move to `starter_pages`
   - append `siteTypeCard.successMessage`
   - then show `starter_pages` entry prompt

3. After `starter_pages` is completed
   - show card review for Starter Pages only
   - save that card
   - move to `media`

4. After `media` is completed
   - show card review for Media only
   - save that card
   - then show final Step 01 review

5. Final Step 01 review
   - show whole-step review/proposal
   - now show `Apply Step 01` / `Save Site Profile`

Recommended persistence model:
- `activeCardKey`, partial draft, proposal scaffold, and readiness stay in frontend workflow state until final apply
- backend returns structured draft/proposal results after each card turn
- database persistence happens only on `/apply`

This is the smallest contract that fits both the public Orion family and the fact that Site Profile is genuinely a staged collector.

## Frontend Responsibilities

Frontend should own all of this:

1. Entry bootstrap into the correct first card
   - `site_profile` should initialize with `activeCardKey: 'site_type'`
   - first visible prompt should come from the card, not the generic page prompt

2. Full Site Profile card registry
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts` must register:
     - `site_type`
     - `starter_pages`
     - `media`

3. Card-specific review rendering
   - Site Profile should behave more like `frontend/src/features/orion/core/workflow/siteConfig/messages.ts`
   - after each card update, show a card review and card save action, not a whole-step review

4. Progression state
   Frontend workflow state should explicitly hold:
   - `activeCardKey`
   - `partial summary`
   - `proposal draft`
   - `completedCardKeys`
   - `readyForReview`
   - `readyForApply`

5. Save-card semantics
   - In Site Profile, `confirm_summary` should not mean “prepare final apply” unless the current card is the last required card and the step is ready.
   - Normally it should mean:
     - accept current card draft
     - move to next card
     - preserve merged draft/proposal locally

6. Final review rendering
   - only after the last required card should frontend render the whole-step review/proposal card

Files that need the biggest frontend changes first:
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
- `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
- `frontend/src/features/orion/core/workflow/state.ts`
- likely `frontend/src/features/orion/core/types.ts`
- `frontend/src/features/orion/admin/assistant/pageContext.ts`

Specific frontend problems today:
- `pageContext.ts` still seeds a page-level bundled prompt
- `siteProfileStep.ts` immediately elevates any card update into step-wide `summary_ready`
- `messages.ts` renders a full-step Site Profile summary instead of per-card review states
- `cards/index.ts` only contains `siteTypeCard`
- `core/types.ts` action/state shape is too small for real Site Profile progression

## Backend Responsibilities

Backend should own all of this:

1. `/decide`
   - classify the turn
   - identify active/target card or target domain
   - never persist
   - never own UI progression state

2. `/post-proposal`
   - summarize the active card
   - merge into the step draft
   - build/update proposal scaffold
   - return progression/readiness metadata

3. `/apply`
   - persist only the final accepted proposal

4. `/context`
   - provide card-aware bootstrap metadata
   - frontend should eventually use it instead of hardcoded bundled page prompts

Backend structural changes needed first:

1. `backend/app/schemas/orion/site_profile.py`
   - current `OrionSiteProfilePostProposalData` is too thin
   - it should likely grow fields such as:
     - `active_card_key`
     - `next_card_key`
     - `completed_card_keys`
     - `step_ready_for_review`
     - `step_ready_for_apply`
     - optional `card_review_kind`

2. `backend/app/services/orion/site_profile/post_proposal.py`
   - keep summary merge + proposal generation
   - add explicit readiness/progression outputs instead of assuming frontend will infer them from proposal existence

3. `backend/app/services/orion/site_profile/proposal.py`
   - this can continue building the proposal scaffold throughout collection
   - no need to delay proposal creation until the end, but proposal existence must stop implying apply-readiness

4. `backend/app/services/orion/site_profile/page_context.py`
   - this is largely structurally correct already
   - it already knows cards, ordering hints, and field ownership
   - it should become the canonical source for frontend bootstrap later

5. `backend/app/services/orion/site_profile/decide.py`
   - mostly structurally correct
   - should stay focused on routing/interpretation
   - do not burden it with final apply readiness logic

Backend files that are already mostly correct:
- `backend/app/services/orion/site_profile/decide.py`
- `backend/app/services/orion/site_profile/page_context.py`
- `backend/app/services/orion/site_profile/cards/registry.py`
- `backend/app/services/orion/site_profile/cards/*/contract.py`
- `backend/app/services/orion/site_profile/cards/*/summary.py`
- `backend/app/services/orion/site_profile/apply.py`

Backend files carrying transitional assumptions:
- `backend/app/services/orion/site_profile/post_proposal.py`
  - because it returns a full proposal with no explicit readiness contract
- `backend/app/schemas/orion/site_profile.py`
  - because summary/proposal are not enough to model staged collection cleanly
- `backend/app/services/orion/admin_home/steps/site_profile.py`
  - because its card framing is already ahead of the frontend, while frontend Step 01 entry still uses an older bundled prompt style

## Ordered Fix Plan

1. Fix frontend Site Profile card registration first.
   - Add `starter_pages` and `media` card definitions and register them in:
     - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
   - Without this, backend `switch_card` can never work reliably.

2. Change Site Profile entry bootstrap to first-card entry, not bundled page entry.
   - Initialize `activeCardKey: 'site_type'` when entering `site_profile`.
   - Replace the generic bundled entry prompt with the Site Type card intro.
   - Files:
     - `frontend/src/features/orion/core/workflow/state.ts`
     - `frontend/src/features/orion/admin/assistant/messages.ts`
     - `frontend/src/features/orion/admin/assistant/pageContext.ts`

3. Make Site Profile summary rendering card-specific.
   - Refactor `frontend/src/features/orion/core/workflow/siteProfile/messages.ts` so card updates produce per-card review + save action, similar to Site Config.
   - Do not jump straight to full Step 01 review after first card.

4. Redefine Site Profile `confirm_summary` semantics on the frontend.
   - In `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`, make confirm/save mean:
     - save current card
     - if next card exists, move there and show next-card entry
     - only move to final review/proposal state once Step 01 is actually complete

5. Extend backend `/post-proposal` response shape.
   - Update `backend/app/schemas/orion/site_profile.py`
   - Update `backend/app/services/orion/site_profile/post_proposal.py`
   - Return explicit progression/readiness fields.

6. Add explicit frontend workflow state for staged collection.
   - Extend `frontend/src/features/orion/core/types.ts` and/or `frontend/src/features/orion/core/workflow/state.ts`
   - Track:
     - completed cards
     - ready for final review
     - ready for apply

7. Only after the above, tighten final review/apply gating.
   - Make `apply_proposal` available only when Step 01 is ready.
   - Leave backend `apply.py` unchanged if possible.

8. Later cleanup: wire frontend to use backend `/context` for Site Profile bootstrap.
   - Not required for the first safe fix, but it is the right direction.

This order avoids a broad Orion regression because it starts with the most local truth:
- register the missing cards
- stop using a bundled entry prompt
- stop treating first-card proposal generation as final review readiness

## Direct Answers

1. Current workflow shape
- Current Step 01 is a mixed flow: page-level entry prompt, backend card-level extraction, frontend step-level review, and too-early proposal/apply readiness.
- After the first answer, the system usually treats the turn as a `site_type` card update, calls `/post-proposal`, merges summary, builds a full proposal, and shows a step-wide summary review.
- The first prompt sounds like a bundled three-part page prompt because it comes from `frontend/src/features/orion/admin/assistant/pageContext.ts`, not from the first real card entry message.

2. Current turn-by-turn behavior
- Entering Step 01:
  - frontend: `assistantController.ts`, `state.ts`, `messages.ts`, `pageContext.ts`
  - backend: none used for runtime bootstrap
  - state: `collecting`, no summary/proposal, no persisted data
  - mode: page-level visual entry
- Answer first prompt:
  - frontend: `siteProfileStep.ts`, `api/siteProfile.ts`, `merge.ts`, `messages.ts`
  - backend: `site_profile.py`, `decide.py`, `post_proposal.py`, `proposal.py`, card summarizer
  - state: becomes `summary_ready` with merged summary + proposal
  - mode: backend card-level, frontend step-level review
  - data: local draft/proposal only, not persisted
- Answer second prompt:
  - same files as above
  - if switch to another card is requested, backend can support it, but frontend registry often cannot honor it because only `site_type` exists in the frontend Site Profile card registry
  - if user confirms, frontend jumps to `proposal_ready`
- Reaching review/apply:
  - frontend: `siteProfileStep.ts`, `siteProfile/messages.ts`, `siteProfile/review.ts`
  - backend apply only at `/apply`
  - review/apply becomes available too early, usually after first card confirmation

3. Card collection contract
- Site Profile is currently mixed/unclear collection.
- It is not truly page-level, because backend owns card contracts.
- It is not truly card-level, because frontend progression/review/apply does not honor the multi-card lifecycle.
- Card progression ownership is currently missing on the frontend.

4. Proposal timing
- `POST /post-proposal` is currently called after every successful `update_card` turn in `siteProfileStep.ts`.
- It is already being used after each card-worthy update.
- Structurally, that is fine.
- What is not fine is frontend treating that returned proposal as final-review-ready too early.
- Yes: `/post-proposal` should update a frontend draft/proposal after each card without making final apply available yet.

5. Apply timing
- Apply should not be available after the first card.
- Apply should not be available after every card.
- Apply should be available only after all required Step 01 cards are sufficiently collected or explicitly accepted with defaults/skip behavior.

6. Draft ownership
- During collection, frontend should hold:
  - active card
  - partial summary
  - proposal draft/scaffold
  - readiness-to-review
  - readiness-to-apply
- Backend should return updated summary/proposal plus explicit progression/readiness metadata after each card update.

7. Decide boundary
- `decide.py` is currently mostly doing routing/interpretation, which is good.
- The bigger issue is that frontend interprets `save_card` and proposal existence with the wrong lifecycle.
- Ideal `decide` responsibility: classify user intent, active/target card, domain redirection, and whether draft should change.

8. Post-proposal boundary
- After first card: build merged draft + provisional proposal, not final apply-ready state.
- After second card: same, but more complete.
- After third card: build final reviewable Step 01 proposal.
- Yes, it should build a partial proposal throughout collection.
- Final review/apply should only appear once readiness is explicit.

9. Frontend card progression
- Site Profile should behave more like Site Config structurally, but not identically.
- After `site_type` completed:
  - show Site Type review
  - save Site Type
  - transition to `starter_pages`
- After `starter_pages` completed:
  - show Starter Pages review
  - save Starter Pages
  - transition to `media`
- After `media` completed:
  - show Media review
  - then show final Step 01 review/apply

10. Recommended target behavior
- Final Step 01 behavior should be explicit multi-card collection with one final apply.
- The admin should see one card at a time, with card-specific entry text and card-specific save/review.
- Review/apply should appear only after the step is sufficiently complete.
- Nothing should be persisted before `/apply`.

11. Migration order
- Smallest safe order:
  1. add missing frontend Site Profile cards and registry entries
  2. bootstrap Step 01 into `site_type` instead of bundled page prompt
  3. make Site Profile summary UI card-specific
  4. redefine confirm/save to advance cards instead of immediately preparing final apply
  5. extend backend `/post-proposal` response with readiness/progression metadata
  6. add explicit frontend staged-collection state
  7. gate final review/apply on real step readiness
