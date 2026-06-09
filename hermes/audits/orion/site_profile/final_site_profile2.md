# Orion Site Profile re-audit after latest cleanup

Scope audited:
- `backend/tests/api/orion`
- `backend/app/services/orion`
- `frontend/src/features/orion`
- `frontend/src/features/siteProfile/admin`

Branch reviewed: `final-audit-site-profile`

Commits checked closely:
- `6ea0e49` `refactor: finalize Orion site profile contract cleanup`
- `f015e71` `refactor: harden Orion site profile step boundaries`

Execution note:
- I verified the branch and inspected the current code after those commits.
- I could not run pytest here because this shell does not have pytest installed (`python3 -m pytest` -> `No module named pytest`).
- The requested `/workspace/repos/joycerobins` path does not exist in this environment; the repo checkout is at `/home/aaron/workspace/repos/joycerobins`, so the report is written there.

## A. Findings

### High

1. Summary merge still conflates “field omitted” with “field intentionally cleared”, so stale Step 01 values can survive card edits.
   Files:
   - `backend/app/services/orion/site_profile/summary_state.py:73-117`
   - `backend/app/services/orion/site_profile/summary_state.py:120-128`
   - `backend/tests/api/orion/site_profile/test_summary_state_merge.py:7-91`

   What is still wrong:
   - `_merge_text_field()` preserves the previous value whenever the next value is blank.
   - `_merge_list_field()` preserves the previous list whenever the next list is empty.
   - `_merge_missing_fields()` preserves the previous `missing_fields` whenever the next list is empty.

   Why this matters:
   - After the latest cleanup, the frontend now trusts backend `missing_fields`, so this backend merge behavior is the source of truth.
   - If an admin intentionally clears an optional field like `audience`, or removes all starter pages/templates during an edit, the merge layer cannot represent that clear; it silently keeps the old value.
   - If a card becomes complete and returns `missing_fields=[]`, the previous stale `missing_fields` can survive.

   Why the current tests do not catch it:
   - The new tests cover preservation of prior values and preservation of non-empty active-card `missing_fields`.
   - They do not cover explicit clearing of text fields, list fields, or clearing `missing_fields` back to `[]`.

2. The canonical proposal schema still advertises old artist-portfolio defaults even though proposal generation was cleaned to neutral Step 01 defaults.
   Files:
   - `backend/app/schemas/orion/site_profile.py:78-82`
   - `backend/app/services/orion/admin_home/steps/site_profile.py:13-18`
   - `backend/app/services/orion/site_profile/proposal.py:179-189`

   What is still wrong:
   - `OrionSiteProfileProposal` still defaults to:
     - `profile_key = "artist_portfolio"`
     - `label = "Artist Portfolio"`
   - But the actual Step 01 fallback path now correctly uses neutral defaults from `get_site_profile_default_profile_context()`:
     - `profile_key = "general_website"`
     - `label = "General Website"`

   Why this matters:
   - The code now has two competing “default truths” for the same proposal type.
   - That is a real contract cleanliness problem for any future domain copying this pattern.
   - Any fallback/default construction path that instantiates the schema directly can still reintroduce the old artist-specific assumptions.

### Medium

3. The final proposal review still does not match the actual persisted apply payload closely enough for a template domain.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts:101-123`
   - `backend/app/services/orion/site_profile/apply.py:22-36`
   - `backend/app/services/orion/site_profile/proposal.py:185-209`

   What is still wrong:
   - The final proposal review only shows starter page titles.
   - But apply persists more than that, including:
     - `profile_key`
     - `enabled_templates`
     - `agent_notes`
     - `metadata`

   Why this matters:
   - The Step 01 confirmation surface is still not a faithful preview of what “Save site profile” will write.
   - That is acceptable for an internal prototype, but weak for a reference implementation other Orion domains are meant to copy.

4. Some dead Site Profile label/type surface still remains from the older richer review composition.
   Files:
   - `frontend/src/features/orion/admin/assistant/labels.ts:31-35`
   - `frontend/src/features/orion/admin/assistant/labels.ts:50-55`
   - `frontend/src/features/orion/core/types.ts:87-112`
   - usage search shows these names only in label/type declarations, not in the current Site Profile renderer

   Still leftover:
   - `summaryWebsiteSection`
   - `summaryStructureSection`
   - `summaryLaterSection`
   - `summaryProfileKey`
   - `proposalProfileKey`
   - `proposalTemplates`
   - `proposalNotes`

   Why this matters:
   - This is no longer a runtime bug, but it is still misleading surface area in the exact domain being positioned as the example to copy.
   - It makes the pattern look more complicated and more stateful than the current implementation really is.

5. A few Site Profile action labels are still hardcoded instead of coming from the shared label system.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts:45-47`
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts:57-60`

   Still hardcoded:
   - `Edit Site Type`
   - `Edit Starter Pages`
   - `Continue to Site Identity & Theme`

   Why this matters:
   - This is a smaller issue, but it still means the template is not fully standardized around one label/localization pattern.
   - If another domain copies this flow, it will likely repeat the same ad hoc exceptions.

### Low

6. The staged overlay pattern remains strong, but final apply still resolves by full page reload rather than explicit in-app reconciliation.
   Files:
   - `frontend/src/features/orion/admin/assistant/domainRegistry.ts:57-59`
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts:71-120`
   - `frontend/src/features/orion/core/storage.ts:35-38`

   What is good:
   - Same-tab live overlay updates are in place.
   - Cross-tab and focus refresh are covered.
   - Saved-page DOM hooks are stable `data-*` selectors, not brittle text selectors.

   Remaining weakness:
   - The final apply path still uses `window.location.reload()`.

   Why this matters:
   - Not a correctness blocker.
   - But it is still slightly more ad hoc than the otherwise clean staged overlay pattern.

## Strong patterns that now look good enough to copy

1. Step 01 is genuinely modeled as a two-card flow.
   Evidence:
   - `frontend/src/features/orion/admin/assistant/pageContext.ts:30-39`
   - `backend/app/services/orion/site_profile/page_context.py`
   - `backend/app/services/orion/site_profile/cards/registry.py`

2. Media ownership is now correctly outside Site Profile apply.
   Evidence:
   - `backend/app/services/orion/site_profile/apply.py:29-34`
   - `backend/tests/api/orion/site_profile/test_apply_preserves_media_fields.py`

3. Frontend no longer recomputes `missing_fields`.
   Evidence:
   - `frontend/src/features/orion/core/workflow/siteProfile/merge.ts:4-7`

4. Neutral Step 01 fallback defaults are in place in the actual proposal generation path.
   Evidence:
   - `backend/app/services/orion/admin_home/steps/site_profile.py:13-18`
   - `backend/tests/api/orion/site_profile/test_profile_key_derivation.py:25-38`

5. Saved-page staged overlay architecture is solid.
   Evidence:
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/displayState.ts`
   - `frontend/src/features/orion/core/storage.ts`

## Test and verification gaps that still matter

1. Add merge tests for explicit clearing semantics.
   Missing coverage:
   - clearing `audience` or another optional Site Type field
   - clearing `suggested_default_pages` / `suggested_templates`
   - clearing `missing_fields` back to `[]`

2. Add a proposal contract regression test for schema defaults.
   Why:
   - The actual fallback path is neutral now, but the proposal schema defaults still point to `artist_portfolio`.

3. Add a UI or contract-level check that the proposal review card exposes all materially persisted Site Profile fields.
   Why:
   - Current review/apply mismatch is easy to regress because there is no protection around it.

## B. Template readiness assessment

mostly ready with cleanup

Reason:
- The big architectural cleanup goals are now substantially achieved.
- The remaining problems are narrower than before, but they are still meaningful for a domain intended to be copied as the canonical reference:
  - merge semantics still preserve stale values when a card is trying to clear them
  - schema defaults still conflict with the cleaned neutral fallback behavior
  - final proposal review still underspecifies what apply actually persists

## C. Final checklist before merge

1. Fix merge semantics so explicit clears are representable.
   - Distinguish omitted vs intentionally empty values for text, list, and `missing_fields`.
   - Add tests for clearing fields, not just preserving them.

2. Align the proposal schema defaults with the new neutral Step 01 defaults.
   - Remove lingering `artist_portfolio` / `Artist Portfolio` defaults from `OrionSiteProfileProposal`.

3. Make the final proposal review card match persisted behavior more closely.
   - At minimum show `profile_key` and enabled templates.
   - Decide whether `agent_notes` / metadata should also be visible or intentionally hidden.

4. Prune the remaining dead Site Profile labels/types and move the last hardcoded action labels into shared labels.

5. Keep the current staged overlay architecture and two-card boundary model as the pattern to copy forward.
