# Orion Site Profile Stabilization Audit

## Current Reference Status

Orion `site_profile` is close enough to be treated as the near-reference for staged multi-card collection domains, but it is not yet the copy-this-without-thinking reference.

My blunt read:
- The staged shape is now real on both sides of the boundary.
- The intended contract is visible and mostly respected:
  - `GET /context`
  - `POST /decide`
  - `POST /post-proposal`
  - `POST /apply`
- The frontend flow in `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts` and the backend split in `backend/app/services/orion/site_profile/` are structurally strong enough to stabilize instead of rewrite.

But I would still classify it as:
- Strong enough to guide the next domain conceptually
- Not yet clean enough to clone mechanically

Must-fix before calling it the actual reference pattern:
1. Replace stale backend flow coverage that still targets removed endpoints.
   - `backend/tests/api/orion/site_profile_summary_flow.py`
2. Normalize the `primary_work` vs `work` naming split across context, summaries, proposal metadata, and UI labels.
   - `backend/app/schemas/orion/site_profile.py`
   - `backend/app/services/orion/site_profile/page_context.py`
   - `backend/app/services/orion/site_profile/post_proposal.py`
   - `backend/app/services/orion/site_profile/cards/site_type/summary.py`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
3. Fix the biggest semantics leak in update/refinement: empty updates cannot really remove prior values because merge logic falls back to previous values.
   - `backend/app/services/orion/site_profile/post_proposal.py`
4. Decide the actual apply contract and make it consistent:
   - either explicit button-only final apply
   - or confirmation text can apply
   Right now the UI suggests explicit apply, but `assistantController.ts` still auto-applies on confirmation intent when `proposal_ready`.
5. Resolve the page/editor boundary mismatch between the staged assistant flow and the old direct save form.
   - `frontend/src/features/siteProfile/admin/components/SiteProfilePage.astro`
   - `frontend/src/pages/admin/site-profile.astro`

If those five are cleaned up, `site_profile` becomes a credible reference implementation.

## What Is Already Strong

1. Backend endpoint shape is clean.
   - `backend/app/api/endpoints/orion/site_profile.py`
   - It exposes the exact staged family you want: `/context`, `/decide`, `/post-proposal`, `/apply`.
   - That is the right public shape for future staged domains.

2. Backend file roles are mostly understandable.
   - `decide.py` owns intent classification.
   - `page_context.py` owns model-facing context.
   - `proposal.py` owns proposal shaping.
   - `apply.py` owns persistence.
   - `cards/*` owns card-specific extraction and summaries.
   This is already much better than a blended summary/proposal/apply file.

3. The frontend staged collector is real, not fake.
   - `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts`
   - It actually supports:
     - card-by-card collection
     - summary after each card
     - final whole-step review
     - card-specific edit from final review
     - single apply
     - explicit continue action into Step 02

4. Card definition boundaries are good.
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/`
   - `backend/app/services/orion/site_profile/cards/`
   - The three-card structure is explicit and readable on both sides.

5. The step is already domain-first rather than fake-generic.
   - That is correct at this stage.
   - Reusability is coming from consistent shape, not from premature abstraction.

6. Frontend review rendering is already separated from raw step orchestration.
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   - Not perfect, but directionally right.

7. Admin Home launch ownership looks right.
   - `backend/app/services/orion/admin_home/steps/site_profile.py`
   - Step metadata, allowed templates, and card list are all visible in one place.

## Remaining Rough Edges

### Must-fix before reuse

1. Stale test coverage still targets old endpoints.
   - `backend/tests/api/orion/site_profile_summary_flow.py`
   - It still exercises `/summary` and `/proposal`, not the current `/decide` and `/post-proposal` flow.
   - That undercuts confidence in the current reference shape more than any naming issue does.

2. Update/refinement semantics are weakest where the user tries to remove or clear values.
   - `backend/app/services/orion/site_profile/post_proposal.py`
   - `_merge_site_profile_summary()` uses `next or previous` for strings and lists.
   - That means:
     - "add this" usually works
     - "keep that too" usually works
     - "rename this" works only when the summarizer fully overwrites cleanly
     - "remove this" / "actually clear that" is structurally weak
   - This is the single biggest remaining behavior flaw for a staged collector reference.

3. Assistant flow vs saved page behavior is still split-brain.
   - Assistant flow: `frontend/src/features/orion/**`
   - Saved page form: `frontend/src/features/siteProfile/admin/components/SiteProfilePage.astro`
   - Route shell: `frontend/src/pages/admin/site-profile.astro`
   - The assistant is behaving like the canonical staged path, but the page still presents a legacy direct-save form. That makes the domain feel half-stabilized.

4. Apply is not really one atomic final apply.
   - `backend/app/services/orion/site_profile/apply.py`
   - `backend/app/services/orion/site_profile/_default_pages.py`
   - `_default_pages.py` creates starter pages one by one via `create_admin_page_db(...)`, and failures are converted into warnings after some writes may already be committed.
   - So the public UX says “one final apply,” but the backend behavior is closer to “best-effort multi-write apply.”

5. Final apply is less explicit than the UX wording implies.
   - `frontend/src/features/orion/admin/assistant/assistantController.ts`
   - Confirmation text at `proposal_ready` triggers `apply_proposal` automatically.
   - That is convenient, but it weakens the staged contract you said you want to use as reference.

### Good next cleanup

6. Visible wording is still rough in a few important places.
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   Problems:
   - final review text is serviceable but still generic
   - edit actions are hardcoded and uneven
   - `Media` vs `Media Organization`
   - `Brand Direction` inside the `site_type` review is the wrong phrase for this domain

7. Starter-pages refinement is still more replace-oriented than edit-oriented.
   - It is not obvious that the smallest incremental edit language is preserved cleanly.
   - This is mostly a merge-semantics problem, not a UI structure problem.

8. Media refinement is still the weakest “naming discipline” card.
   - `backend/app/services/orion/site_profile/proposal.py`
   - It has warnings about role suffixes and collection collisions, which is good.
   - But that also shows the card is still relying on proposal-time cleanup to compensate for rough collection inputs.

9. `GET /context` is present on the backend but not clearly part of the frontend step contract.
   - `backend/app/api/endpoints/orion/site_profile.py`
   - `frontend/src/features/orion/admin/api/siteProfile.ts`
   - There is no site_profile context loader on the frontend API side.
   - If this domain is the reference, either use `/context` explicitly or document why the frontend does not need it.

10. Saved page rendering still lags the assistant mental model.
   - The assistant flow thinks in cards and final apply.
   - The page UI still thinks in editable sections plus save button.
   - That mismatch will confuse future reuse.

### Optional later polish

11. The `site_profile` step can eventually use more metadata-driven edit actions.
   - Right now card edit actions are manually listed.
   - That is not urgent, but it is the first reusability cleanup worth doing after semantics and naming are fixed.

12. The generic workflow state can stay thin for now.
   - Do not overbuild it yet.
   - But one or two fields may deserve promotion once another staged domain proves the need.

## Frontend Boundary Review

Overall judgment: mostly strong, but still carrying transitional baggage.

### What should stay

1. Keep `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts` as the step-level orchestration owner.
   It is the right place to own:
   - card progression
   - confirm/edit/apply actions
   - interaction with `/decide`, `/post-proposal`, `/apply`

2. Keep card definitions in:
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/`
   That is a clean reusable pattern.

3. Keep review/message helpers in:
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   Domain-specific review rendering belongs with the domain.

### What should move or be cleaned up

1. `siteProfileStep.ts` is approaching the size where small helper extraction is worth it.
   It is not too large yet, but it already owns too many little decisions:
   - card-confirm progression
   - final-review return logic
   - edit action mapping
   - submit branching
   - summary/proposal refresh plumbing

Small helper split worth doing now:
- Introduce something like:
  - `frontend/src/features/orion/core/workflow/siteProfile/actions.ts`
  - or `frontend/src/features/orion/core/workflow/siteProfile/stepHelpers.ts`
- Move only:
  - edit-action-to-card mapping
  - next-card confirmation transition logic
  - return-to-final-review helpers

Do not split aggressively. Just remove the densest conditional glue.

2. `frontend/src/features/orion/core/workflow/siteProfile/route.ts` looks stale.
   - It still assumes a simpler summary route flow.
   - The real flow is now driven by backend `/decide` plus step orchestration.
   - If nothing imports it for real behavior, remove it.

3. Related route-only types in `frontend/src/features/orion/core/workflow/siteProfile/types.ts` should be folded or removed if they only support that stale route helper.

4. The direct page editor still owns the wrong mental model for a reference staged domain.
   - `frontend/src/features/siteProfile/admin/components/SiteProfilePage.astro`
   - `frontend/src/pages/admin/site-profile.astro`
   The page should become one of these, explicitly:
   - a saved-state review page backed by assistant apply output, or
   - a clearly labeled manual fallback editor

Right now it reads like a parallel primary editor, which weakens the staged reference pattern.

### Workflow-state review

1. The generic workflow state is still thin-but-acceptable.
   - `frontend/src/features/orion/core/types.ts`
   - `frontend/src/features/orion/core/workflow/state.ts`
   I would not broaden it much yet.

2. `returnToFinalReview` is useful but slightly smells like a patch.
   - It is okay for now.
   - It encodes a real UI state: “I am editing a card from final review and should bounce back there after save.”
   - So it is not fake state.
   - But the name is implementation-ish.

Better future name, if another domain needs the same behavior:
- `resumeReviewAfterCardSave`
- or `reviewResumeTarget: 'final_review' | null`

For now: keep it, do not invent a bigger state machine just to avoid one field.

3. The actual noise in workflow state is `confirmed`.
   - `frontend/src/features/orion/core/types.ts`
   - The `site_profile` flow uses `collecting -> summary_ready -> proposal_ready -> applied`.
   - `confirmed` looks like leftover vocabulary and should be removed unless another active domain truly uses it.

4. `workflowDomainForPath()` should stop defaulting unknown paths to `site_profile`.
   - `frontend/src/features/orion/core/workflow/state.ts`
   - That is a quiet footgun and should not be part of a reference pattern.

### Naming/label polish on the frontend

Visible labels still worth fixing now:
- `Brand Direction` in `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
  - wrong label for the `site_type` card
  - should be something like `Site Basics` or `Site Type`
- `Media` vs `Media Organization`
  - pick one public label and keep it everywhere
- `Profile type` in `frontend/src/features/siteProfile/admin/components/SiteProfileTypeSection.astro`
  - conflicts with `Site Type`
- `Continue to Step 02`
  - better as `Continue to Step 02: Site Identity & Theme`

Internal naming still worth cleaning:
- edit action IDs are fine as IDs, but labels should be generated from card metadata instead of hand-coded in `messages.ts`

## Backend Boundary Review

Overall judgment: the boundary split is mostly right, but still slightly loose in semantics and state ownership.

### Current boundary quality

1. `decide.py` is in the right layer.
   - `backend/app/services/orion/site_profile/decide.py`
   - It classifies message intent and card/domain redirection.
   - That belongs here.

2. `post_proposal.py` is the right public stage, but it still owns a little too much state logic.
   - `backend/app/services/orion/site_profile/post_proposal.py`
   - It currently does:
     - card summarization
     - summary merge
     - missing-fields derivation
     - proposal generation handoff
   - That is acceptable, but merge/state logic should migrate into `summary_state.py` if this becomes the reference pattern.

3. `proposal.py` is the right home for proposal shaping and sanitation.
   - `backend/app/services/orion/site_profile/proposal.py`
   - Keep proposal normalization here.

4. `apply.py` is the right home for final persistence.
   - `backend/app/services/orion/site_profile/apply.py`
   - But it needs stronger transactional semantics.

### What is still in the wrong layer

1. Summary merge logic is still stranded in `post_proposal.py`.
   - `backend/app/services/orion/site_profile/summary_state.py` is too small to justify its existence right now.
   - Either:
     - expand `summary_state.py` to own merge/compact/missing-field logic, or
     - fold it back into `post_proposal.py`
   My recommendation: expand it. This pattern will recur.

2. `page_context.py` still contains proposal-shape naming from the old mental model.
   - `_save_shape_for_parent()` should be renamed to something proposal/apply-aligned.
   - Example: `_proposal_shape_for_parent()`.

3. `apply.py` currently mixes “final profile update” with “create starter pages now.”
   - That is unavoidable at some level, but the page creation helper should participate in one apply transaction, not a side-effecting sub-flow with independent commits.

### Schema additions worth making now

Small, worthwhile additions:
1. Add `field_catalog` to the public `OrionSiteProfileContext` schema if it is already computed in `page_context.py`.
   - `backend/app/schemas/orion/site_profile.py`
   - `backend/app/services/orion/site_profile/page_context.py`
   This makes `/context` more clearly useful and more reference-worthy.

2. Add explicit saved-card or review-edit support only if you want server-visible staged semantics.
   - I would not add a huge state schema.
   - But a small `saved_card_values`-style field, similar to `site_config`, may be worth it if future domains need stronger edit/review behavior.

3. Normalize `missing_fields` to machine keys only.
   - Right now the context says active-card field names, but `post_proposal.py` emits human labels like `site type` and `business type`.
   - That should be cleaned now.

### Card-specific update semantics

Weakest cards:
1. `starter_pages`
   - Weak for “keep that too,” “remove that one,” and small list refinements.
   - The issue is not card existence; it is list merge behavior.

2. `media`
   - Weak for “rename this collection,” “remove this role,” and subtle distinctions between roles and collections.
   - Proposal-time warnings show this card still depends on cleanup after collection.

3. `site_type`
   - Strongest of the three for simple overwrite edits.
   - Still weak for explicit clearing because of the merge fallback.

Smallest next step to improve refinement without overcomplicating Mini:
- Add explicit clear/remove semantics in summary merge for lists and strings.
- Do not add a giant diff protocol.
- A small convention is enough, for example:
  - if the active card summary explicitly returns an empty list for a list field, keep the empty list
  - if it explicitly returns empty string for a field, allow clearing when the card update mode was intentional
- That alone would materially improve “remove this,” “actually none,” and “rename this” behavior.

### Saved state / persisted alignment

Current status: mostly okay after apply, but not fully trustworthy as a reference yet.

Good:
- `POST /apply` is the only explicit profile persistence step in the staged flow.
- Proposal generation stays separate from persistence.

Still risky:
1. Page creation is partially side-effecting before the profile update completes.
2. The saved page UI is still a traditional form, not obviously a projection of the assistant-applied staged result.
3. Proposal-to-persisted behavior is slightly underdocumented:
   - some fields are preserved from current state in `apply.py`
   - others come from proposal
   - the proposal is not a full persisted snapshot

That is acceptable, but it should be made explicit if this is the reference contract.

## Naming And Label Issues

### Must-fix now

1. `primary_work` vs `work`
   This is the worst internal naming mismatch in the flow.
   It appears across:
   - `backend/app/services/orion/site_profile/page_context.py`
   - `backend/app/services/orion/site_profile/cards/site_type/contract.py`
   - `backend/app/services/orion/site_profile/cards/site_type/summary.py`
   - `backend/app/schemas/orion/site_profile.py`
   - `backend/app/services/orion/site_profile/post_proposal.py`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`

Pick one canonical internal key now.
My recommendation:
- internal key: `primary_work`
- visible label: `Primary Work`

Reason:
- it is more specific than `work`
- it matches the card contract language already used in context
- it scales better for future domains

2. `_save_shape_for_parent()` in `page_context.py`
   - Misnamed for a proposal/apply contract.
   - Rename to `_proposal_shape_for_parent()`.

3. `Profile type` vs `Site Type`
   - `frontend/src/features/siteProfile/admin/components/SiteProfileTypeSection.astro`
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/siteType/definition.ts`
   Use one public phrase. I would use `Site Type`.

### Good next cleanup

4. `Brand Direction` section title in `review.ts`
   - awkward and misleading for this domain

5. `Media` vs `Media Organization`
   - choose one public card name and one review heading shape
   - I would keep:
     - card name: `Media`
     - review section title: `Media Organization`
   But the top-level card/review title should not drift unpredictably.

6. `Continue to Step 02`
   - too vague for a reference flow
   - better visible label: `Continue to Step 02: Site Identity & Theme`

7. `missing_fields`
   - should carry machine keys, not mixed human labels

### Optional later polish

8. `returnToFinalReview`
   - acceptable for now, slightly patchy name
   - leave until another domain validates the pattern

## Reusability For Future Domains

### Clearly reusable pieces

1. Public endpoint contract
   - `GET /context`
   - `POST /decide`
   - `POST /post-proposal`
   - `POST /apply`

2. Backend service file roles
   - `page_context.py`
   - `decide.py`
   - `summary_state.py`
   - `post_proposal.py`
   - `proposal.py`
   - `apply.py`

3. Cardized domain structure on both frontend and backend
   - frontend cards folder
   - backend cards folder
   - card sequence with per-card contract/definition

4. Frontend step-controller pattern
   - domain step controller owns orchestration
   - cards own domain entry/save labels and summary extraction helpers

5. Final review with edit-back-into-card flow
   - this is a genuinely useful staged-domain pattern

### Should remain domain-specific

1. Proposal shaping
   - `backend/app/services/orion/site_profile/proposal.py`
   - domain-specific and should stay that way

2. Review copy and visible labels
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`

3. Card field contracts and refinement heuristics
   - especially `starter_pages` and `media`

### What should be explicitly documented as the reference contract

For future staged domains, document this exact contract:

1. Backend contract
   - `/context` returns domain context, shapes, allowed values, and field/card metadata
   - `/decide` classifies intent only; it does not mutate persisted data
   - `/post-proposal` updates in-memory draft summary and returns a refreshed proposal
   - `/apply` performs the final write

2. Workflow contract
   - collect card-by-card
   - only active card can update card data
   - after each card update, refresh summary + proposal
   - no durable backend persistence before apply
   - final whole-domain review is mandatory
   - final review can jump back into a specific card
   - exactly one final apply
   - explicit continue into next domain

3. State contract
   - keep frontend workflow state minimal
   - only add generic fields after a second domain proves the need

4. Naming contract
   - card keys and field keys must be canonical and stable across context, summary, proposal metadata, review UI, and persistence

## Suggested Tiny Reference Doc

Yes, it is worth creating now.

Where it should live:
- `docs/orion/staged_collection_contract.md`

Why there:
- this pattern crosses frontend and backend
- it is no longer just a local workflow implementation detail
- it should not live buried under only frontend or only backend folders

Suggested sections:
1. Purpose
   - what a staged collection domain is
   - when to use this pattern

2. Public API Contract
   - `/context`
   - `/decide`
   - `/post-proposal`
   - `/apply`

3. Frontend Ownership
   - shell vs domain step controller vs cards vs review renderers

4. Backend Ownership
   - `page_context`, `decide`, `summary_state`, `post_proposal`, `proposal`, `apply`

5. Workflow Rules
   - active-card updates only
   - no persistence until apply
   - final review required
   - explicit continue after apply

6. Naming Rules
   - canonical card keys
   - canonical field keys
   - visible labels may differ, internal keys may not

7. Minimum Tests Required
   - one contract test for `/context`
   - one route/decision test
   - one staged multi-card refinement flow test
   - one apply test that verifies no pre-apply persistence

8. Known Non-Goals
   - no generic staging engine yet
   - no cross-domain abstraction until another domain proves it

This is worth creating now because `site_profile` is already close enough that the team will start copying its shape. The doc should land before copy-paste drift starts.

## Ordered Stabilization Plan

### Pass 1 — Must-fix confidence and semantics

1. Replace stale backend flow tests with current-contract tests.
   Files:
   - `backend/tests/api/orion/site_profile_summary_flow.py`
   Or replace it with new tests that hit:
   - `/context`
   - `/decide`
   - `/post-proposal`
   - `/apply`

2. Normalize canonical field naming.
   Pick `primary_work` internally and align:
   - `backend/app/schemas/orion/site_profile.py`
   - `backend/app/services/orion/site_profile/page_context.py`
   - `backend/app/services/orion/site_profile/post_proposal.py`
   - `backend/app/services/orion/site_profile/cards/site_type/summary.py`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`

3. Fix merge semantics for clear/remove operations.
   - Move merge ownership into `backend/app/services/orion/site_profile/summary_state.py`
   - Make explicit empty values actually clear prior draft values when the active card intentionally changed them

### Pass 2 — Tighten the reference contract

4. Make apply semantics explicit and consistent.
   - `frontend/src/features/orion/admin/assistant/assistantController.ts`
   Decide whether free-text confirmation at `proposal_ready` should apply.
   My recommendation: no. Keep final apply button explicit.

5. Make `/context` either real on the frontend or intentionally unused.
   - `frontend/src/features/orion/admin/api/siteProfile.ts`
   If this is the reference pattern, add the loader or document why not.

6. Clean `missing_fields` semantics.
   - machine keys only
   - active-card field names only

### Pass 3 — Finish boundary cleanup

7. Clean or remove stale frontend routing artifacts.
   - `frontend/src/features/orion/core/workflow/siteProfile/route.ts`
   - any route-only types in `frontend/src/features/orion/core/workflow/siteProfile/types.ts`

8. Expand `summary_state.py` so it actually owns staged summary state behavior.
   - compact
   - merge
   - missing field calculation
   - clear/remove semantics

9. Rename `_save_shape_for_parent()` to match the actual flow.
   - `backend/app/services/orion/site_profile/page_context.py`

### Pass 4 — UI trust and wording polish

10. Align visible labels and review wording.
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   - `frontend/src/features/siteProfile/admin/components/`

11. Clarify the post-apply CTA.
   - use `Continue to Step 02: Site Identity & Theme`

12. Decide whether the saved page is now:
   - a review/projection of applied staged state, or
   - a manual fallback editor
   Then label it accordingly.

### Pass 5 — Small reusability cleanup

13. Make final-review edit actions metadata-driven from card definitions.
   This is a good cleanup, not a prerequisite.

14. Add the tiny staged-collection contract doc.
   - `docs/orion/staged_collection_contract.md`

### Optional later

15. Revisit generic workflow state only after a second staged domain needs the same review-resume semantics.

## Direct Answers

### 1. Current reference quality
Yes, `site_profile` is structurally close enough to be the near-reference shape.

No, it is not fully safe to treat as the finished reference until:
- stale tests are replaced
- naming is normalized
- remove/clear semantics are fixed
- apply explicitness is clarified
- page/editor boundary mismatch is resolved

### 2. Remaining rough edges
Most important remaining rough edges:
- naming and label drift (`primary_work` vs `work`, `Profile type` vs `Site Type`, `Media` vs `Media Organization`)
- starter-pages refinement is still weak for list edits
- media refinement is still weakest for rename/remove distinctions
- final review wording is still slightly generic and uneven
- post-apply transition is split between explicit CTA and free-text shortcut
- saved page UI still feels like a parallel editor instead of the staged flow’s persisted reflection

### 3. File-boundary cleanup
Yes, a few files still carry the wrong responsibilities.
- `frontend/src/features/orion/core/workflow/siteProfile/route.ts` looks stale and should likely go
- `frontend/src/features/orion/admin/assistant/steps/siteProfileStep.ts` is not too large yet, but deserves a small helper extraction
- `backend/app/services/orion/site_profile/summary_state.py` is too thin and should either become the true state owner or be folded
- `backend/app/services/orion/site_profile/page_context.py` has a misnamed `_save_shape_for_parent()` helper

Helpful small frontend helper introduction:
- a tiny `siteProfile/actions.ts` or `siteProfile/stepHelpers.ts` for edit-action mapping and review-resume transitions

### 4. Backend boundary review
Backend boundaries are mostly clean between `decide`, `post_proposal`, `proposal`, and `apply`.

Remaining wrong-layer logic:
- summary merge and missing-field logic currently lives in `post_proposal.py` instead of `summary_state.py`
- apply is structurally final-write-only, but starter-page creation weakens that purity through side-effecting sub-operations

Small schema additions worth making:
- expose `field_catalog` in public `/context`
- normalize `missing_fields`
- optionally add small saved-card/review-edit support if future domains need it

### 5. Frontend workflow-state review
Current frontend workflow state is still barely enough, and that is okay.

Do not add much more yet.

Recommended now:
- remove unused `confirmed`
- keep `returnToFinalReview` for now
- maybe rename it later if another domain needs the same pattern

So: `returnToFinalReview` is not just a hack, but it is still a transitional-sounding field name.

### 6. Card-specific update semantics
Weakest cards for add/remove/rename/keep-too behavior:
1. `starter_pages`
2. `media`
3. `site_type` is strongest but still weak for clear/remove

Smallest next step:
- fix merge semantics so explicit empty string / empty list can actually clear prior draft values for the active card
- do not build a big diff engine yet

### 7. Saved page / preview / persisted-state alignment
Not fully aligned yet.

After apply, the system is close, but there are still mismatches between:
- assistant staged draft behavior
- proposal semantics
- final page/editor UI

Follow-up still needed before this pattern is trusted for reuse:
- resolve the page/editor role
- tighten apply transaction semantics
- document proposal vs persisted-field preservation clearly

### 8. Naming and labels
Visible awkward labels:
- `Brand Direction`
- `Profile type`
- `Continue to Step 02`
- inconsistent `Media` / `Media Organization`

Internal confusing names:
- `primary_work` vs `work`
- `_save_shape_for_parent()`
- mixed `missing_fields` semantics

Yes, profile-key/label derivation is worth a small cleanup now mainly because internal naming is drifting more than the derivation logic itself.

### 9. Reusability for future domains
Clearly reusable:
- staged endpoint family
- backend service role split
- frontend step-controller + card-definition structure
- final review with card-specific edit-back flow

Should remain domain-specific:
- proposal shaping
- review copy
- card contract details
- refinement heuristics

What should be explicitly documented:
- endpoint contract
- ownership boundaries
- no persistence before apply
- active-card-only edits
- final review and explicit continue rules
- naming/key consistency rules

### 10. Tiny reference doc
Yes, worth creating now.

Best location:
- `docs/orion/staged_collection_contract.md`

Sections:
- Purpose
- Public API Contract
- Frontend Ownership
- Backend Ownership
- Workflow Rules
- Naming Rules
- Minimum Tests Required
- Known Non-Goals

### 11. Ordered stabilization plan
Smallest safe sequence:
1. replace stale tests
2. normalize naming
3. fix merge/remove semantics
4. make apply explicitness consistent
5. clean `missing_fields` and `/context` usefulness
6. remove stale route artifacts
7. polish labels and post-apply wording
8. resolve whether the saved page is canonical review or manual fallback
9. add tiny reference doc

That is the lowest-risk, highest-value finishing sequence.
