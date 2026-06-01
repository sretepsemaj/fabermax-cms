# Orion Site Settings service cleanup audit

## Executive summary

The Orion Step 02 backend is currently running in a hybrid state:

- The active frontend flow is card-based at the interaction level.
- The backend still exposes and partly depends on the older whole-step summary/proposal/patch/apply surface.
- The card flow is real and in production use for `branding`, `typography`, and `theme`, but it is layered on top of older Step 02 summary fields instead of replacing them.
- `_catalog.py`, `page_context.py`, `decide.py`, `summary.py`, `proposal.py`, `patch.py`, and `capabilities.py` all still participate in the current runtime, but several of them now exist mainly to support compatibility, fallback behavior, or post-apply patching rather than the new per-card contract.

Bottom line:

- Do not delete the top-level service endpoints yet.
- The safest near-term cleanup is to narrow responsibilities, remove clearly dead whole-step logic only after call sites are migrated, and make card contracts the source of truth for card-owned fields.
- Keep the old whole-step objects until at least one more card/domain proves the pattern and Step 02 no longer needs whole-step proposal/patch compatibility.

## Current file map

### Backend active surface

`backend/app/services/orion/site/`

- `__init__.py`
  - Re-exports the public service API used by the endpoint layer.
- `summary.py`
  - Dual-purpose summarizer.
  - If `card_key` is present, dispatches to card summarizers.
  - If `card_key` is absent, runs the old whole-step summary flow.
- `decide.py`
  - Dual-purpose decision router.
  - If `card_key` is present, runs card decision classification.
  - If `card_key` is absent, runs the old whole-step decide flow.
- `proposal.py`
  - Converts whole-step summary fields into persisted `SiteSettings` proposal data.
- `patch.py`
  - Builds a whole-step patch proposal for already-applied settings.
- `apply.py`
  - Applies an `OrionSiteProposal` into canonical site settings persistence.
- `capabilities.py`
  - Returns old Step 02 summary/proposal capabilities envelope.
- `_catalog.py`
  - Old whole-step field catalog and summary shape source.
- `page_context.py`
  - Page-level card sequencing/context prompt helper used by card summaries and card decisions.

### Backend card layer

`backend/app/services/orion/site/cards/`

- `registry.py`
  - Manual router for card contract lookup, fallback answers, and summary dispatch.
- `branding/contract.py`
- `branding/summary.py`
- `typography/contract.py`
- `typography/summary.py`
- `theme/contract.py`
- `theme/summary.py`
- package `__init__.py` files

This is the actual new card-based backend implementation.

### Backend API surface

`backend/app/api/endpoints/orion/site.py`

Still exposes all six routes:

- `GET /orion/v1/site/capabilities`
- `POST /orion/v1/site/decide`
- `POST /orion/v1/site/summary`
- `POST /orion/v1/site/proposal`
- `POST /orion/v1/site/patch`
- `POST /orion/v1/site/apply`

### Frontend active surface

- `frontend/src/features/orion/admin/api/siteSettings.ts`
  - Active Orion API wrapper.
- `frontend/src/features/orion/admin/assistant/steps/siteSettingsStep.ts`
  - Active Step 02 workflow controller.
- `frontend/src/features/orion/admin/assistant/cards/siteSettings/*`
  - Frontend card registry and card-specific summary-to-patch helpers.
- `frontend/src/features/orion/core/workflow/siteSettings/*`
  - Shared Orion Step 02 types, merge logic, messages, review helpers.

## Active call graph

### Actual Step 02 path used today

1. `assistantController.ts`
   - routes `domain === 'site'` to `siteSettingsStep.handleSubmit(...)`
2. `siteSettingsStep.ts`
   - always resolves an active card via frontend card registry
   - calls `decideSiteRoute(..., { cardKey, currentCardDraft, savedCardValues })`
3. `frontend/admin/api/siteSettings.ts`
   - calls `POST /orion/v1/site/decide`
4. `backend/app/api/endpoints/orion/site.py`
   - calls `decide_site_route(...)`
5. `backend/app/services/orion/site/decide.py`
   - card branch runs when `card_key` is present
   - uses `page_context.py` + `cards/registry.py` + card contract metadata
6. if decision says draft should change:
   - frontend calls `summarizeSiteContext(..., { cardKey, currentCardDraft })`
7. backend `summary.py`
   - card branch runs when `card_key` is present
   - dispatches to `cards/<card>/summary.py`
8. card summary returns an `OrionSiteSummary` envelope with `model_input.card_key` and `model_input.card_summary`
9. frontend merges that into workflow summary state
10. on confirmation/save:
   - if not yet applied, frontend eventually calls `/proposal` then `/apply`
   - if already applied, frontend calls `/patch` and then patches persisted settings via `patchAdminSite(...)`

### Important current hybrid behavior

Even though the conversation flow is card-based, the save/apply path is not fully card-native:

- Pre-apply flow still uses `proposal.py` to convert a whole `OrionSiteSummary` into persisted `SiteSettings`.
- Post-apply edits still use `patch.py`, which reads/writes old whole-step summary fields.
- The frontend card layer extracts card drafts from `summary.model_input.card_summary`, but the top-level `OrionSiteSummary` shape still carries old whole-step fields such as `site_name`, `short_description`, `style_words`, `color_preferences`, `font_preference`, `corner_style`, `seo_*`.

### Files actively used today

Actively used in runtime:

- `backend/app/services/orion/site/__init__.py`
- `backend/app/services/orion/site/summary.py`
- `backend/app/services/orion/site/decide.py`
- `backend/app/services/orion/site/proposal.py`
- `backend/app/services/orion/site/patch.py`
- `backend/app/services/orion/site/apply.py`
- `backend/app/services/orion/site/capabilities.py`
- `backend/app/services/orion/site/_catalog.py`
- `backend/app/services/orion/site/page_context.py`
- `backend/app/services/orion/site/cards/registry.py`
- all three card `contract.py`
- all three card `summary.py`

Files used mostly through compatibility/public surface rather than card-core logic:

- `proposal.py`
- `patch.py`
- `capabilities.py`
- whole-step branches inside `summary.py` and `decide.py`
- most of `_catalog.py`

## Keep / remove / refactor table

| File | Current role | Status recommendation | Why |
|---|---|---|---|
| `__init__.py` | public exports used by endpoint layer | Keep | Thin, harmless API surface |
| `summary.py` | card dispatch + old whole-step summarizer | Refactor, then shrink | Card dispatch is active; whole-step summarizer is legacy compatibility |
| `decide.py` | card decision router + old whole-step decision router | Refactor, then shrink | Card branch is active; no-card branch is old flow |
| `proposal.py` | whole-step summary -> persisted settings | Keep for now, plan replacement | Still used by `/proposal` before apply |
| `patch.py` | whole-step patch planner after apply | Keep for now, isolate as compatibility | Still used by frontend after Step 02 is already applied |
| `apply.py` | persist proposal into canonical site settings | Keep | Active and still the right persistence bridge |
| `capabilities.py` | old whole-step capabilities envelope | Keep as compatibility shim only | Active endpoint exists, but card flow does not appear to need rich whole-step capabilities |
| `_catalog.py` | old Step 02 field catalog + summary shape | Keep temporarily, reduce scope later | Still used by whole-step summary/patch/decide/capabilities |
| `page_context.py` | page-level card prompt context | Keep, but refactor to derive from card registry | Still useful for routing/explanations, but currently drifts from reality |
| `cards/registry.py` | manual dispatch for cards | Keep, refactor | Core runtime piece, but manual `if` router will drift as cards grow |
| `cards/*/contract.py` | per-card ownership/routing rules | Keep | This is the right direction and should become source of truth |
| `cards/*/summary.py` | per-card extractors | Keep | This is the actual new Step 02 behavior |

## Specific cleanup recommendations

### 1. Which files/functions are legacy from the old whole-step summary/proposal/apply flow?

Mostly legacy whole-step flow:

- `summary.py`
  - `_site_model_input`
  - `_summary_from_model_output`
  - the `if not card_key` branch of `summarize_site_context`
- `decide.py`
  - the `if not card_key` branch of `_site_decision_model_input`
  - `_topic_from_message`
  - `_fallback_answer`
  - the no-card fallback path in `decide_site_route`
- `_catalog.py`
  - `SITE_SETTINGS_FIELD_CATALOG`
  - `site_settings_summary_shape`
  - `site_settings_field_purpose`
- `capabilities.py`
  - almost entirely old whole-step capabilities packaging
- `proposal.py`
  - whole-step summary mapping layer
- `patch.py`
  - whole-step patch planner and old summary-field patch payload construction

Not legacy:

- `apply.py`
  - still the active persistence bridge
- card contracts/summaries/registry
  - this is the new implementation

### 2. Which files/functions are required for the new card-based flow?

Required now:

- `decide.py`
  - card branch in `_site_decision_model_input`
  - card branch in `decide_site_route`
  - `_can_offer_card_switch`
- `summary.py`
  - `summarize_site_context` card dispatch branch
- `page_context.py`
  - used by card decision and card summary prompts
- `cards/registry.py`
  - `get_site_card_contract`
  - `get_site_card_fallback_answer`
  - `summarize_site_card`
- `cards/*/contract.py`
- `cards/*/summary.py`
- `apply.py`
  - still needed when Step 02 finishes and proposal is applied
- `proposal.py`
  - still needed because the current frontend still calls `/proposal`
- `patch.py`
  - still needed because the current frontend still calls `/patch` after Step 02 is already applied

### 3. Can `summary.py`, `proposal.py`, `apply.py`, `patch.py`, or `capabilities.py` be removed, kept as shims, or split further?

Recommendation:

- `summary.py`
  - Keep, but split further.
  - Extract card dispatch to a small card-native module, e.g. `card_summary.py` or move dispatch into `cards/registry.py`.
  - Mark no-card whole-step summary branch as compatibility.
- `proposal.py`
  - Keep for now as compatibility shim.
  - It is not card-native; it maps old summary fields into canonical site settings.
  - Replace only after save/apply becomes card-native.
- `apply.py`
  - Keep.
  - This is not the problem; it is a clean persistence bridge.
- `patch.py`
  - Keep for now as compatibility shim.
  - It is still active for edits after `workflow.step === 'applied'`.
  - Eventually replace with card-specific persisted patch handlers.
- `capabilities.py`
  - Keep only as a shim if clients/tests still read `/capabilities`.
  - If no real client depends on rich payload details, reduce it to a minimal compatibility response.

### 4. Does `decide.py` still contain old whole-step logic that should be removed now that cards drive behavior?

Yes.

It still contains a full pre-card Step 02 decision system:

- whole-step `allowed_modes`: `create_summary`, `update_summary`, `answer_question`, `confirm_summary`, `off_topic`
- whole-step field routing via `_catalog.py`
- whole-step topic heuristics in `_topic_from_message`
- whole-step fallback copy in `_fallback_answer`
- whole-step fallback return path when no `card_key` is present

That logic is no longer the primary Step 02 interaction path. However, it should not be deleted immediately because:

- the public endpoint still supports requests without `card_key`
- tests and older callers may still rely on it
- it provides degraded behavior if some caller does not yet send card context

Best action now: isolate it behind a clearly named compatibility path, not delete it outright.

### 5. Are `_catalog.py` and `page_context.py` still useful, or should card contracts fully replace them?

`_catalog.py`

- Still useful only because whole-step summary, whole-step decide, whole-step patch, and capabilities still exist.
- For the new card flow, it is no longer the right source of truth.
- Long term, card contracts should replace `_catalog.py` for card-owned fields.

`page_context.py`

- Still useful for page-level prompting and cross-card explanations.
- Card contracts alone do not currently express page order, current-step framing, or switch behavior.
- But `page_context.py` should become derived data, not a second hand-written contract.

So:

- `_catalog.py`: compatibility source, should shrink over time.
- `page_context.py`: keep, but derive from registry/contracts instead of duplicating card list and labels manually.

### 6. Are card contracts and summaries organized consistently under `cards/`?

Mostly yes structurally, but not fully yes semantically.

What is consistent:

- one folder per card
- each card has `contract.py`, `summary.py`, and package init
- backend registry centralizes dispatch
- each card summary writes a `model_input.card_key` + `model_input.card_summary`

What is inconsistent/transitional:

- `cards/registry.py` is manual `if`/default branching instead of registry data
- `page_context.py` still lists `components`, but there is no backend `components` card yet
- contracts mention unsupported target cards like `seo`, `buttons`, and `components`
- target-card naming is inconsistent across files:
  - branding/typography fallback text points to `buttons`
  - theme points to `components`
  - page context only defines `components`
- frontend `themeCard.nextCardKey` points to `theme` itself, which strongly suggests unfinished card sequencing

So the directory layout is fine, but the card contract system is not yet the single coherent source of truth.

### 7. Are there duplicated field definitions?

Yes, heavily.

#### Duplication set A: old Step 02 summary fields

Repeated across backend schema, catalog, patch enums, frontend workflow types, tests, and summary merge/review logic:

- `site_name`
- `short_description`
- `logo_preference`
- `style_words`
- `color_preferences`
- `font_preference`
- `corner_style`
- `seo_title`
- `seo_description`

Sources:

- `_catalog.py`
- `backend/app/schemas/orion/site.py`
- `patch.py`
- `summary.py` JSON schema
- `capabilities.py`
- `frontend/src/features/orion/core/workflow/siteSettings/types.ts`
- test contract in `backend/tests/api/orion/site_summary_flow.py`

#### Duplication set B: card-owned persisted fields

Repeated across backend card contracts, frontend card helpers, and persistence schemas:

- branding
  - `site_name`
  - `logo_path`
  - `site_name_font`
- typography
  - `primary_font`
- theme
  - `primary_color`
  - `accent_color`
  - `theme_mode`

Sources:

- backend `cards/*/contract.py`
- backend `cards/*/summary.py`
- frontend `admin/assistant/cards/siteSettings/*/card.ts`
- frontend `core/workflow/siteSettings/cards/*/types.ts`
- backend `schemas/orion/site.py` proposal shape
- canonical persistence schemas in `backend/app/schemas/site.py` / frontend site types

#### Duplication set C: routing/scope metadata

Repeated in multiple places:

- card order / next step
- field ownership
- out-of-scope target card
- user-facing explanations of what a card controls

Sources:

- `page_context.py`
- backend card contracts
- frontend card registry/card metadata
- `siteSettingsStep.ts` behavior

### 8. What is the biggest duplication problem?

Not just repeated field names. The real risk is repeated ownership rules with drift.

Examples of drift already visible:

- `page_context.py` advertises `components`, but backend has no such card implementation here.
- contracts refer to `seo` and `buttons` cards that do not exist in this Step 02 backend folder.
- branding fallback says `corner style` belongs to `buttons`; theme fallback says it belongs to `components`.
- old summary fields like `font_preference` coexist with new card field `primary_font`.
- old summary fields like `color_preferences` coexist with new card fields `primary_color` and `accent_color`.
- old summary `logo_preference` coexists with branding card `logo_path`.

This means the system currently has both:

- intent-capture fields for the old whole-step model, and
- concrete card-owned fields for the new model.

That is workable for migration, but bad as a long-term architecture.

## Risk notes

### Risk 1: deleting whole-step paths will break post-apply editing

`siteSettingsStep.ts` still uses `/patch` after the workflow is already applied. Deleting `patch.py` or old whole-step summary semantics too early will break the saved-settings edit path.

### Risk 2: deleting proposal compatibility too early will break initial save

The workflow still reaches `/proposal` before `/apply`. `proposal.py` remains necessary until each card can persist directly or until a new card-native aggregate proposal builder replaces it.

### Risk 3: deleting `_catalog.py` too early will break multiple compatibility surfaces at once

It feeds:

- whole-step summary
- whole-step decide
- patch planner
- capabilities

Remove it only after those consumers are retired or switched to derived contract data.

### Risk 4: `page_context.py` drift is already real

It is useful, but it is no longer authoritative. If more cards are added without making `page_context.py` derived, prompt quality and switch guidance will drift further.

### Risk 5: frontend and backend card metadata are both hand-maintained

Card labels, sequencing, explanations, and summary-to-patch conversion live on both sides. Cleanup that changes backend card ownership without syncing frontend card helpers will break Step 02 subtly.

### Risk 6: tests appear stronger for old whole-step behavior than for card behavior

The inspected backend tests strongly lock down whole-step summary/proposal/apply contracts. Card-specific runtime behavior appears less thoroughly covered. That means the code you most want to delete may actually be the code with the strongest test protection, while the new path is more weakly defended.

## Suggested staged cleanup plan

### Stage 0: no-risk labeling and boundary cleanup

Do now:

- Rename internal comments/functions/modules to distinguish `card` vs `compat` behavior.
- In `summary.py` and `decide.py`, separate card code paths from no-card compatibility code blocks more explicitly.
- Add an internal note that `_catalog.py` is compatibility for whole-step Step 02, not the card source of truth.

Do not do yet:

- delete endpoints
- delete `_catalog.py`
- delete `/proposal` or `/patch`

### Stage 1: make contracts authoritative for card runtime

Do next:

- Replace manual `cards/registry.py` branching with a data registry.
- Derive `page_context.py` from that registry so card order/titles/available switches cannot drift.
- Normalize target card keys:
  - pick one naming scheme for future cards (`components` vs `buttons`)
  - stop returning nonexistent target keys like `seo` unless that card really exists in this step

This is the safest cleanup that improves correctness without changing the public workflow contract.

### Stage 2: isolate compatibility surface

After Stage 1:

- Move whole-step summary logic from `summary.py` into an explicitly legacy/compat module.
- Move whole-step decision logic from `decide.py` into an explicitly legacy/compat module.
- Keep top-level endpoints pointing there temporarily.

Goal:

- make it obvious which code exists only because old request/response shapes still exist
- shrink the chance that new card work accidentally edits the wrong logic

### Stage 3: make save/apply card-native

Only after Step 02 is stable with more than the current three cards:

- replace `proposal.py` with a card-native aggregate proposal builder that consumes saved card drafts rather than old whole-step summary fields
- replace `patch.py` with card-specific persisted updates or a card-native patch planner
- keep `apply.py` as the persistence bridge, but feed it card-native proposal data

This is the point where old summary intent fields can start disappearing.

### Stage 4: retire old whole-step contracts

Only after no active caller depends on them:

- remove no-card branch from `decide.py`
- remove no-card branch from `summary.py`
- shrink or remove `_catalog.py`
- reduce `capabilities.py` to card metadata or remove `/capabilities` if unused
- remove obsolete whole-step schema fields from `schemas/orion/site.py`

## Safest cleanup sequence for Step 02

1. Freeze public behavior first; do not delete routes.
2. Make registry/page context/card ownership consistent.
3. Separate card-native code from compatibility code in `summary.py` and `decide.py`.
4. Add or strengthen tests for card runtime behavior before deleting old branches.
5. Replace proposal/patch generation with card-native equivalents.
6. Only then remove whole-step summary/decision/catalog logic.

## What should not be deleted until the next card/domain proves the pattern?

Keep until at least one more card or domain validates the architecture:

- `proposal.py`
- `patch.py`
- `apply.py`
- `/proposal`, `/patch`, and `/apply` endpoints
- no-card compatibility branches in `summary.py` and `decide.py`
- `_catalog.py`
- `capabilities.py`
- `page_context.py` itself, though it should be derived

Reason:

The current three-card implementation proves the conversational card pattern, but not yet the full lifecycle replacement of:

- initial aggregate save
- post-save edits
- card-to-persistence contract stability across a broader Step 02 surface
- reuse of the same architecture in another domain

## Direct answers to the audit questions

1. Which files in `backend/app/services/orion/site/` are actively used today?
   - All top-level files plus all existing card contract/summary files are used in runtime today.
   - Core active runtime: `decide.py`, `summary.py`, `cards/registry.py`, card contracts, card summaries, `proposal.py`, `patch.py`, `apply.py`.

2. Which files/functions are legacy from the old whole-step summary/proposal/apply flow?
   - Legacy-heavy: whole-step branches inside `summary.py` and `decide.py`, most of `_catalog.py`, most of `capabilities.py`, and all of `proposal.py`/`patch.py` as currently designed.

3. Which files/functions are required for the new card-based flow?
   - Card branch in `decide.py`, card branch in `summary.py`, `page_context.py`, `cards/registry.py`, all card contracts and card summaries, plus `apply.py` and currently also `proposal.py`/`patch.py` because the frontend still depends on them.

4. Can `summary.py`, `proposal.py`, `apply.py`, `patch.py`, or `capabilities.py` be removed, kept as compatibility shims, or split further?
   - `summary.py`: split; keep card path, isolate old path.
   - `proposal.py`: keep as compatibility shim for now.
   - `apply.py`: keep.
   - `patch.py`: keep as compatibility shim for now.
   - `capabilities.py`: keep only as compatibility/minimal shim.

5. Does `decide.py` still contain old whole-step logic that should be removed now that cards drive behavior?
   - Yes, clearly. Isolate first, remove later.

6. Are `_catalog.py` and `page_context.py` still useful, or should card contracts fully replace them?
   - `_catalog.py` is still useful only for compatibility.
   - `page_context.py` is still useful, but should be derived from card contracts/registry, not maintained separately.

7. Are card contracts and summaries organized consistently under `cards/`?
   - Structurally yes; behaviorally only partially. The registry/context/target-card naming still drift.

8. Are there duplicated field definitions between `_catalog.py`, `page_context.py`, `cards/*/contract.py`, and `schemas/orion/site.py`?
   - Yes, significantly. Old summary fields, card-owned fields, and routing metadata are all duplicated across backend and frontend layers.

9. What is the safest cleanup sequence so we do not break Step 02?
   - First unify registry/context/contracts, then isolate compatibility code, then replace proposal/patch with card-native equivalents, then remove old whole-step branches.

10. What should we avoid deleting until the next card/domain proves the pattern?
   - Avoid deleting `proposal.py`, `patch.py`, `_catalog.py`, `capabilities.py`, no-card branches in `summary.py`/`decide.py`, and the related endpoints.
