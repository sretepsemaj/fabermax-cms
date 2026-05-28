# Backend Orion Step 01 Audit

## Executive Summary

Verdict: partially ready, not yet clean enough to serve as the Step 02 reference pattern without a few backend fixes.

What is solid:
- Step 01 has a real Orion backend flow in `backend/app/api/endpoints/orion/site_profile.py` with clear `capabilities -> decide -> summary -> proposal -> apply` stages.
- The Step 01 summary and decision stages are model-bounded through `run_orion_json_model(...)` with explicit schemas.
- `proposal` is the main sanitizing boundary for templates and asset roles.

What is not clean enough yet:
- Final asset-role enforcement is not in the core `site_profile` write path; `apply` still trusts proposal payloads too much.
- Core defaults still use legacy roles like `gallery_image` and `content_image` in `backend/app/services/site_profile/defaults.py:14-16, 41-46`, which conflicts with the intended fixed Orion vocabulary.
- `apply` is not transaction-safe enough: starter pages are committed one-by-one before the site profile is committed.
- `/site-profile/intent` overlaps with `/site-profile/decide`, is still active, and is likely legacy/confusing.
- Model inputs can become token-heavy because previous `summary` / `draft` objects are passed back with nested `model_input` and `capabilities` payloads.

Bottom line:
- Step 01 backend is a useful base.
- It is not yet a clean reusable template for Step 02 until role enforcement, transaction safety, and flow consistency are tightened.

## Endpoint Map

| Route | Endpoint file | Service function called | Calls model? | Saves data? | Purpose |
|---|---|---|---|---|---|
| `GET /api/orion/v1/site-profile/capabilities` | `backend/app/api/endpoints/orion/site_profile.py:34-45` | `backend/app/services/orion/site_profile/capabilities.py:get_site_profile_capabilities` | No | No | Returns Step 01 contract, allowed templates, allowed asset roles, and summary/proposal shapes. |
| `POST /api/orion/v1/site-profile/decide` | `backend/app/api/endpoints/orion/site_profile.py:48-63` | `backend/app/services/orion/site_profile/decide.py:decide_site_profile_route` | Yes | No | Routes a Step 01 admin message before drafting: create, patch, answer, redirect, confirm. |
| `POST /api/orion/v1/site-profile/summary` | `backend/app/api/endpoints/orion/site_profile.py:66-81` | `backend/app/services/orion/site_profile/summary.py:summarize_site_profile_context` | Yes | No | Produces a Step 01 summary from the admin message and optional current draft. |
| `POST /api/orion/v1/site-profile/intent` | `backend/app/api/endpoints/orion/site_profile.py:84-99` | `backend/app/services/orion/site_profile/intent.py:classify_site_profile_intent` | Yes | No | Older/parallel classifier for confirm/question/correction/off-topic. Overlaps with `/decide`. |
| `POST /api/orion/v1/site-profile/proposal` | `backend/app/api/endpoints/orion/site_profile.py:102-114` | `backend/app/services/orion/site_profile/commands.py:propose_site_profile_from_summary` | No | No | Converts summary fields into a sanitized `site_profile` proposal payload. |
| `POST /api/orion/v1/site-profile/apply` | `backend/app/api/endpoints/orion/site_profile.py:117-130` | `backend/app/services/orion/site_profile/commands.py:apply_site_profile_proposal` | No | Yes | Creates starter pages, merges Orion metadata, and saves the site profile. |
| `GET /api/orion/v1/site/capabilities` | `backend/app/api/endpoints/orion/site.py:28-39` | `backend/app/services/orion/site/queries.py:get_site_capabilities` | No | No | Returns Step 02 site-settings contract. |
| `POST /api/orion/v1/site/summary` | `backend/app/api/endpoints/orion/site.py:42-54` | `backend/app/services/orion/site/queries.py:summarize_site_context` | Yes | No | Produces a Step 02 site-settings summary from the admin message. |
| `POST /api/orion/v1/site/proposal` | `backend/app/api/endpoints/orion/site.py:57-69` | `backend/app/services/orion/site/commands.py:propose_site_from_summary` | No | No | Deterministically maps summary fields to `SiteSettingsUpdate`-shaped data. |
| `POST /api/orion/v1/site/apply` | `backend/app/api/endpoints/orion/site.py:72-85` | `backend/app/services/orion/site/commands.py:apply_site_proposal` | No | Yes | Saves global site settings. |
| `GET /api/orion/v1/pages/contact/capabilities` | `backend/app/api/endpoints/orion/pages/contact.py:30-41` | `backend/app/services/orion/pages/contact/queries.py:get_contact_page_capabilities` | No | No | Returns strict contact-page block contract. |
| `POST /api/orion/v1/pages/contact/summary` | `backend/app/api/endpoints/orion/pages/contact.py:44-60` | `backend/app/services/orion/pages/contact/queries.py:summarize_contact_page_context` | No | No | Builds model input for contact-page content; currently no model call. |
| `POST /api/orion/v1/pages/contact/proposal` | `backend/app/api/endpoints/orion/pages/contact.py:63-78` | `backend/app/services/orion/pages/contact/commands.py:propose_contact_page_from_summary` | No | No | Wraps contact content into a proposal envelope. |
| `POST /api/orion/v1/pages/contact/apply` | `backend/app/api/endpoints/orion/pages/contact.py:81-99` | `backend/app/services/orion/pages/contact/commands.py:apply_contact_page_proposal` | No | Yes | Writes contact-page content to an existing contact page. |

## Site Profile Step 01 Flow

### 1. Capabilities

Files/functions:
- `backend/app/api/endpoints/orion/site_profile.py:get_orion_site_profile_capabilities`
- `backend/app/services/orion/site_profile/capabilities.py:get_site_profile_capabilities`

Responsibility:
- Safe. Declares the Step 01 contract, including allowed templates and the fixed Orion asset-role vocabulary.

Input/output shape:
- Input: none.
- Output: `OrionSiteProfileCapabilities` from `backend/app/schemas/orion.py:16-29`.

Reusable for Step 02?
- Yes, as a pattern. Step 02 already mirrors this with `backend/app/services/orion/site/queries.py:get_site_capabilities`.

Doing too much?
- No. This is a clean declaration layer.

Legacy/confusing?
- No direct issue here.

### 2. Decide

Files/functions:
- `backend/app/api/endpoints/orion/site_profile.py:48-63`
- `backend/app/services/orion/site_profile/decide.py:155-224`

Responsibility:
- Safe/useful. Decides whether the next action is create draft, patch draft, answer a question, redirect, or confirm.

Input/output shape:
- Input: `OrionSiteProfileDecisionRequest` (`message`, optional `current_draft`) from `backend/app/schemas/orion.py:93-110`.
- Output: `OrionSiteProfileDecision`.

Reusable for Step 02?
- Yes. This is the biggest missing piece in Step 02.

Doing too much?
- Mostly no.
- Risk: it sends `current_draft.model_dump()` to the model (`backend/app/services/orion/site_profile/decide.py:74-85`), which includes nested `capabilities` and previous `model_input`. That is heavier than needed.

Legacy/confusing?
- Yes. `/decide` overlaps with `/intent`. The newer route is more actionable for frontend flow control.

### 3. Summary

Files/functions:
- `backend/app/api/endpoints/orion/site_profile.py:66-81`
- `backend/app/services/orion/site_profile/summary.py:326-368`

Responsibility:
- Mixed. It asks Mini Orion for a full proposal-draft-shaped JSON object, then compresses that into `OrionSiteProfileSummary`.

Input/output shape:
- Input: `OrionSiteProfileSummaryRequest` (`message`, optional raw `current_summary`) from `backend/app/schemas/orion.py:11-13`.
- Model output schema: `SITE_PROFILE_PROPOSAL_DRAFT_SCHEMA` in `backend/app/services/orion/site_profile/summary.py:21-118`.
- Response output: `OrionSiteProfileSummary` from `backend/app/schemas/orion.py:32-52`.

Reusable for Step 02?
- Partially.
- Good pattern: model-backed extraction under a strict schema.
- Bad pattern: it is lossy. The model returns richer `default_pages` objects, but the API summary keeps only page titles via `_summary_from_proposal_draft_output(...)` in `backend/app/services/orion/site_profile/summary.py:295-323`.

Doing too much?
- Yes, somewhat risky.
- It mixes extraction, step-boundary policy, starter-page inference rules, and proposal-shape duplication.
- It also duplicates shape information in `capabilities.summary_shape`, `output_shape`, and `api_shape` (`backend/app/services/orion/site_profile/summary.py:127-152`).

Legacy/confusing?
- Yes. The summary stage is effectively producing a proposal draft, not just a summary.

### 4. Proposal

Files/functions:
- `backend/app/api/endpoints/orion/site_profile.py:102-114`
- `backend/app/services/orion/site_profile/commands.py:183-225`

Responsibility:
- Mostly safe. Sanitizes templates and asset roles, recomputes page paths/templates from page titles, and builds the final `OrionSiteProfileProposal`.

Input/output shape:
- Input: `OrionSiteProfileProposalRequest` with `summary` from `backend/app/schemas/orion.py:113-133`.
- Output: `OrionSiteProfileProposal`.

Reusable for Step 02?
- Yes, partly. Step 02 already mirrors this with deterministic proposal-building in `backend/app/services/orion/site/commands.py:78-94`.

Doing too much?
- Slightly.
- It re-derives `description`, `agent_notes`, page paths, and page templates instead of carrying structured data through from `summary`.
- That makes the flow more brittle than it needs to be.

Legacy/confusing?
- Yes, because the Step 01 summary is already proposal-shaped, while `proposal` reconstructs pieces again.

### 5. Apply

Files/functions:
- `backend/app/api/endpoints/orion/site_profile.py:117-130`
- `backend/app/services/orion/site_profile/commands.py:228-255`
- `backend/app/services/orion/site_profile/pages.py:27-92`

Responsibility:
- Risky. It both ensures starter pages and writes the site profile.

Input/output shape:
- Input: `OrionSiteProfileApplyRequest` with `proposal` from `backend/app/schemas/orion.py:136-137`.
- Output: persisted `SiteProfileRead`.

Reusable for Step 02?
- Not as-is.
- Step 02 `apply` is much cleaner because it only writes one resource (`backend/app/services/orion/site/commands.py:97-117`).
- Step 01 `apply` is a combined write path across pages + site profile metadata.

Doing too much?
- Yes.
- It creates CMS pages, merges metadata, persists site-profile fields, and preserves unrelated localization/template defaults in one request.

Legacy/confusing?
- The main confusion is not legacy routing; it is the hidden side effect of page creation inside `/apply`.

### Active legacy/confusing endpoint

`POST /api/orion/v1/site-profile/intent` is still active and overlaps with `/decide`.

Why it is confusing:
- `intent` and `decide` both classify the same admin message.
- `decide` is better aligned with an actual frontend flow (`create_draft`, `patch_draft`, `confirm_draft`, etc.).
- `intent` still returns successfully, and its endpoint metadata action is incorrectly labeled as `summarize` in `backend/app/api/endpoints/orion/site_profile.py:94-99`.

Recommendation:
- Keep one classifier. Prefer `/decide`.
- If `/intent` remains for compatibility, mark it legacy and fix the response metadata action.

## Mini Model Boundaries

### 1. `backend/app/services/orion/site_profile/summary.py:summarize_site_profile_context`

Model call:
- `run_orion_json_model(...)` at `backend/app/services/orion/site_profile/summary.py:338-343`

Purpose:
- Extract Step 01 setup fields from the admin message and produce a proposal-draft-shaped object.

JSON/context sent:
- `task`, `mode`, `goal`
- `allowed_templates`, `allowed_asset_roles`
- `output_shape`
- `api_shape`
- `rules`
- `admin_message`
- optional `current_summary`

Assessment:
- Prompt/schema/rules separation: mostly clear.
  - System prompt: `SITE_PROFILE_MODEL_SYSTEM_PROMPT` (`summary.py:12-19`)
  - JSON schema: `SITE_PROFILE_PROPOSAL_DRAFT_SCHEMA` (`summary.py:21-118`)
  - Task rules: `_site_profile_model_input(...)` (`summary.py:121-276`)
- Token heaviness: risky.
  - `current_summary` is passed through directly.
  - If the client sends back a previous summary, that summary includes `capabilities` and `model_input`, so the model receives nested prior prompt material.
  - Shape declarations are duplicated across `capabilities`, `output_shape`, and `api_shape`.

### 2. `backend/app/services/orion/site_profile/decide.py:decide_site_profile_route`

Model call:
- `run_orion_json_model(...)` at `backend/app/services/orion/site_profile/decide.py:165-170`

Purpose:
- Route the admin message into the right Step 01 action.

JSON/context sent:
- `task`, `goal`, `step`
- `current_draft`
- `allowed_modes`, `allowed_operations`
- `decision_rules`
- `output_shape`
- `admin_message`

Assessment:
- Prompt/schema/rules separation: clear.
- Token heaviness: moderate to risky.
  - `current_draft = current_draft.model_dump()` (`decide.py:74-76`) will include nested `capabilities` and prior `model_input` unless the caller strips them first.

### 3. `backend/app/services/orion/site_profile/intent.py:classify_site_profile_intent`

Model call:
- `run_orion_json_model(...)` at `backend/app/services/orion/site_profile/intent.py:127-132`

Purpose:
- Older classifier: confirm/question/correction/new input/off-topic.

JSON/context sent:
- `task`, `goal`
- `allowed_intents`
- `intent_rules`
- `output_shape`
- `current_summary`
- `admin_message`

Assessment:
- Prompt/schema/rules separation: clear.
- Token heaviness: risky for the same reason as `/decide`.
- Strategic concern: this is duplicate model surface area for a flow that already has `/decide`.

### 4. `backend/app/services/orion/site/queries.py:summarize_site_context`

Model call:
- `run_orion_json_model(...)` at `backend/app/services/orion/site/queries.py:201-206`

Purpose:
- Extract Step 02 site-settings summary fields.

JSON/context sent:
- `task`, `mode`, `goal`
- `output_shape`
- `rules`
- `admin_message`
- optional `current_summary`

Assessment:
- Prompt/schema/rules separation: clear enough.
- Token heaviness: moderate.
  - Better than Step 01 because there is less duplicated shape data.
  - Still risky if `current_summary` is passed back verbatim with nested `capabilities` and `model_input`.

### Boundary summary

Good:
- All model calls are in a small number of service files.
- System prompt, schema, and task object are explicitly separated.

Not clean enough yet:
- Previous response envelopes are being recycled as model context.
- Step 01 summary sends more schema/context duplication than it needs.
- `/intent` is extra model surface that does not add much beyond `/decide`.

## Asset Role Enforcement

### Findings

1. Does `/summary` constrain mini to these roles?
- Yes. Safe.
- Hard enum constraint in `SITE_PROFILE_PROPOSAL_DRAFT_SCHEMA` at `backend/app/services/orion/site_profile/summary.py:53-67`.
- Repeated in model input via `allowed_asset_roles` at `summary.py:131-143`.
- Repeated again in rules at `summary.py:180-193`.

2. Does `/proposal` sanitize unsupported roles?
- Yes. Safe.
- `propose_site_profile_from_summary(...)` calls `sanitize_asset_roles(...)` at `backend/app/services/orion/site_profile/commands.py:187-200`.
- Actual sanitization lives in `backend/app/services/orion/site_profile/vocabulary.py:46-66`.
- Unsupported roles are dropped; aliases like `gallery_image` map to `inventory_image`.

3. Does `/apply` trust proposal input too much?
- Yes. Risky.
- `apply_site_profile_proposal(...)` writes `proposal.asset_vocabulary` directly into `SiteProfileUpdate` at `backend/app/services/orion/site_profile/commands.py:238-252`.
- No re-sanitization happens in `apply`.
- A caller can bypass `/proposal` and POST directly to `/apply` with arbitrary `asset_vocabulary.roles` because `OrionSiteProfileProposal` / `AssetVocabulary` are plain `list[str]` schemas (`backend/app/schemas/orion.py:117-129`, `backend/app/schemas/site_profile.py:9-12`).

4. Can any other backend endpoint still save arbitrary asset roles?
- Yes. Risky.
- `POST /api/admin/v1/site-profile` writes `SiteProfileUpdate` directly through `backend/app/api/endpoints/admin/site_profile.py:31-44` to `backend/app/services/site_profile/commands.py:update_site_profile`.
- `update_site_profile(...)` writes `payload.asset_vocabulary.model_dump()` without validation at `backend/app/services/site_profile/commands.py:96`.
- The default row still seeds legacy roles in `backend/app/services/site_profile/defaults.py:14-16`.
- The default template source still references legacy `gallery_image` in `backend/app/services/site_profile/defaults.py:41-46`.

5. Should final enforcement happen in core `site_profile` service, not only Orion?
- Yes.
- This should be enforced in `backend/app/services/site_profile/commands.py:update_site_profile` and/or `backend/app/schemas/site_profile.py:AssetVocabulary`, because Orion is not the only write path.

### Important inconsistency

Even if Orion writes the new fixed vocabulary, the preserved template defaults can still point at old roles.

Relevant lines:
- `backend/app/services/orion/site_profile/commands.py:246-249` preserves `current.template_defaults`
- `backend/app/services/site_profile/defaults.py:41-46` seeds `images.source.asset_role = gallery_image`

Impact:
- Step 01 can save `inventory_image` in `asset_vocabulary.roles` while `template_defaults` still instructs the images template to source `gallery_image`.
- That is not clean enough for a reusable Step 02 baseline.

### Recommendation

Practical/incremental:
1. Enforce allowed site-profile roles in core `site_profile` schema/service.
2. Normalize legacy aliases there too.
3. Migrate seeded defaults/template defaults away from `gallery_image` / `content_image`.
4. Keep Orion proposal sanitization as defense-in-depth, not as the only gate.

## Starter Page Creation Safety

### Findings

1. Are existing pages skipped safely?
- Mostly safe.
- `ensure_site_profile_default_pages(...)` loads all existing paths and skips duplicates by normalized path (`backend/app/services/orion/site_profile/pages.py:33-50`).
- Limitation: this only checks path collisions. It does not reconcile title/template mismatches for an existing path.

2. Are page creation failures non-fatal?
- Yes, intentionally.
- `HTTPException` and generic `Exception` are caught and converted into warnings (`backend/app/services/orion/site_profile/pages.py:52-87`).
- Risk: there is no explicit `db.rollback()` after exceptions.

3. Is metadata JSON-safe?
- Mostly safe.
- `_starter_page_metadata(...)` only stores scalar page fields (`backend/app/services/orion/site_profile/pages.py:14-24`).
- `apply_site_profile_proposal(...)` stores `orion_default_pages` as `{created, warnings}` (`backend/app/services/orion/site_profile/commands.py:233-236`).
- Since the proposal arrives over JSON, `proposal.metadata` is also JSON-like.
- I would label this safe enough.

4. Are partial successes recorded clearly?
- Partially.
- Yes, the metadata contains both `created` and `warnings` (`pages.py:89-92`, `commands.py:233-236`).
- But that detail is buried in `site_profile.metadata`, not returned as a dedicated top-level apply result.

5. Could `/apply` leave profile/pages inconsistent?
- Yes. Risky.
- Pages are created before the site profile is updated (`backend/app/services/orion/site_profile/commands.py:232-255`).
- Page creation commits inside `create_admin_page_db(...)` (`backend/app/services/cms_pages/commands.py:18-43`).
- Site profile then commits separately in `update_site_profile(...)` (`backend/app/services/site_profile/commands.py:106-107`).
- If the profile update fails after one or more pages were already created, the system is partially applied.
- Also, `proposal.default_pages` is saved to the profile even if some page creations were skipped or failed.

6. Are transactions/commits safe enough for this flow?
- No. Risky.
- This is a multi-resource write spread across multiple commits.
- There is no outer transaction boundary and no rollback handling after page-create exceptions.

### Recommendation

Incremental fix:
- Move Step 01 apply into one transaction at the Orion service layer.
- Either:
  - create all missing pages and update the profile in one transaction, or
  - record desired default pages separately from actual CMS page creation status and do not claim they are fully applied.
- Add `db.rollback()` in page creation error paths before continuing.

## Site Settings Backend Readiness

### What Orion site/site-settings endpoints already exist?

In `backend/app/api/endpoints/orion/site.py`:
- `GET /api/orion/v1/site/capabilities`
- `POST /api/orion/v1/site/summary`
- `POST /api/orion/v1/site/proposal`
- `POST /api/orion/v1/site/apply`

### Are they model-backed or old parser logic?

- `capabilities`: static contract, no model.
- `summary`: model-backed via `backend/app/services/orion/site/queries.py:summarize_site_context`.
- `proposal`: deterministic mapping logic in `backend/app/services/orion/site/commands.py:78-94`; no model.
- `apply`: direct persistence in `backend/app/services/orion/site/commands.py:97-117`; no model.

So Step 02 is only partially model-backed today.

### Do they follow the same shape as Site Profile?

Partially.

Same:
- `capabilities -> summary -> proposal -> apply` exists.
- Same envelope pattern in `backend/app/schemas/orion.py`.
- Same strict-summary-first idea.

Different:
- No `/decide` endpoint.
- No `/intent` endpoint.
- No overlapping legacy classifier.
- Step 02 `proposal` is simpler and cleaner because it writes one resource only.

### What backend endpoints are missing for a clean Step 02 flow?

Missing if the goal is to mirror Step 01 cleanly:
- `POST /api/orion/v1/site/decide` equivalent to `site-profile/decide`
- Optional `POST /api/orion/v1/site/intent` only if the frontend truly still needs it; otherwise skip it

What is also missing operationally:
- A pruned-summary input contract so `current_summary` does not round-trip nested `model_input` and `capabilities`
- Clear tests for revision behavior when `current_summary` exists

### Can Site Settings reuse the same pattern: `capabilities -> decide -> summary -> proposal -> apply`?

- Not fully yet.
- The backend can already reuse `capabilities -> summary -> proposal -> apply`.
- It cannot yet reuse the full Step 01 pattern because `decide` is missing.
- It should not copy Step 01's `/intent` overlap.

Recommendation:
- Add `site/decide` using the Step 01 `decide.py` pattern.
- Do not add `site/intent` unless there is a concrete caller requirement.
- Keep Step 02 `apply` as the cleaner reference for single-resource writes.

## Backend Tests

### Current coverage

Files found:
- `backend/tests/api/orion/site_profile_summary_flow.py`
- `backend/tests/api/orion/site_summary_flow.py`
- `backend/tests/api/orion/contact_page_flow.py`
- `backend/tests/api/orion/model_client_config.py`

Coverage notes:
- These are executable scripts with `main()` and `requests`, not normal pytest test files.
- Their filenames do not start with `test_`, so they are unlikely to be auto-collected by default pytest discovery.
- They are integration-style smoke scripts that require a running backend.

### Gaps and staleness

1. No `/site-profile/decide` coverage
- `backend/tests/api/orion/site_profile_summary_flow.py` exercises `/intent` but not `/decide`.
- That is a major gap because `/decide` is the more important router.

2. Step 01 expectations are stale on asset roles
- `backend/tests/api/orion/site_profile_summary_flow.py:340, 359` still expect `gallery_image` and `content_image`.
- That conflicts with the intended fixed vocabulary and current Orion alias-sanitization path.

3. Step 02 test looks stale/misaligned
- `backend/tests/api/orion/site_summary_flow.py:184` hard-codes `model_status == "not_configured"`.
- `backend/tests/api/orion/site_summary_flow.py:186` expects `summary["model_input"]["capabilities"]`, but `backend/app/services/orion/site/queries.py:_site_model_input` does not add a `capabilities` key.

4. No transactional apply coverage
- There is no test for partial starter-page failure behavior during `/site-profile/apply`.

5. No direct core-service validation coverage
- There is no test proving `update_site_profile(...)` rejects unsupported roles, because today it does not.

### Next tests

Recommended next backend tests:
1. Unit test `sanitize_asset_roles(...)` in `backend/app/services/orion/site_profile/vocabulary.py`
2. API/service test for `/site-profile/decide`
3. Apply test where one starter page already exists and one fails creation
4. Core `update_site_profile(...)` validation test for unsupported roles
5. Step 02 revision test with `current_summary`
6. Test that template defaults do not retain legacy `gallery_image` after Step 01 apply

## Backend Risk List

| Risk | File | Why it matters | Recommended fix |
|---|---|---|---|
| Core site-profile writes accept arbitrary asset roles | `backend/app/services/site_profile/commands.py:83-109`; `backend/app/schemas/site_profile.py:9-12, 57-58`; `backend/app/api/endpoints/admin/site_profile.py:31-44` | Orion sanitizes roles, but any direct admin site-profile write can persist unsupported roles. | Add final validation/normalization in core site-profile schema/service. |
| Seeded defaults still use legacy roles | `backend/app/services/site_profile/defaults.py:14-16, 41-46` | New Orion vocabulary and old persisted defaults can disagree, especially `gallery_image` vs `inventory_image`. | Migrate defaults and template defaults to the fixed vocabulary. |
| Step 01 apply is not atomic | `backend/app/services/orion/site_profile/commands.py:232-255`; `backend/app/services/orion/site_profile/pages.py:27-92`; `backend/app/services/cms_pages/commands.py:18-43` | Pages can commit successfully before profile update fails, leaving partial state. | Use one transaction or explicit rollback-safe orchestration. |
| Page-create exceptions do not rollback session | `backend/app/services/orion/site_profile/pages.py:70-87` | After a DB exception, later DB work may run on a broken session or fail unpredictably. | Roll back session on exception before continuing. |
| `/intent` overlaps with `/decide` | `backend/app/api/endpoints/orion/site_profile.py:48-99`; `backend/app/services/orion/site_profile/intent.py`; `backend/app/services/orion/site_profile/decide.py` | Two active classifiers make frontend/backend flow harder to reason about. | Deprecate one classifier; prefer `/decide`. |
| `/intent` response metadata action is wrong | `backend/app/api/endpoints/orion/site_profile.py:94-99` | Successful intent responses are labeled with action `summarize`, which is misleading for telemetry/debugging. | Change action to `intent` if endpoint remains. |
| Step 01 summary is lossy and over-duplicated | `backend/app/services/orion/site_profile/summary.py:121-152, 279-323` | Model returns full draft structure, but API summary keeps only selected fields; page structure is reduced to titles. | Either keep summary truly summary-shaped, or preserve structured fields through proposal generation. |
| Model context can recurse and bloat | `backend/app/services/orion/site_profile/summary.py:244-275`; `backend/app/services/orion/site_profile/decide.py:74-85`; `backend/app/services/orion/site_profile/intent.py:64-67`; `backend/app/services/orion/site/queries.py:159-160` | Prior `model_input` and `capabilities` can be sent back into later model calls, wasting tokens and increasing drift risk. | Prune `current_summary` / `current_draft` before model calls. |
| Step 02 lacks a clean router stage | `backend/app/api/endpoints/orion/site.py`; `backend/app/services/orion/site/queries.py`; `backend/app/services/orion/site/commands.py` | Step 02 cannot yet reuse the full Step 01 orchestration pattern. | Add `site/decide` patterned after Step 01 `decide.py`. |
| Orion smoke tests are stale and weakly automated | `backend/tests/api/orion/site_profile_summary_flow.py`; `backend/tests/api/orion/site_summary_flow.py` | Current scripts miss `/decide`, contain stale expectations, and likely are not auto-collected by pytest. | Convert key flows to real pytest tests and update expectations to current vocabulary/contracts. |

## Suggested Next Backend Tasks

1. Add final asset-role validation/normalization in `backend/app/services/site_profile/commands.py:update_site_profile`.
2. Migrate `backend/app/services/site_profile/defaults.py` and related template defaults from legacy roles to the fixed Orion vocabulary.
3. Make `backend/app/services/orion/site_profile/commands.py:apply_site_profile_proposal` transaction-safe across page creation + profile update.
4. Prune `current_summary` / `current_draft` before all `run_orion_json_model(...)` calls.
5. Deprecate or remove `/api/orion/v1/site-profile/intent`; keep `/decide` as the single router.
6. Add `POST /api/orion/v1/site/decide` so Step 02 can follow the same orchestration pattern cleanly.
7. Replace the current Orion smoke scripts with real pytest coverage for `/decide`, `/apply`, legacy-role migration, and Step 02 revision behavior.
