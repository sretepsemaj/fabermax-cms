# Orion Site Config Backend Mapping

## Current Public Shape

Branch inspected: `feature/orion-site-config-overhaul`

`backend/app/api/endpoints/orion/site_config.py` currently exposes six public actions:

- `GET /context`
- `POST /decide`
- `POST /summary`
- `POST /patch`
- `POST /patch/apply`
- `POST /apply`

This is already better than the older pure patch flow, but it is still not the same family as `site_profile`.

What the current endpoints really mean:

- `/context`
  - good and already aligned in name
  - returns `OrionSiteContextData`
- `/decide`
  - good and already aligned in name
  - still returns old `OrionSiteDecisionData`
- `/summary`
  - card-level extraction endpoint
  - this is the old intermediate stage that `site_profile` no longer exposes publicly
- `/patch`
  - proposal planning endpoint for post-save edits, but it currently also acts like the main proposal stage for the domain
- `/patch/apply`
  - compatibility write path for patch-shaped proposals
- `/apply`
  - write path for full `OrionSiteProposal`

The mismatch is not only endpoint count. It is architectural shape:

- `site_profile` has one public proposal stage: `/post-proposal`
- `site_config` still splits public proposal work across `/summary` and `/patch`
- `site_config` still exposes a patch-application endpoint as part of the public family
- schema naming still says `OrionSite*`, which reads like the older single-site era rather than the domain-specific `site_config` era

Must change now:

- treat `/summary` as internal plumbing, not a durable public Orion stage
- stop treating `/patch` as the primary public proposal family for the whole domain
- move the canonical public contract to one proposal stage that matches `site_profile`

Okay to keep temporarily:

- `/patch` as a compatibility alias while frontend or older callers still depend on patch-review semantics
- `/patch/apply` while patch-shaped DTOs still exist in the UI or other callers

Future cleanup:

- remove `/summary`
- remove `/patch/apply`
- eventually remove `/patch` once callers are fully on `/post-proposal`

## Target Public Shape

If `site_config` matches the `site_profile` reference shape, its public Orion backend family should become:

- `GET /context`
- `POST /decide`
- `POST /post-proposal`
- `POST /apply`

Target meanings:

- `/context`
  - page bootstrap and model-facing domain context
  - should come from a `get_site_config_context()` function in `site_config/page_context.py`
- `/decide`
  - active-card/domain routing decision only
  - should come from `decide_site_config_route()` in `site_config/decide.py`
- `/post-proposal`
  - the one public orchestration stage that:
    - summarizes the active card
    - merges the domain summary state
    - shapes the save proposal
    - optionally carries patch/diff metadata during transition
- `/apply`
  - the one canonical write boundary
  - should accept a `SiteConfig`-specific Orion proposal and call the real `site_config` write service

Recommended temporary compatibility story:

1. Add `POST /post-proposal` first.
2. Internally route old `/patch` logic through the new `post_proposal.py` orchestration.
3. Keep `/patch` temporarily as a compatibility endpoint that returns either:
   - a reduced patch-shaped view derived from the new proposal result, or
   - the same internals wrapped in legacy DTOs.
4. Keep `/patch/apply` temporarily only as an adapter into the canonical `/apply` path or a transitional patch-apply helper.
5. Remove `/summary` as soon as the frontend stops calling it directly.

The important normalization rule is simple:

`site_config` should have one public proposal stage, not separate public "summary" and "patch planning" stages.

## Current File Role Mapping

This is the current `site_config` backend mapping against the cleaner `site_profile` reference.

1. Public entrypoint

Reference:
- `backend/app/api/endpoints/orion/site_profile.py`

Current `site_config`:
- `backend/app/api/endpoints/orion/site_config.py`

Mapping:
- same role, but `site_config.py` still exposes the older endpoint family

2. Domain barrel

Reference:
- `backend/app/services/orion/site_profile/__init__.py`
  - exports `apply_site_profile_proposal`
  - exports `get_site_profile_context`
  - exports `decide_site_profile_route`
  - exports `propose_site_profile_post`
  - exports `propose_site_profile_from_summary`

Current `site_config`:
- `backend/app/services/orion/site_config/__init__.py`
  - exports `apply_site_patch_proposal`
  - exports `apply_site_proposal`
  - exports `get_page_context`
  - exports `decide_site_route`
  - exports `propose_site_patch`

Mapping:
- `get_page_context` is playing `get_site_profile_context`
- `decide_site_route` is playing `decide_site_profile_route`
- `propose_site_patch` is playing too many roles at once:
  - partial post-proposal orchestration
  - proposal shaping
  - patch metadata construction
- `apply_site_patch_proposal` is transitional compatibility baggage with no `site_profile` equivalent

3. Page context

Reference:
- `backend/app/services/orion/site_profile/page_context.py`

Current `site_config`:
- `backend/app/services/orion/site_config/page_context.py`

Mapping:
- correct file category
- not yet equivalent in ownership or depth

Current `site_config/page_context.py` owns:
- card summary shape
- save shape
- page cards list
- field catalog
- minimal page context

What it is missing relative to `site_profile/page_context.py`:
- Admin Home step consumption from `admin_home/steps/site_config.py`
- shared CMS context from `services/orion/site_context.py`
- current location envelope
- richer page-level ownership metadata
- dedicated decide-context builder analogous to `site_profile_decide_context_for_model()`

4. Decide

Reference:
- `backend/app/services/orion/site_profile/decide.py`

Current `site_config`:
- `backend/app/services/orion/site_config/decide.py`

Mapping:
- right file category
- still older decision vocabulary and narrower routing model

Current `site_config/decide.py` still behaves like a page-local card classifier. `site_profile/decide.py` behaves like a cleaner page/domain decision router.

5. Summary state

Reference:
- `backend/app/services/orion/site_profile/summary_state.py`

Current `site_config`:
- `backend/app/services/orion/site_config/summary_state.py`

Mapping:
- correct location
- useful start
- underused and too small for the new target shape

6. Post-proposal orchestration

Reference:
- `backend/app/services/orion/site_profile/post_proposal.py`

Current `site_config`:
- there is no real match yet
- the work is split across:
  - `backend/app/services/orion/site_config/patch.py`
  - card summaries in `backend/app/services/orion/site_config/cards/*/summary.py`

Current reality:
- `patch.py` is the closest thing to a post-proposal stage, but it is proposal planning for the old patch family, not a normalized page/card post-proposal orchestrator

7. Proposal shaping

Reference:
- `backend/app/services/orion/site_profile/proposal.py`

Current `site_config`:
- `backend/app/services/orion/site_config/post.py`
- plus proposal-building helpers inside `backend/app/services/orion/site_config/patch.py`

This is the biggest naming problem in the package.

`post.py` is not a "post" stage. It is effectively the full proposal-to-write-payload mapper. That makes it the closest match to `site_profile/apply.py`, not `site_profile/post_proposal.py`.

Meanwhile `patch.py` contains proposal-shaping logic that should live in a dedicated `proposal.py`.

8. Apply/write boundary

Reference:
- `backend/app/services/orion/site_profile/apply.py`

Current `site_config`:
- `backend/app/services/orion/site_config/apply.py`
- plus write-side logic hiding in:
  - `backend/app/services/orion/site_config/post.py`
  - `backend/app/services/orion/site_config/patch.py`

Current reality:
- `apply.py` is too thin to be the real boundary
- `post.py` actually builds the write payload and calls `update_site_config`
- `patch.py` actually calls `patch_site_config`

So the file named `apply.py` is currently just a dispatcher, not the real write boundary

9. Card-local summary extraction

Reference:
- `backend/app/services/orion/site_profile/cards/*/summary.py`

Current `site_config`:
- `backend/app/services/orion/site_config/cards/*/summary.py`

This part already largely matches in shape:
- domain-local card folders
- one `contract.py` per card
- one `summary.py` per card
- registry-based dispatch

But the outputs still feed an older aggregate summary vocabulary rather than a cleaner `site_config` proposal summary contract.

## Import Structure Mismatches

The imports make the architectural drift obvious.

1. `site_profile/page_context.py` imports the actual owners it should depend on:

- `app.services.orion.admin_home.steps.site_profile`
- `app.services.orion.site_context`
- `app.services.orion.site_profile.summary_state`

`site_config/page_context.py` imports none of those equivalents.

That means `site_config` page context is still hardcoded locally instead of being assembled from the same ownership graph as `site_profile`.

2. `site_profile/decide.py` imports:

- `app.services.orion.site_profile.page_context.site_profile_decide_context_for_model`
- `app.services.orion.site_profile.cards.get_site_profile_card_fallback_answer`
- shared tiny text helpers only

`site_config/decide.py` imports:

- `app.services.orion.site_config.cards.get_site_card_contract`
- `app.services.orion.site_config.cards.get_site_card_fallback_answer`
- `app.services.orion.site_config.page_context.site_config_page_context_for_model`

But it does not import:

- `site_context`
- `summary_state`
- Admin Home step metadata
- a dedicated decide-context builder

So the imports show that `site_config/decide.py` is still assembling a narrower ad hoc model input instead of consuming a normalized page envelope.

3. `site_profile/post_proposal.py` is pure orchestration:

- card summary in
- merged summary out
- proposal out
- no DB session
- no write command imports

`site_config/patch.py` imports:

- `sqlalchemy.orm.Session`
- `app.services.site_config.commands.patch_site_config`
- site-config patch schemas
- patch conversion helpers

That means `site_config/patch.py` spans orchestration plus write concerns. If it matched `site_profile`, those imports would not exist there.

4. `site_profile/proposal.py` is pure proposal shaping.

`site_config/post.py` imports:

- `app.services.site_config.commands.update_site_config`
- `app.services.site_config.queries.get_site_config`
- concrete persistence DTOs like `SiteConfigUpdate`

That means `site_config/post.py` is really an apply/write module wearing the wrong filename.

5. The barrel names are asymmetrical.

Current exports:

- `site_profile`
  - `get_site_profile_context`
  - `decide_site_profile_route`
  - `propose_site_profile_post`
- `site_config`
  - `get_page_context`
  - `decide_site_route`
  - `propose_site_patch`

If `site_config` matched `site_profile`, the imports should read the same way:

- `get_site_config_context`
- `decide_site_config_route`
- `propose_site_config_post`
- `propose_site_config_from_summary`
- `apply_site_config_proposal`

6. Card package naming is still generic in `site_config`.

Current:
- `get_site_card_contract`
- `get_site_card_contracts`
- `get_site_card_fallback_answer`
- `summarize_site_card`

Reference:
- `get_site_profile_card_contract`
- `get_site_profile_card_contracts`
- `get_site_profile_card_fallback_answer`
- `summarize_site_profile_card`

The current `site_config` names are survivals from the old "site" domain naming. They are no longer symmetric with the multi-domain structure.

## Logic Boundary Mismatches

1. Page context ownership is too local in `site_config`

`backend/app/services/orion/site_config/page_context.py` hardcodes:

- page key
- title
- purpose
- page-level rules
- save shape

`site_profile/page_context.py` instead pulls:

- step metadata from `admin_home/steps/site_profile.py`
- shared site/domain context from `site_context.py`
- page-local cards and field catalog from card registry

`site_config` should do the same. Right now its page context is valid, but structurally isolated.

2. `site_config/decide.py` still uses an older mode family

Current `SiteDecisionMode` values in `backend/app/schemas/orion/site_config.py`:

- `create_summary`
- `update_summary`
- `answer_question`
- `confirm_summary`
- `save_card`
- `update_card`
- `out_of_scope`
- `off_topic`

Reference `SiteProfileDecisionMode` values in `backend/app/schemas/orion/site_profile.py`:

- `update_card`
- `answer_question`
- `save_card`
- `switch_card`
- `redirect_domain`
- `off_topic`

This is not cosmetic. It reveals two different routing models:

- `site_profile` is organized around card switching and domain redirection
- `site_config` is still organized around summary creation/update semantics from the older flow

Must change now:

- normalize the decision mode family to the `site_profile` set as closely as practical
- replace `out_of_scope` with explicit `switch_card` or `redirect_domain`
- remove `create_summary`, `update_summary`, and `confirm_summary` from the long-term public contract

Okay to keep temporarily:

- internal compatibility mapping from old modes to new modes while callers migrate

3. `patch.py` mixes four boundaries that should be separate

Today `backend/app/services/orion/site_config/patch.py` contains all of these:

- model prompt/schema for change planning
- current summary normalization
- diff/change object construction
- summary mutation after changes
- proposal shaping into a write payload
- patch-to-persistence conversion
- direct DB write via `patch_site_config_from_proposal()`

Those should be split into the same buckets `site_profile` now uses:

- `summary_state.py`
  - summary compaction
  - merge helpers
- `post_proposal.py`
  - orchestrate active-card summary plus merged summary plus proposal creation
- `proposal.py`
  - translate normalized summary state into an Orion `SiteConfig` proposal
- `apply.py`
  - translate Orion proposal into `SiteConfigUpdate` or transitional patch write

4. `post.py` has the wrong boundary entirely

`backend/app/services/orion/site_config/post.py` is currently the full write mapper and persistence caller.

That means the filename claims it is a proposal/post stage, but its behavior is actually apply.

That is the single clearest file-level mismatch with `site_profile`.

5. Summary outputs still use old aggregate vocabulary

`site_config` card summaries return `OrionSiteSummary`, which contains older aggregate fields such as:

- `logo_preference`
- `style_words`
- `color_preferences`
- `font_preference`
- `corner_style`

But the actual saved structure in `app/schemas/site_config.py` is grouped as:

- `identity`
- `brand`
- `theme`
- `seo_defaults`

This forces awkward remapping later.

Examples:

- `cards/branding/summary.py` extracts `site_name_font` but writes it back as `font_preference`
- `cards/theme/summary.py` extracts `primary_color` and `accent_color` but collapses them into `color_preferences`
- `cards/components/summary.py` returns no proposal-oriented grouped structure at all

This is the deepest reason `patch.py` became oversized: card outputs are not yet shaped close enough to the eventual save model.

6. `summary_state.py` exists in the right folder, but not yet as the real summary-state owner

`backend/app/services/orion/site_config/summary_state.py` is in the correct package and should stay there.

What belongs there now:

- compact summary normalization
- merge helpers for previous summary + active-card summary
- conversion helpers from model/card output into the canonical domain summary state
- tiny helpers for summary-state snapshots used by `decide.py` and `post_proposal.py`

What should stay out of it:

- model prompts and JSON schemas
- DB sessions and write commands
- `SiteConfigPatch` conversion
- theme derivation heuristics
- proposal DTO construction

7. Patch vs post-proposal boundary

What should move out of `patch.py` into a future `post_proposal.py`:

- `propose_site_patch()` orchestration itself
- `_patch_model_input()` concept, renamed and re-scoped to post-proposal orchestration
- `_change_from_output()` if patch/diff objects remain part of transitional UI metadata
- `_apply_change_to_summary()`
- `_summary_from_patch_data()`
- the creation of updated summary state after interpreting the admin message

What can remain patch-specific internally for a while:

- `OrionSitePatchChange`-style diff generation if the UI still needs explicit review rows
- `_site_config_patch_from_orion_patch()`
- `_legacy_site_patch_to_site_config_patch()`
- `_looks_like_site_config_patch()`
- `patch_site_config_from_proposal()` as a compatibility apply adapter

Clean long-term boundary:

- draft normalization
  - `summary_state.py`
- patch/diff planning for review UI
  - optional helper used by `post_proposal.py`, not the public primary stage
- proposal shaping
  - `proposal.py`
- apply/write
  - `apply.py`

## What Already Matches Well

1. Card folder structure is already close to the reference shape.

`backend/app/services/orion/site_config/cards/` already mirrors the same good pattern as `site_profile`:

- one folder per card
- `contract.py`
- `summary.py`
- domain-level `registry.py`

That structure should stay.

2. `summary_state.py` already exists in the correct domain package.

Unlike older mixed setups, the summary-state helper is already under:
- `backend/app/services/orion/site_config/summary_state.py`

That is the right home.

3. `apply.py` already exists as a dedicated top-level module.

It is too thin today, but the package already has the right file slot for a normalized apply boundary.

4. `page_context.py` already contains card list and field catalog logic.

Those are real page-context concerns and should stay in `page_context.py` once it is normalized to consume Admin Home metadata and `site_context`.

5. The write-target domain already has a clean grouped schema.

`backend/app/schemas/site_config.py` is already the correct save model baseline:

- `SiteIdentity`
- `SiteBrand`
- `SiteTheme`
- `SiteSeoDefaults`
- `SiteConfigUpdate`
- `SiteConfigPatch`

So the problem is not the persistence schema. The problem is the Orion layer sitting above it.

6. Admin Home already has a `site_config` step file.

`backend/app/services/orion/admin_home/steps/site_config.py` exists and has the right kind of metadata owner. `site_config/page_context.py` simply is not consuming it yet the way `site_profile` does.

## What Should Be Renamed

Must change now:

1. Schema names in `backend/app/schemas/orion/site_config.py`

Rename the old `OrionSite*` family to `OrionSiteConfig*` over time:

- `OrionSiteContext` -> `OrionSiteConfigContext`
- `OrionSiteContextData` -> `OrionSiteConfigContextData`
- `OrionSiteDecisionRequest` -> `OrionSiteConfigDecisionRequest`
- `OrionSiteDecision` -> `OrionSiteConfigDecision`
- `OrionSiteDecisionData` -> `OrionSiteConfigDecisionData`
- `OrionSiteSummary` -> `OrionSiteConfigSummary`
- `OrionSiteApplyRequest` -> `OrionSiteConfigApplyRequest`
- `OrionSiteProposal` -> `OrionSiteConfigProposal`

Transitional baggage that should eventually disappear entirely instead of just being renamed:

- `OrionSiteSummaryRequest`
- `OrionSiteSummaryData`
- `OrionSitePatchProposalRequest`
- `OrionSitePatchProposal`
- `OrionSitePatchProposalData`
- `OrionSitePatchApplyRequest`
- `OrionSitePatchChange`
- `OrionSiteProposalData`

2. Service function names

Rename to match `site_profile` symmetry:

- `get_page_context` -> `get_site_config_context`
- `decide_site_route` -> `decide_site_config_route`
- `propose_site_patch` -> `propose_site_config_post`
- `apply_site_proposal` -> `apply_site_config_proposal`
- `post_site_config_from_proposal` -> this is misnamed; split or rename based on new role

3. File names

- `backend/app/services/orion/site_config/post.py`
  - rename behavior, not just file, because this is actually apply mapping today
  - long-term split should produce:
    - `post_proposal.py`
    - `proposal.py`
    - `apply.py`
- `backend/app/services/orion/site_config/cards/__init__.py` export names
  - `get_site_card_*` -> `get_site_config_card_*`
  - `summarize_site_card` -> `summarize_site_config_card`

Okay to keep temporarily:

- compatibility re-exports in `__init__.py`
- schema-barrel aliases in `app/schemas/orion/__init__.py`

Future cleanup:

- remove old `OrionSite*` aliases after callers are migrated

## What Should Move

Must change now:

1. Move true post-proposal orchestration out of `backend/app/services/orion/site_config/patch.py`

Create:
- `backend/app/services/orion/site_config/post_proposal.py`

Move into it:
- orchestration that takes admin message + current summary + card key + current card draft
- active card summarization call
- summary merge/update logic
- proposal generation call
- transitional diff metadata generation if still needed

2. Move proposal shaping into its own file

Create:
- `backend/app/services/orion/site_config/proposal.py`

Move into it:
- `_theme_for_summary()`
- `_primary_font_for_summary()`
- any helper that turns normalized summary state into a save proposal
- long-term replacement for `_site_config_patch_payload()`

3. Move real apply logic into `backend/app/services/orion/site_config/apply.py`

`apply.py` should become the actual write boundary, not just a dispatcher.

It should own:
- load current persisted site config
- merge proposal with existing values where needed
- build `SiteConfigUpdate`
- call `update_site_config`
- optionally host a temporary `apply_site_config_patch_proposal()` adapter if legacy patch apply must remain

4. Move page metadata assembly onto the same ownership path as `site_profile`

In `backend/app/services/orion/site_config/page_context.py`:
- pull step metadata from `app.services.orion.admin_home.steps.site_config`
- pull CMS context from `app.services.orion.site_context`
- expose a dedicated `site_config_decide_context_for_model()` helper

5. Move summary merging into `summary_state.py`

Add to `backend/app/services/orion/site_config/summary_state.py`:
- canonical summary merge helper
- helper for compacting existing summary values
- helper for turning card-level summary into domain summary state

Okay to keep temporarily:

- patch compatibility conversion helpers near `apply.py` or in a small `legacy_patch.py`
- patch change rows as optional metadata attached to post-proposal responses

Future cleanup:

- once patch-specific UI is gone, remove the legacy patch conversion path completely

## What Should Stay

1. Keep `backend/app/services/orion/site_config/cards/` as the domain-local card home.

Do not abstract this into a cross-domain generic framework.

2. Keep `backend/app/services/orion/site_config/summary_state.py` in this package.

It is the right owner for summary-state normalization.

3. Keep `backend/app/services/orion/text.py` tiny.

`string_value()` and `string_list()` are true shared helpers.

Do not move domain-specific theme logic, patch logic, or routing heuristics into shared text or shared Orion utilities.

4. Keep write-target persistence in `backend/app/services/site_config/`.

The Orion layer should adapt into that service, not replace it.

5. Keep Admin Home step ownership in `backend/app/services/orion/admin_home/steps/site_config.py`.

`site_config/page_context.py` should consume it, not duplicate it.

6. Keep card-level contracts and card-level summaries separate.

That part already matches `site_profile` well.

## Ordered Migration Plan

1. Normalize names without breaking callers.

- Add `OrionSiteConfig*` schema names alongside existing `OrionSite*` aliases in `backend/app/schemas/orion/site_config.py`.
- Add compatibility exports in `backend/app/schemas/orion/__init__.py`.
- Rename service exports in `backend/app/services/orion/site_config/__init__.py` with compatibility aliases.

Why first:
- this reduces further drift immediately
- it lets the rest of the refactor read like `site_profile` even before old callers are removed

2. Make `page_context.py` consume the same owners as `site_profile`.

- import `site_config_step()` from `admin_home/steps/site_config.py`
- import `cms_context_for_model()` from `site_context.py`
- add `_parent_step_context()` equivalent
- add `site_config_decide_context_for_model()` equivalent
- rename `get_page_context()` to `get_site_config_context()` with compatibility alias

Why second:
- this fixes the page/domain ownership model before moving orchestration around it

3. Normalize decision modes and decision DTO shape.

- add `target_domain_key` to the site-config decision DTO
- move mode family toward:
  - `update_card`
  - `answer_question`
  - `save_card`
  - `switch_card`
  - `redirect_domain`
  - `off_topic`
- map old `out_of_scope` logic into `switch_card` or `redirect_domain`
- retire `create_summary`, `update_summary`, and `confirm_summary` from the long-term contract

Why third:
- it aligns the domain router before changing proposal flow

4. Expand `summary_state.py` into the real summary-state owner.

- keep compaction helpers
- add merge helpers
- add card-summary-to-domain-summary normalization
- keep it free of DB and proposal code

Why fourth:
- post-proposal orchestration needs a canonical summary state to target

5. Introduce `post_proposal.py` and make it the new canonical proposal stage.

Create:
- `backend/app/services/orion/site_config/post_proposal.py`

It should:
- call `summarize_site_config_card(...)`
- merge the summary state
- call `propose_site_config_from_summary(...)`
- return `(summary, proposal)` the same way `site_profile` does
- optionally attach transitional patch review metadata

Why fifth:
- this gives `site_config` the same public flow skeleton as `site_profile`

6. Introduce `proposal.py` and move proposal shaping there.

Create:
- `backend/app/services/orion/site_config/proposal.py`

Move theme/font/value-derivation logic there.

Why sixth:
- it gets proposal shaping out of the old patch file and restores clean boundaries

7. Convert `apply.py` into the actual write boundary.

- move payload construction from current `post.py` into `apply.py`
- have `apply.py` build `SiteConfigUpdate`
- call `update_site_config`
- keep a temporary patch adapter only if required

Why seventh:
- this makes `apply.py` mean the same thing in both domains

8. Replace the endpoint family.

In `backend/app/api/endpoints/orion/site_config.py`:
- add `POST /post-proposal`
- have it call `propose_site_config_post(...)`
- keep `/patch` temporarily as compatibility
- keep `/patch/apply` temporarily only if older callers still exist
- remove `/summary` once frontend moves over

Why eighth:
- this is the visible contract switch after internals are ready

9. Remove or quarantine legacy patch-only plumbing.

- reduce `patch.py` to compatibility wrappers or retire it entirely
- remove old `OrionSitePatch*` DTOs once callers are gone
- remove old `OrionSiteSummary*` endpoint DTOs once `/summary` is gone

Why last:
- avoids churn during the actual migration

## Direct File-by-File Recommendations

`backend/app/api/endpoints/orion/site_config.py`
- Must change now:
  - add `POST /post-proposal`
  - point it at the new canonical post-proposal service
- Okay to keep temporarily:
  - `/patch`
  - `/patch/apply`
- Future cleanup:
  - remove `/summary`
  - remove `/patch/apply`
  - remove `/patch`

`backend/app/schemas/orion/site_config.py`
- Must change now:
  - introduce `OrionSiteConfig*` names
  - normalize decision modes toward the `site_profile` family
  - add `target_domain_key`
  - create `OrionSiteConfigPostProposalRequest` and `OrionSiteConfigPostProposalData`
- Okay to keep temporarily:
  - old `OrionSite*` aliases
  - patch DTOs
- Future cleanup:
  - remove `summary` endpoint DTOs and patch DTOs

`backend/app/schemas/orion/__init__.py`
- Must change now:
  - export new `OrionSiteConfig*` names
- Okay to keep temporarily:
  - old `OrionSite*` names as aliases
- Future cleanup:
  - remove old aliases

`backend/app/services/orion/site_config/__init__.py`
- Must change now:
  - export `get_site_config_context`
  - export `decide_site_config_route`
  - export `propose_site_config_post`
  - export `propose_site_config_from_summary`
  - export `apply_site_config_proposal`
- Okay to keep temporarily:
  - compatibility aliases for old names
- Future cleanup:
  - remove old alias exports

`backend/app/services/orion/site_config/page_context.py`
- Must change now:
  - consume `admin_home/steps/site_config.py`
  - consume `site_context.py`
  - expose `site_config_decide_context_for_model()`
  - rename `get_page_context()` to `get_site_config_context()`
- Okay to keep temporarily:
  - current summary shape and field catalog concepts
- Future cleanup:
  - remove hardcoded page metadata duplication

`backend/app/services/orion/site_config/decide.py`
- Must change now:
  - switch to normalized decision modes
  - use a dedicated decide-context builder from `page_context.py`
  - support `redirect_domain` explicitly
- Okay to keep temporarily:
  - current card fallback answer registry pattern
- Future cleanup:
  - remove old summary-oriented mode handling

`backend/app/services/orion/site_config/summary_state.py`
- Must change now:
  - add canonical merge helpers
  - add card-summary normalization helpers
- Should stay:
  - compact summary helpers
- Should not gain:
  - DB logic
  - model prompts
  - proposal or apply code

`backend/app/services/orion/site_config/post_proposal.py`
- Must be added now
- Should mirror `site_profile/post_proposal.py`
- Own:
  - active-card summarization call
  - summary merge
  - proposal build
  - optional transitional patch review metadata

`backend/app/services/orion/site_config/proposal.py`
- Must be added now
- Own:
  - summary -> `OrionSiteConfigProposal`
  - theme/font/value derivation helpers
- Do not let it call DB commands

`backend/app/services/orion/site_config/apply.py`
- Must change now:
  - become the real write boundary
  - absorb payload-building behavior currently in `post.py`
- Okay to keep temporarily:
  - a patch-apply compatibility adapter
- Future cleanup:
  - drop patch adapter once old clients are gone

`backend/app/services/orion/site_config/post.py`
- Must change now:
  - stop being the hidden apply module
- Best outcome:
  - split its behavior into `proposal.py` and `apply.py`
- Future cleanup:
  - remove file entirely

`backend/app/services/orion/site_config/patch.py`
- Must change now:
  - stop being the primary public orchestration module
  - move summary/proposal orchestration into `post_proposal.py`
- Okay to keep temporarily:
  - legacy patch DTO conversion
  - patch compatibility apply helper
  - optional diff-generation helpers for transitional UI review
- Future cleanup:
  - remove once patch compatibility is no longer needed

`backend/app/services/orion/site_config/cards/__init__.py`
- Must change now:
  - rename exports to `get_site_config_card_*`
  - rename `summarize_site_card` to `summarize_site_config_card`
- Okay to keep temporarily:
  - alias old names
- Future cleanup:
  - remove old generic `site_card` naming

`backend/app/services/orion/site_config/cards/*/summary.py`
- Should stay in place
- Must change now:
  - ensure outputs normalize cleanly into a `site_config` summary state that maps directly to `identity`, `brand`, `theme`, and `seo_defaults`
- Biggest current issue:
  - several summaries still emit the older aggregate vocabulary instead of the final domain-oriented summary contract

`backend/app/services/orion/admin_home/steps/site_config.py`
- Should stay in place
- Must change in consumers, not here:
  - `site_config/page_context.py` should use it the same way `site_profile/page_context.py` uses `site_profile_step()`

`backend/app/services/orion/site_context.py`
- Should stay shared
- Must be consumed by `site_config/page_context.py`
- No need for a new shared framework here

`backend/app/services/orion/text.py`
- Should stay exactly small and shared
- Do not promote domain logic into it

`backend/app/services/site_config/commands.py`
- Should stay as the write target
- `update_site_config()` remains the full-save target
- `patch_site_config()` can remain temporarily for compatibility, but the normalized Orion path should converge on one canonical apply boundary above it

`backend/app/schemas/site_config.py`
- Should stay as the save-model source of truth
- Use it as the proposal mapping baseline
- Do not drag Orion-specific DTO semantics into this file
