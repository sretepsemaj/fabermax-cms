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
- `e81dc2c` `refactor: align Site Profile defaults and staged preview behavior`
- `3056bc2` `refactor: polish Orion site profile reference flow`

Execution note:
- I verified the branch and inspected the current code at HEAD after `3056bc2`.
- I ran a focused Python compile check on the touched backend files successfully.
- I could not run the frontend build here because the frontend toolchain is incomplete in this shell (`npm run build` -> `astro: not found`).
- The requested `/workspace/repos/joycerobins` path does not exist in this environment; the repo checkout is at `/home/aaron/workspace/repos/joycerobins`, so the report is written there.

## A. Findings

### Low-Medium

1. Frontend verification coverage is still the main remaining gap.
   Evidence:
   - No frontend test files were found covering `frontend/src/features/orion/core/workflow/siteProfile/*` review/display/message behavior.
   - The latest cleanup tightened backend/default-side protection, including:
     - `backend/tests/api/orion/site_profile/test_summary_state_merge.py`
     - `backend/tests/api/orion/site_profile/test_apply_preserves_media_fields.py`
     - `backend/tests/api/orion/site_profile/test_site_profile_defaults.py`
   - But the saved-page overlay and assistant review rendering still have no equivalent frontend guardrails.

   Most important uncovered paths:
   - staged saved-page overlay when starter pages/templates are cleared
   - proposal review rendering for profile key/templates/agent notes
   - neutral default display on the saved Site Profile page
   - legacy-row compatibility behavior mapping `artist_portfolio` to the neutral `General Website` display

   Why this matters:
   - The biggest correctness risks that remain are now regression risks, not obvious active contract mismatches.
   - Another Orion domain copying this pattern would still need to rely on manual QA for the saved-page overlay and review presentation layer.

2. A few legacy compatibility branches remain intentionally in place and should be treated as compatibility shims, not the pattern to copy for new domains.
   Files:
   - `frontend/src/features/siteProfile/admin/components/SiteProfileTypeSection.astro`
   - `frontend/src/features/siteProfile/admin/controllers/displayController.ts`
   - `frontend/src/pages/admin/index.astro`
   - `frontend/src/pages/admin/action/site-profile/save.ts`

   What remains:
   - These files still recognize `artist_portfolio` alongside `general_website` so older persisted rows render cleanly.
   - That is reasonable for backward compatibility, but it is still legacy-shim logic.

   Why this matters:
   - It is not a live structural bug in the Orion Site Profile domain anymore.
   - But if another Orion domain copies these compatibility branches as-is, it will inherit migration baggage that should stay specific to Site Profile history.

## What now looks strong and worth copying

1. The Orion Site Profile assistant flow now cleanly models a real two-card Step 01.
   - `site_type`
   - `starter_pages`

2. Backend merge semantics now preserve active-card ownership while still allowing explicit clearing.
   - `backend/app/services/orion/site_profile/summary_state.py`
   - `backend/tests/api/orion/site_profile/test_summary_state_merge.py`

3. Proposal/apply ownership boundaries are now clean.
   - Step 01 proposal/apply no longer owns or overwrites `media_vocabulary` or `setup_questions`.
   - `backend/app/services/orion/site_profile/apply.py`
   - `backend/tests/api/orion/site_profile/test_apply_preserves_media_fields.py`

4. Neutral default identity is now aligned through the generic Site Profile stack.
   - `backend/app/models/site_profile.py`
   - `backend/app/services/site_profile/_defaults.py`
   - `backend/app/services/site_profile/commands.py`
   - `frontend/src/features/siteProfile/admin/*`

5. The saved-page staged overlay now matches backend fallback intent much better for cleared starter pages/templates.
   - `frontend/src/features/orion/core/workflow/siteProfile/displayView.ts`

6. The Site Profile review/message surface is now mostly label-driven instead of split across ad hoc hardcoded strings.
   - `frontend/src/features/orion/core/workflow/siteProfile/messages.ts`
   - `frontend/src/features/orion/core/workflow/siteProfile/review.ts`
   - `frontend/src/features/orion/admin/assistant/labels.ts`

## B. Template readiness assessment

ready

Reason:
- The real correctness mismatches previously blocking this domain as a reference implementation are now addressed.
- What remains is mostly about regression protection and deliberate backward-compatibility handling, not unresolved frontend/backend contract drift.
- I would treat this as fit to use as the reference Orion domain, with the caveat that new domains should copy the cleaned contract and structure, not the Site Profile-specific legacy compatibility shims.

## C. Final checklist before merge

1. Add frontend coverage for the remaining high-value UI contract paths.
   - staged saved-page overlay with cleared starter pages/templates
   - proposal review rendering for profile key/templates/agent notes
   - neutral default saved-page rendering

2. Document the remaining `artist_portfolio` handling as backward compatibility only.
   - Make it explicit that new Orion domains should not copy those legacy dual-key branches.

3. Run the real frontend build/verification in a fully provisioned environment.
   - This shell could not run `astro build`, so that final toolchain-level verification still needs to happen elsewhere.
