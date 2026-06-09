# Orion Site Profile final audit

Scope audited:
- `backend/tests/api/orion/site_profile`
- `backend/app/services/orion`
- `frontend/src/features/orion`
- supporting saved-page overlay files under `frontend/src/features/siteProfile/admin`

Branch reviewed: `final-audit-site-profile`

Execution note:
- I verified the branch and audited current source on disk.
- I could not run pytest here because this shell does not have pytest installed (`python3 -m pytest` -> `No module named pytest`). Findings below are from code inspection and contract tracing.
- The requested `/workspace/repos/joycerobins` path does not exist in this environment; the repo is present at `/home/aaron/workspace/repos/joycerobins`, so this report was written there.

## A. Findings

### High

1. Backend summary merge still breaks the two-card `missing_fields` contract.
   Files:
   - `backend/app/services/orion/site_profile/summary_state.py:120-124`
   - `backend/app/services/orion/site_profile/summary_state.py:127-188`
   - `backend/app/services/orion/site_profile/page_context.py:20-37`

   Why this matters:
   - `page_context.py` now correctly documents `missing_fields` as `active card field names only`.
   - But `summary_state.py` still recomputes `missing_fields` globally and only ever returns `primary_work`.
   - That discards card-specific missing fields coming from `starter_pages`, even though Starter Pages is now a first-class card in the two-card flow.

   Impact:
   - Step 01 can still report the wrong completion state after Starter Pages updates.
   - This is a real backend contract mismatch, not a frontend-only issue.
   - It weakens the domain as a template because the documented contract and merged contract still diverge.

2. Starter Pages contract still routes media-related out-of-scope topics to `pages`, while the page-level router routes them to `media`.
   Files:
   - `backend/app/services/orion/site_profile/cards/starter_pages/contract.py:24-42`
   - `backend/app/services/orion/site_profile/cards/starter_pages/contract.py:97-100`
   - `backend/app/services/orion/site_profile/decide.py:154-180`

   Why this matters:
   - `starter_pages/contract.py` still declares:
     - `"media roles": "pages"`
     - `"media collections": "pages"`
     - `"collections": "pages"`
     - `"media": "pages"`
   - But `decide.py` routes the same concepts to the `media` domain.

   Impact:
   - The model-facing contract is still internally inconsistent.
   - Future domains copying this pattern could inherit conflicting card-level vs page-level routing behavior.
   - This is exactly the kind of “looks cleaned but still structurally off” issue that causes brittle assistant behavior later.

3. The fallback proposal path is still artist-portfolio-shaped, which can leak the wrong default structure into unrelated Step 01 proposals.
   Files:
   - `backend/app/services/orion/admin_home/steps/site_profile.py:5-10`
   - `backend/app/services/orion/admin_home/steps/site_profile.py:16-28`
   - `backend/app/services/orion/admin_home/steps/site_profile.py:31-42`
   - `backend/app/services/orion/site_profile/proposal.py:179-200`

   Why this matters:
   - Step 01 proposal fallback still depends on `default_artist_portfolio_profile()` and `DEFAULT_SITE_PROFILE_PAGE_TITLES = ["Home", "Gallery", "About"]`.
   - If `suggested_default_pages` is empty, the proposal falls back to those defaults.
   - That means a sparse or disabled-model Step 01 proposal can still inherit a gallery-oriented launch structure even for non-gallery businesses.

   Impact:
   - This is no longer a media-ownership bug, but it is still a domain-template bug.
   - The fallback should be neutral Step 01 scaffolding, not artist-profile-specific scaffolding.

### Medium

4. Final proposal review still hides part of what Step 01 will persist.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts:101-123`
   - `backend/app/services/orion/site_profile/proposal.py:185-209`
   - `backend/app/services/orion/site_profile/apply.py:22-36`

   Why this matters:
   - The proposal review card only shows the final page titles.
   - But apply persists more than that:
     - `profile_key`
     - `enabled_templates`
     - `agent_notes`
     - `metadata`
   - Those fields are present in the backend contract and materially affect the saved Site Profile.

   Impact:
   - The admin cannot review the full Step 01 apply payload before saving.
   - This is a review-surface mismatch, not a schema mismatch.
   - For a reference implementation, the assistant review should expose all meaningful saved fields or intentionally justify why some are hidden.

5. `deferred_to_site_config` is still carried as a canonical summary/schema field even though the Step 01 flow no longer really behaves like a deferred-substep collector.
   Files:
   - `backend/app/schemas/orion/site_profile.py:11-19`
   - `backend/app/schemas/orion/site_profile.py:26-39`
   - `frontend/src/features/orion/core/workflow/siteProfile/types.ts:1-15`
   - `frontend/src/features/orion/core/workflow/siteProfile/merge.ts:44-47`
   - `backend/app/services/orion/site_profile/proposal.py:202-209`

   Why this matters:
   - The field is now much cleaner than the old media/tone leftovers, but it still behaves more like cross-step bookkeeping than genuine Site Profile content.
   - It is copied through frontend types, backend summary schema, and proposal metadata even though the current two-card flow does not actively collect it.

   Impact:
   - Not an immediate bug.
   - But it is still a historical-looking field that should either be standardized as explicit cross-step metadata or pruned from the primary summary shape before other domains copy this pattern.

6. Tests improved in the right direction, but they still do not protect the remaining contract gaps.
   Files:
   - `backend/tests/api/orion/site_profile/test_apply_preserves_media_fields.py:11-80`
   - `backend/tests/api/orion/site_profile/test_summary_state_merge.py:7-51`
   - `backend/tests/api/orion/site_profile/orion_site_profile_contract.py:31-58`

   What improved:
   - There is now a good regression test proving apply preserves existing `media_vocabulary` and `setup_questions`.

   What is still missing:
   - No test catches the `missing_fields` merge bug for `starter_pages`.
   - No test covers the inconsistent media out-of-scope routing between `starter_pages/contract.py` and `decide.py`.
   - No test checks that fallback proposal defaults stay neutral instead of inheriting `artist_portfolio` structure.

   Impact:
   - The safety net is better than before, but still incomplete for template-grade reuse.

### Low

7. Frontend overlay behavior looks strong overall, but final apply still resolves by reload rather than explicit staged-to-saved reconciliation.
   Files:
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts:67-120`
   - `frontend/src/features/orion/core/storage.ts:17-38`

   What looks good:
   - Same-tab live updates are handled with `ORION_STATE_CHANGED_EVENT`.
   - Cross-tab/focus refresh is covered with `storage` and `focus` listeners.
   - DOM hooks use stable `data-site-profile-*` selectors rather than brittle text selectors.

   Remaining weakness:
   - The pattern still depends on page reload / page fetch lifecycle to settle into truly saved state after apply, rather than explicitly reconciling persisted state in-place.

   Impact:
   - Not a blocker.
   - Still a slightly ad hoc edge for something intended to become the canonical pattern.

8. A few old label/type fields remain as dead surface area from the older richer review UI.
   Files:
   - `frontend/src/features/orion/admin/assistant/labels.ts:31-35`
   - `frontend/src/features/orion/admin/assistant/labels.ts:50-55`
   - `frontend/src/features/orion/core/types.ts:87-91`
   - `frontend/src/features/orion/core/types.ts:106-111`

   Evidence:
   - `summaryWebsiteSection`, `summaryStructureSection`, `summaryLaterSection`, `proposalProfileKey`, `proposalTemplates`, and `proposalNotes` still exist in the label/type surface.
   - Search evidence shows these names only in `labels.ts` and `core/types.ts`, not in the current Site Profile workflow rendering.

   Impact:
   - Low runtime risk.
   - But it is avoidable contract noise in a workflow that is supposed to be the clean template for later domains.

9. A couple of user-facing action labels are still hardcoded in the Site Profile message builder instead of coming from shared labels.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts:44-48`
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts:57-61`

   Why this matters:
   - `Edit Site Type`, `Edit Starter Pages`, and `Continue to Site Identity & Theme` are still inline strings.
   - The rest of the assistant surface is moving toward centralized labels.

   Impact:
   - Low severity.
   - But it is a small sign that the domain pattern is not fully standardized yet for reuse/localization.

10. Repo noise still exists under the Site Profile test folder.
    Files:
    - `backend/tests/api/orion/site_profile/__pycache__/...`

    Why this matters:
    - `__pycache__` artifacts are still present under the audited test directory.

    Impact:
    - Low runtime risk.
    - But it is cleanup debt in a folder being used as the reference test suite for this domain.

## What is already strong and should be copied

1. The obvious Step 01 cleanup landed correctly in the main workflow surface.
   Evidence:
   - `frontend/src/features/orion/admin/assistant/pageContext.ts:30-39` now frames Step 01 as exactly two things.
   - Searches in the Orion frontend target folder no longer show Site Profile-specific `edit_site_profile_media`, `suggested_media_roles`, `suggested_collections`, or `tone` leftovers.
   - `backend/app/schemas/orion/site_profile.py:26-39` and `:78-88` now reflect the real two-card Step 01 summary/proposal shape much more cleanly.
   - `backend/app/services/orion/site_profile/apply.py:22-36` now preserves `media_vocabulary` and `setup_questions` from the current saved profile instead of overwriting them.

2. The two-card registry pattern is now clear and reusable.
   Evidence:
   - `frontend/src/features/orion/core/workflow/siteProfile/cards/index.ts`
   - `backend/app/services/orion/site_profile/cards/registry.py:19-32`
   - `backend/app/services/orion/site_profile/page_context.py:170-179`

   Why it is strong:
   - The page clearly models `site_type` and `starter_pages` as the only Site Profile cards.
   - Card contracts and summary engines are separated cleanly enough to reuse in future domains.

3. The saved-page staged overlay pattern is good and worth standardizing.
   Evidence:
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts:67-120`
   - `frontend/src/features/orion/core/workflow/siteProfile/displayState.ts:42-70`
   - `frontend/src/features/orion/core/storage.ts:35-38`

   Why it is strong:
   - Staged state updates live without DB persistence.
   - Same-tab, cross-tab, and focus refresh cases are all handled.
   - The DOM contract uses stable data attributes instead of brittle query text.

## What still feels too ad hoc before cloning this approach

1. Contract docs and merge behavior are not fully aligned yet (`missing_fields`).
2. Neutral fallback behavior is not standardized yet; it still depends on artist-profile defaults.
3. Review surfaces are still slimmer than the actual apply payload.
4. Some frontend label/type surface still reflects an older review composition.
5. Card-level out-of-scope routing vocabulary is not yet fully normalized against page-level routing.

## B. Template readiness

mostly ready with cleanup

Reason:
- The major cleanup goals from the latest branch are genuinely in place: media ownership is removed from Step 01 apply, frontend no longer carries the old media-card action path, and schema/types are much cleaner.
- What remains is no longer “the whole flow is wrong,” but there are still a few structural mismatches that should be fixed before calling this the copyable reference implementation:
  - `missing_fields` merge semantics
  - inconsistent media out-of-scope routing in Starter Pages
  - artist-portfolio fallback defaults
  - incomplete proposal review visibility

## C. Follow-up cleanup checklist before using this as the model

1. Fix `missing_fields` at the backend merge layer.
   - Make `merge_site_profile_summary()` preserve active-card missing fields instead of recomputing only `primary_work`.
   - Add a test for Starter Pages missing-fields preservation.

2. Normalize media out-of-scope routing.
   - Update `starter_pages/contract.py` so media-related out-of-scope targets align with `decide.py`.
   - Decide on one canonical target domain for media concepts and keep it consistent across card contracts and page-level router logic.

3. Replace artist-specific fallback defaults with neutral Step 01 defaults.
   - Remove `artist_portfolio`-shaped fallback behavior from generic Step 01 proposal generation.
   - Add a regression test for sparse/empty Starter Pages summaries.

4. Expand the final proposal review surface.
   - Show at least `profile_key`, enabled templates, and any other meaningful fields that will actually be saved.
   - Make the review card a faithful preview of Step 01 apply behavior.

5. Decide whether `deferred_to_site_config` belongs in the canonical Site Profile summary schema.
   - If yes, document it as cross-step metadata.
   - If no, remove it before other domains copy the pattern.

6. Remove dead label/type surface and hardcoded action strings.
   - Prune unused Site Profile labels/types.
   - Move the remaining hardcoded action text into shared labels.

7. Clean the reference test folder.
   - Remove `__pycache__` artifacts.
   - Keep the audit/test folder minimal and intentional if this domain is the example other domains will follow.
