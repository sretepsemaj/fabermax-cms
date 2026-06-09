# Orion Site Profile re-audit at current HEAD

Scope audited:
- `backend/tests/api/orion`
- `backend/app/services/orion`
- `frontend/src/features/orion`
- `frontend/src/features/siteProfile/admin`

Branch reviewed: `final-audit-site-profile`

Commits checked closely:
- `6ea0e49` `refactor: finalize Orion site profile contract cleanup`
- `f015e71` `refactor: harden Orion site profile step boundaries`
- `cc6b6f8` `refactor: finalize Orion site profile review contract`

Execution note:
- I verified the branch and inspected the current code at HEAD after `cc6b6f8`.
- I could not run pytest here because this shell does not have pytest installed (`python3 -m pytest` -> `No module named pytest`).
- The requested `/workspace/repos/joycerobins` path does not exist in this environment; the repo checkout is at `/home/aaron/workspace/repos/joycerobins`, so the report is written there.

## A. Findings

### Medium-High

1. The assistant flow is now mostly neutral, but the saved-page/manual Site Profile layer still encodes `artist_portfolio` as the canonical default, which drifts from the cleaned Orion Step 01 contract.
   Files:
   - `backend/app/schemas/site_profile.py:32-36`
   - `backend/app/services/site_profile/_defaults.py:8-18, 25-42`
   - `backend/app/services/site_profile/commands.py:12-18, 37-69, 82-85`
   - `frontend/src/features/siteProfile/core/normalize.ts:51-56`
   - `frontend/src/features/siteProfile/admin/components/SiteProfileTypeSection.astro:13-18, 39-48`
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts:20-22, 60-65, 93-104`
   - `frontend/src/features/orion/core/workflow/siteProfile/displayView.ts:31-36, 116-133`

   What is still wrong:
   - Orion Step 01 proposal/schema now defaults to `general_website` / `General Website`.
   - But the generic saved Site Profile stack still defaults to `artist_portfolio` / `Artist Portfolio`.
   - The saved admin page then relabels `artist_portfolio` as “General Website”, instead of using a genuinely aligned neutral key.
   - The manual select still posts `value="artist_portfolio"` for that “General Website” option.

   Why this matters:
   - End to end, the candidate reference implementation still has two different baseline identities for the same concept.
   - On a fresh row or any manual-save path, the system can still persist the legacy artist-portfolio key even though the assistant/reference flow now treats the neutral default as `general_website`.
   - This is the biggest remaining template-readiness problem because it leaves the saved-page/manual layer teaching a different contract than the assistant layer.

2. The staged summary overlay on the saved Site Profile page still does not match backend proposal/apply behavior when starter pages or templates are cleared.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/displayView.ts:136-145, 173-190`
   - `backend/app/services/orion/site_profile/proposal.py:179-209`
   - `backend/tests/api/orion/site_profile/test_summary_state_merge.py:141-178`

   What is still wrong:
   - After `cc6b6f8`, backend merge now correctly allows clearing `suggested_default_pages`, `suggested_templates`, and `missing_fields`.
   - But `siteProfileDisplayFromSummary()` still treats empty summary lists as a signal to fall back to saved values:
     - empty `suggested_default_pages` -> reuse `saved.default_pages`
     - empty `suggested_templates` -> reuse `base.enabled_templates`
   - Backend proposal generation does something different:
     - empty starter pages -> use neutral default titles (`Home`, `About`, `Contact`)
     - empty templates -> sanitize to the Step 01 default template set

   Why this matters:
   - The saved-page staged overlay can show the old saved starter pages while the eventual proposal/apply will generate a different neutral default set.
   - That is a real staged-vs-final behavior mismatch in the exact admin page the user called out as important.
   - It also means the newly fixed backend “clear” semantics are not truthfully reflected by the frontend overlay.

### Medium

3. The Site Profile review contract is much better after `cc6b6f8`, but the review/message surface is still partly ad hoc and not yet a clean pattern to copy into the next domain.
   Files:
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts:36-45, 60-67, 111-143`
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts:45-47, 57-60`
   - `frontend/src/features/orion/admin/assistant/labels.ts:31-54`

   What is still off:
   - `cc6b6f8` correctly added proposal review rows for profile key, templates, and optional agent notes.
   - But review titles/row labels like `Site Setup`, `Pages`, `Navigation pages`, `Edit Site Type`, `Edit Starter Pages`, and `Continue to Site Identity & Theme` are still hardcoded in workflow files instead of coming through the shared label contract.

   Why this matters:
   - This is no longer a correctness bug, but it is still a template-quality issue.
   - Another Orion domain copying this pattern would still inherit a split between “label-driven workflow UI” and “hardcoded domain strings embedded in review/message builders”.
   - That makes localization, copy cleanup, and cross-domain standardization more fragile than the rest of the cleaned contract.

### Low-Medium

4. Frontend protection around the newest review/display behavior is still effectively absent.
   Evidence:
   - No frontend test files were found for `frontend/src/features/orion/core/workflow/siteProfile/*` review/display/message behavior.
   - The latest fixes are covered on the backend merge side (`backend/tests/api/orion/site_profile/test_summary_state_merge.py`) but not on the frontend saved-page/review rendering side.

   Most important uncovered paths:
   - saved-page overlay after clearing starter pages/templates
   - neutral default display for an empty/unsaved Site Profile state
   - proposal review rendering for profile key/templates/agent notes
   - manual saved-page select behavior around the `artist_portfolio` vs `general_website` split

   Why this matters:
   - The highest remaining risk is now frontend drift, not backend card extraction.
   - The current test suite would not catch a regression where the saved page previews one contract while proposal/apply uses another.

## What now looks strong and worth copying

1. The core Orion Site Profile assistant flow is now genuinely a two-card Step 01.
   - `site_type`
   - `starter_pages`

2. Backend merge semantics now preserve active-card ownership properly and allow explicit clearing.
   - `backend/app/services/orion/site_profile/summary_state.py`
   - `backend/tests/api/orion/site_profile/test_summary_state_merge.py`

3. Proposal/apply no longer own media vocabulary or setup questions.
   - `backend/app/services/orion/site_profile/apply.py`
   - `backend/tests/api/orion/site_profile/test_apply_preserves_media_fields.py`

4. The proposal review contract is materially improved after `cc6b6f8`.
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`

5. Same-tab staged overlay wiring is still solid.
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts`
   - `frontend/src/features/orion/core/storage.ts`

## B. Template readiness assessment

mostly ready with cleanup

Reason:
- The assistant/domain contract itself is now in good shape.
- The remaining blockers are concentrated in the saved-page/manual layer and frontend display drift, not the main backend Step 01 card flow.
- I would not call it fully “ready” until the neutral default identity is consistent across assistant, saved page, generic site-profile schema/defaults, and staged overlay fallback behavior.

## C. Final checklist before merge

1. Unify the neutral default identity across the whole Site Profile stack.
   - Replace lingering `artist_portfolio` / `Artist Portfolio` defaults in the saved-page/manual/generic site-profile layer where Orion now expects `general_website` / `General Website`.
   - Make sure the manual saved-profile select does not post a legacy key for the neutral default option.

2. Make staged summary overlay fallback match backend proposal behavior.
   - When starter pages/templates are intentionally empty, do not silently fall back to the old saved values if the backend proposal would instead generate neutral Step 01 defaults.

3. Finish standardizing Site Profile review/message strings through shared labels.
   - Remove the last hardcoded review/action strings from `review.ts` and `messages.ts`.

4. Add frontend coverage for the remaining risky paths.
   - cleared starter-pages summary overlay
   - neutral default saved-page rendering
   - proposal review rows added in `cc6b6f8`
   - manual saved-profile option behavior
