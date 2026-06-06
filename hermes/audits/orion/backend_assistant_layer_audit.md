# Orion Backend Assistant Layer Audit

## Scope

This audit covers the Orion backend assistant/service layer on branch `feature/orion-site-profile-overhaul`, with emphasis on:

- `backend/app/api/endpoints/orion/`
- `backend/app/services/orion/`
- `backend/app/services/orion/site_profile/`
- `backend/app/services/orion/site_config/`
- `backend/app/services/orion/admin_home/`
- `backend/app/services/orion/pages/`
- `backend/app/schemas/orion/`
- supporting write-target services in `backend/app/services/site_profile/`, `backend/app/services/site_config/`, and `backend/app/services/cms_pages/`

I also compared the public endpoint shapes, internal workflow sequence, card ownership, schema boundaries, and the amount of real shared logic versus compatibility scaffolding.

## Executive Summary

The backend is moving in the right direction, but it is not yet one clean Orion template.

The best news: `site_profile` is now clearly the reference direction. It has a recognizable Orion flow in `backend/app/api/endpoints/orion/site_profile.py`: `GET /context`, `POST /decide`, `POST /post-proposal`, `POST /apply`. Its internals are also closer to the desired split: `page_context.py` owns page context, `decide.py` owns routing decisions, `cards/` own card contracts + summaries, `post_proposal.py` handles summary merge + proposal generation, and `apply.py` executes the write.

The bad news: the rest of the backend family has not fully caught up.

`site_config` still exposes an older mixed model. Its public API in `backend/app/api/endpoints/orion/site_config.py` still uses `/summary`, `/patch`, `/patch/apply`, and `/apply`, and its service layer still mixes card-step flow with legacy patch-style update behavior. It works, but it is not the same backend story as `site_profile`.

The second major problem is fake sharing. `backend/app/services/orion/site_context.py` is real shared domain-directory metadata, but several other patterns only look shared:

- `backend/app/services/orion/site_profile/_utils.py` is not truly shared; it already contains both site-profile and site-config compaction helpers.
- `backend/app/schemas/orion/__init__.py` is acting like a barrel for very different flows, but there is no normalized cross-domain contract underneath it yet.
- `backend/app/services/orion/admin_home/context_select.py` centralizes a lot of per-domain topic knowledge that will become painful as more domains arrive.

Third, there is visible transitional residue:

- `backend/app/services/orion/site_profile/summary.py` appears to be legacy, cardless summary-generation logic that is no longer on the main path.
- `site_config` still uses `offer_switch` while `site_profile` and `admin_home` use `offer_navigation`.
- `site_config` still names its public domain as `site` in schema classes and API meta/resource strings, while step/domain naming elsewhere is `site_config`.
- `backend/app/api/endpoints/orion/pages/contact.py` uses `GET /Context` with a capital C, which is a blunt signal that endpoint conventions are not standardized yet.

Bottom line: the backend is improved, and `site_profile` is the cleanest reusable seed. But the system is still a hybrid of two Orion eras. If more domains are added now without normalization, the codebase will copy naming drift, duplicate routing heuristics, and multiple incompatible workflow shapes.

## What Is Working

1. `site_profile` now has the right high-level workflow family.

`backend/app/api/endpoints/orion/site_profile.py` is the clearest expression of the intended Orion backend shape:

- `GET /context`
- `POST /decide`
- `POST /post-proposal`
- `POST /apply`

That is much closer to action/workflow endpoints than pseudo-CRUD.

2. `site_profile` has the healthiest internal ownership split.

The internal service layer is mostly sensible:

- `page_context.py` builds the domain/page envelope and model-facing context.
- `decide.py` decides what the message means and whether the UI should update draft state, switch cards, or redirect domains.
- `cards/*/contract.py` define per-card boundary rules.
- `cards/*/summary.py` extract active-card data only.
- `post_proposal.py` merges one-card summary output into cumulative summary state, then produces the final proposal.
- `proposal.py` maps summary state into a concrete `OrionSiteProfileProposal`.
- `apply.py` converts the proposal into the real write payload and calls the actual domain service.

That is the closest thing in the backend to a reusable Orion template.

3. Card ownership is mostly in the right place.

Both domains now keep card registries under the domain:

- `backend/app/services/orion/site_profile/cards/registry.py`
- `backend/app/services/orion/site_config/cards/registry.py`

That is a good boundary. The domain owns its card sequence, card contracts, fallback answers, and card summarizers.

4. `apply.py` for `site_profile` is cleanly write-oriented.

`backend/app/services/orion/site_profile/apply.py` does not try to rerun the assistant workflow. It:

- fetches current persisted state
- creates any starter pages through `_default_pages.py`
- merges metadata
- builds `SiteProfileUpdate`
- calls `app.services.site_profile.commands.update_site_profile`

That is the right backend boundary: assistant proposal in, real domain write out.

5. Admin Home is behaving like an actual setup-map assistant, not a fake editor.

`backend/app/services/orion/admin_home/decide.py` and `domain_context.py` are directionally correct. Admin Home is restricted to:

- answering questions about visible setup steps
- routing to step pages
- refusing to collect/edit configuration data itself

That is healthy shell behavior for the backend side.

6. The backend already contains one reusable pattern for template/page-specific domains.

`backend/app/services/orion/pages/contact/` is simpler than the card-heavy domains, but it shows a useful future pattern for page-template domains:

- domain-local context/query layer
- domain-local proposal generation
- domain-local apply command
- direct mapping to real CMS page writes

That pattern should survive, even if its endpoint naming needs cleanup.

## What Is Transitional or Legacy

1. `site_config` is still a transitional domain.

`backend/app/api/endpoints/orion/site_config.py` does not match the target family yet. It still exposes:

- `/summary`
- `/patch`
- `/patch/apply`
- `/apply`

That is a mix of card summarization, post-save patching, and direct apply. It is useful, but it is not the same story as `site_profile`.

2. `site_profile/summary.py` looks like an old pipeline that has been superseded.

`backend/app/services/orion/site_profile/summary.py` still contains a large, older summary-generation flow. But the active public path now goes through:

- `cards/*/summary.py`
- `post_proposal.py`
- `proposal.py`

`site_profile/__init__.py` no longer exports `summary.py`, and the endpoint layer does not call it. That makes `summary.py` transitional residue, not core architecture.

3. `site_config` still carries compatibility conversion logic that exposes backend drift.

`backend/app/services/orion/site_config/patch.py` contains a bridge from old flat patch payloads into grouped `SiteConfigPatch` shape:

- `_site_config_patch_from_orion_patch`
- `_looks_like_site_config_patch`
- `_legacy_site_patch_to_site_config_patch`

This is useful migration glue, but it is not clean core workflow logic. It exists because the public Orion shape and the real write shape are not aligned yet.

4. `site_config` naming is still from the older era.

Examples:

- endpoint file is `site_config.py`, but schemas are `OrionSite*`, not `OrionSiteConfig*`
- API resource strings are `admin.orion.site`, not `admin.orion.site_config`
- step/domain routing elsewhere uses `site_config`

That naming mismatch will absolutely confuse future domain authors.

5. Endpoint conventions are not standardized.

`backend/app/api/endpoints/orion/pages/contact.py` uses `@router.get("/Context")` instead of `/context`. That is not a deep bug, but it is an architecture smell: the Orion family is not enforcing a single endpoint vocabulary.

6. `backend/app/api/endpoints/orion/__init__.py` looks stale.

It exports only `admin_home` and `site_profile`, even though `site_config` and `pages/contact` clearly exist. That suggests the package surface is lagging behind actual backend structure.

## Boundary Problems

1. `site_profile` page context is cleaner than `site_config` page context because it is anchored to Admin Home step metadata.

`backend/app/services/orion/site_profile/page_context.py` pulls from `backend/app/services/orion/admin_home/steps/site_profile.py`. That is good: one step definition feeds page context.

`backend/app/services/orion/site_config/page_context.py` hardcodes its own page title, purpose, card story, and save shape locally instead of deriving from `admin_home/steps/site_config.py`. That means the system has two sources of truth for the same step.

2. Admin Home currently owns too much domain-topic knowledge.

`backend/app/services/orion/admin_home/context_select.py` contains a large hand-maintained topic registry with knowledge about:

- site profile fields
- site config fields
- header fields
- pages
- media
- footer
- contact page details

That is useful today, but structurally wrong long-term. It means Admin Home becomes the place where every domain’s vocabulary must be duplicated. As `header_nav`, `footer`, and more page-template flows grow, this file becomes a giant routing encyclopedia.

3. `site_config/decide.py` is still doing old-flow decision semantics.

`backend/app/services/orion/site_config/decide.py` still supports modes like:

- `create_summary`
- `update_summary`
- `confirm_summary`
- `update_card`
- `save_card`
- `out_of_scope`

That is muddled. A domain should not need both summary-era lifecycle language and card-era lifecycle language at once. `site_profile/decide.py` is much tighter.

4. `site_config` has no clean post-proposal layer equivalent.

`site_profile` has a clear middle boundary in `post_proposal.py`: take one message, update one card, merge summary, then generate full proposal.

`site_config` has no equally clear middle layer. Instead it splits across:

- card summary endpoint/service (`/summary` + card summarizers)
- patch planner (`/patch` + `patch.py`)
- proposal write mapper (`post.py`)
- compatibility apply wrappers (`apply.py`)

That is not one workflow. It is three partial workflows living side by side.

5. `_utils.py` is already a fake-shared dumping ground.

`backend/app/services/orion/site_profile/_utils.py` contains:

- real site-profile helpers
- generic string helpers
- site-profile summary compaction
- site-config summary compaction

That means it is no longer site-profile-local, but it also is not promoted to a deliberate shared module. That is exactly how accidental shared infrastructure starts.

6. Schema ownership is inconsistent with service ownership.

`backend/app/schemas/orion/site_profile.py` is aligned with the service flow.

`backend/app/schemas/orion/site_config.py` is not. It mixes:

- card-summary era DTOs
- old proposal DTOs (`OrionSiteProposal`)
- patch-specific DTOs (`OrionSitePatchProposal`)
- decision DTOs using older naming (`offer_switch`)

The schema file is telling the truth: `site_config` is not one settled workflow yet.

7. The write payload boundary in `site_config` is still too magical.

`backend/app/services/orion/site_config/patch.py` manufactures a patch proposal metadata payload, then later converts it into `SiteConfigPatch`. That means the decisive backend contract is hiding inside metadata instead of being a first-class domain DTO.

That makes the structure look cleaner than it really is.

## Standardization Recommendations

1. Adopt one explicit backend domain template for Orion.

Future workflow-heavy domains should converge on this shape:

- `context.py` or `page_context.py`
- `decide.py`
- `cards/` when the domain is card-based
- `post_proposal.py`
- `proposal.py`
- `apply.py`
- `schemas/orion/<domain>.py` using the same naming family as the service folder
- `api/endpoints/orion/<domain>.py` exposing the same public endpoint family

Public target flow for card/setup domains should be:

- `GET /context`
- `POST /decide`
- `POST /post-proposal`
- `POST /apply`

2. Use `site_profile` as the reference, but clean it further before copying it.

Before blessing it as the template:

- remove or archive `backend/app/services/orion/site_profile/summary.py`
- keep card-local summary engines as the only summary path
- keep `post_proposal.py` as the only merge/proposal orchestrator

3. Normalize `site_config` to the `site_profile` family.

Concretely:

- rename the workflow story from `site` to `site_config`
- replace `/summary` + `/patch` split with a `post_proposal`-style orchestrator
- preserve internal patch planning if needed, but stop making it the public shape
- rename `offer_switch` to `offer_navigation`
- decide whether `target_domain_key` belongs in `site_config` decisions; if cross-domain redirects are allowed, add it explicitly and match `site_profile`

4. Derive all page context from step metadata where possible.

`site_profile` already does this. `site_config` should do the same.

Recommendation:

- each domain page context builder should consume its `admin_home/steps/<domain>.py` definition
- step file owns title, route, short description, action label, high-level purpose, and visible step summary
- domain page-context file enriches that with card registry data and model-facing rules

That keeps Admin Home and domain pages in sync without hidden duplication.

5. Split true shared backend logic from fake shared logic.

Keep shared:

- `backend/app/services/orion/site_context.py` for canonical domain directory / routing vocabulary
- maybe a small `backend/app/services/orion/shared/text.py` for pure string/list normalization helpers
- maybe a tiny `backend/app/services/orion/shared/decision.py` for safe enum coercion helpers, if duplication becomes annoying

Do not keep shared:

- domain summary compaction helpers mixed into `_utils.py`
- cross-domain field catalogs that belong to one domain’s patch or proposal model
- per-domain topic heuristics centralized unless they are truly cross-domain directory metadata

6. Move Admin Home from domain-knowledge owner to domain-directory owner.

Admin Home should own:

- visible step order
- top-level route mapping
- global setup-map wording
- broad topic-to-step routing

Admin Home should not own rich per-domain topic dictionaries forever.

Better pattern:

- each domain exposes a compact topic map or routing hints
- Admin Home composes those hints rather than manually restating them all in `context_select.py`

7. Make write payload contracts explicit.

For each domain, `apply.py` should receive a first-class Orion proposal DTO whose structure already mirrors the real write path.

Right now `site_profile` does this fairly well.

`site_config` does not. Too much of the final write contract is hidden inside `patch.metadata["site_config_patch"]`.

That should become an explicit DTO or explicit proposal builder output, not metadata transport.

8. Standardize decision DTO vocabulary now.

Use one naming family across Orion:

- `card_key` = current active card
- `target_card_key` = another card on the same page
- `target_domain_key` = another domain/page family
- `offer_navigation` = UI may show a move/switch/go action
- `should_change_draft` = frontend should update in-memory draft

Retire `offer_switch`.

9. Standardize endpoint naming now.

Use lowercase and one family shape across all Orion endpoints:

- `/context`
- `/decide`
- `/post-proposal`
- `/apply`

Template/page domains that are not card-based can still use the same family where it makes sense, but should not invent casing or unrelated verbs.

## Proposed Target Backend File Shape

For setup/card domains such as `site_profile`, `site_config`, `header_nav`, and `footer`:

```text
backend/app/api/endpoints/orion/<domain>.py
backend/app/schemas/orion/<domain>.py
backend/app/services/orion/<domain>/
  __init__.py
  context.py                  # or page_context.py if the page envelope matters
  decide.py
  post_proposal.py
  proposal.py
  apply.py
  cards/
    __init__.py
    registry.py
    <card_key>/
      contract.py
      summary.py
      fallback.py             # optional if contract.py becomes too crowded
```

For page-template or page-instance domains such as `pages/contact`:

```text
backend/app/api/endpoints/orion/pages/<page_domain>.py
backend/app/schemas/orion/pages/<page_domain>.py
backend/app/services/orion/pages/<page_domain>/
  __init__.py
  context.py
  decide.py                   # only if conversational routing is needed
  post_proposal.py            # optional for multi-stage flows
  proposal.py
  apply.py
```

For true shared backend Orion infrastructure only:

```text
backend/app/services/orion/shared/
  text.py
  decision.py                 # optional
  domains.py                  # current site_context.py responsibility
```

Admin Home should stay separate:

```text
backend/app/services/orion/admin_home/
  __init__.py
  decide.py
  directory_context.py        # rename from domain_context.py if kept
  context_select.py           # shrink over time
  steps/
    registry.py
    <domain>.py
```

## Migration Order

1. Normalize naming first.

Do this before adding new domains:

- rename `OrionSite*` schema family to `OrionSiteConfig*` or otherwise align public/service/schema naming around `site_config`
- rename API meta/resource strings from `admin.orion.site` to `admin.orion.site_config`
- rename `offer_switch` to `offer_navigation`
- fix `pages/contact.py` `GET /Context` to `GET /context`

2. Remove or quarantine dead transitional files.

- confirm `backend/app/services/orion/site_profile/summary.py` is no longer needed
- remove it or relocate it to an archive path if you need temporary reference
- clean stale package exports such as `backend/app/api/endpoints/orion/__init__.py`

3. Make `site_config` consume Admin Home step metadata the way `site_profile` does.

- derive title/purpose/route/action label from `admin_home/steps/site_config.py`
- stop hardcoding duplicated step story inside `site_config/page_context.py`

4. Build a real `site_config/post_proposal.py`.

This is the key architecture move.

It should:

- accept admin message + current summary + active card + current card draft
- run only the active card summarizer
- merge card output into cumulative summary
- build a write-ready proposal or patch proposal through one explicit orchestrator

After that, the public endpoint can become `POST /post-proposal` instead of today’s split between `/summary` and `/patch`.

5. Make `site_config/apply.py` purely write-oriented.

- keep final mapping to `SiteConfigPatch` or `SiteConfigUpdate`
- stop relying on metadata as the main hidden write contract
- if two apply modes must remain, make them explicit DTOs, not compatibility guesses

6. Extract real shared helpers and push the rest back down.

- move pure text coercion helpers out of `site_profile/_utils.py`
- move domain-specific summary compaction back into each domain or into explicit domain-local helpers
- keep `site_context.py` only if it remains a true canonical domain directory

7. Shrink Admin Home topic duplication.

- let each domain publish compact routing/topic hints
- make `admin_home/context_select.py` assemble those hints rather than embedding every domain’s vocabulary directly

8. Only then add new domains like `header_nav`, `footer`, and richer `pages/*` assistant flows.

If you add them before steps 1-7, you will copy the drift.

## Risks If We Do Nothing

1. Future Orion domains will fork into incompatible families.

Some will copy `site_profile`.
Some will copy `site_config`.
Some will copy `pages/contact`.
Then Orion stops being a system and becomes a bag of related experiments.

2. Frontend/backend alignment will get worse, not better.

The frontend now wants a cleaner `context -> decide -> post-proposal -> apply` story. If the backend keeps both the old `summary/patch` story and the new `post-proposal` story, frontend cleanup will stall at the boundary.

3. Admin Home will become a domain-knowledge bottleneck.

Every new domain will require more hardcoded topic aliases and ownership mapping in `admin_home/context_select.py`, making the setup map harder to trust and harder to maintain.

4. Naming drift will leak into product behavior.

`site`, `site_config`, `offer_switch`, `offer_navigation`, `/Context`, `/context`, `proposal`, `patch`, and `post-proposal` are not harmless inconsistencies. They force both engineers and prompts to remember exceptions.

5. Metadata-based compatibility layers will turn into invisible infrastructure.

`site_config/patch.py` already hides important write-shape logic in metadata conversion. If that pattern spreads, debugging proposal/apply mismatches gets much harder.

## Direct Answers

### 1. Backend domain shape

Does the backend now have a clean repeatable Orion domain shape?

Not yet. `site_profile` does. Orion overall does not.

Where is it still inconsistent?

- `site_profile` uses `context -> decide -> post-proposal -> apply`
- `site_config` uses `context -> decide -> summary` plus separate `patch` and `apply` paths
- `pages/contact` uses `context -> summary -> proposal -> apply`
- decision DTO vocabulary differs (`offer_navigation` vs `offer_switch`)
- schema/domain naming differs (`site_profile` vs `site`/`site_config`)

What exact backend file pattern should future domains follow?

For card-based setup domains:

- endpoint file
- schema file
- `context.py/page_context.py`
- `decide.py`
- `post_proposal.py`
- `proposal.py`
- `apply.py`
- `cards/registry.py`
- `cards/<card>/contract.py`
- `cards/<card>/summary.py`

### 2. Site Profile shape

Is `site_profile` now the cleanest Orion backend domain?

Yes.

Is `page_context -> decide -> post_proposal -> apply` actually clean in code, or only partly there?

Mostly real, not fake. The shape is genuinely present in:

- `page_context.py`
- `decide.py`
- `post_proposal.py`
- `proposal.py`
- `apply.py`

What is still transitional or legacy in this domain?

- `backend/app/services/orion/site_profile/summary.py` looks like a superseded pre-card flow
- some heuristics still duplicate routing logic between `decide.py`, card fallback handlers, and Admin Home topic matching

### 3. Site Config comparison

Which parts of `site_config` are still structurally better than `site_profile`?

- its patch/apply bridge to `SiteConfigPatch` is explicit about real persisted grouped structures
- its card registry is complete and easy to extend
- its post-save patch use case is more concretely represented than in `site_profile`

Which parts of `site_profile` are now cleaner than `site_config`?

- cleaner public endpoint family
- cleaner decision vocabulary
- cleaner middle orchestration layer via `post_proposal.py`
- cleaner apply boundary
- cleaner use of Admin Home step metadata for page context

What should `site_config` eventually be normalized to?

The `site_profile` workflow family, while keeping domain-specific patch/planning internals hidden behind `post_proposal.py` and explicit proposal DTOs.

### 4. Admin Home relationship

Is `admin_home` correctly acting as the source of truth for global/domain/page context?

Partly.

It is the source of truth for visible step directory metadata.
It is not yet the clean source of truth for all page context, because `site_config/page_context.py` still duplicates its own step story.

Is `site_profile` inheriting the right things from Admin Home?

Yes. `site_profile/page_context.py` is using `admin_home/steps/site_profile.py` correctly.

Is there duplicated domain knowledge between Admin Home and Site Profile that should be consolidated?

Yes. Topic vocabulary and ownership clues are duplicated across:

- `admin_home/context_select.py`
- `site_profile/decide.py`
- card fallback handlers in `site_profile/cards/*/contract.py`

Admin Home should keep only top-level routing hints; deeper card/domain vocabulary should live with the domain.

### 5. Page context ownership

Is backend page context in the right place?

For `site_profile`, mostly yes.
For `site_config`, only partly.

Is any context still being assembled in the wrong layer?

Yes:

- `site_config/page_context.py` duplicates step ownership/purpose instead of deriving from Admin Home step metadata
- Admin Home is still assembling too much domain-specific topic knowledge centrally

What belongs in page context vs decide vs post_proposal?

Page context:

- stable step/page/domain description
- card catalog
- field catalog
- allowed values and domain boundaries
- model-facing instructions

Decide:

- classify user intent
- determine active/target card or domain
- determine whether frontend should update draft or offer navigation

Post proposal:

- run active-card summarizer
- merge with existing in-memory summary
- generate write-ready proposal DTO

### 6. Decide layer consistency

Does `decide.py` have a clean consistent responsibility?

`site_profile/decide.py`: mostly yes.
`site_config/decide.py`: only partly, because it still carries old summary-era decision states.

Are decision shapes aligned enough between domains?

No. They are similar, but not aligned enough.

Is there naming drift that should be normalized now?

Yes, immediately:

- `offer_switch` vs `offer_navigation`
- `site` vs `site_config`
- older mode names in `site_config` (`create_summary`, `confirm_summary`) vs cleaner card-oriented modes in `site_profile`

`card_key` vs `target_card_key` is actually good in `site_profile` and should become the standard everywhere.

### 7. Card system structure

Are cards owned in the right place?

Yes. Domain-local `cards/` ownership is correct.

Is the registry pattern clean and expandable?

Yes. Both registries are simple and workable.

Are card contracts, card summaries, and post-proposal orchestration aligned well enough?

For `site_profile`, yes.
For `site_config`, only partly, because summary and patch lifecycles are still split.

Is there duplicated logic between cards and domain-level files?

Yes:

- fallback topic/routing logic is duplicated between `decide.py` and per-card fallback functions
- page-context field catalogs re-derive card information instead of using a shared internal card metadata contract

### 8. Post-proposal/apply boundary

Is `post_proposal.py` doing the right job?

In `site_profile`, yes. It is the right orchestration layer.

Is `apply.py` only executing writes, or is it still doing too much transformation?

`site_profile/apply.py` is acceptable. It performs necessary mapping into the real domain write contract and page creation side effects.

`site_config/apply.py` is too thin to be the real boundary because the real transformation still lives in `post.py` and `patch.py`.

Is the final write payload shape clearly mapped to the real admin endpoint shape?

For `site_profile`, yes.
For `site_config`, only partly; too much depends on compatibility conversion from proposal metadata.

### 9. Schemas and DTO boundaries

Are `backend/app/schemas/orion/*` aligned cleanly with service-layer responsibilities?

`site_profile`: mostly yes.
`site_config`: not yet.
`admin_home`: yes, for its limited role.

Are request/response shapes too coupled to old flow assumptions anywhere?

Yes:

- `site_config` DTOs still reflect older summary/patch/apply split assumptions
- `OrionSiteProposal` vs `OrionSitePatchProposal` preserve legacy flow distinctions rather than one normalized domain conversation flow

Is there any schema drift that will make frontend/backend alignment harder?

Yes:

- `OrionSite*` naming for a `site_config` domain
- `offer_switch`
- separate summary/patch families instead of one standard post-proposal family

### 10. Shared vs fake-shared backend logic

What backend helpers are truly shared?

- `backend/app/services/orion/site_context.py` for canonical domain directory metadata
- small safe coercion helpers, if explicitly extracted

What files currently pretend to be shared but are really domain-specific?

- `backend/app/services/orion/site_profile/_utils.py`
- parts of `admin_home/context_select.py`
- legacy patch compatibility logic in `site_config/patch.py`

Is any old compatibility layer still lingering and making the structure look cleaner than it really is?

Yes:

- `site_profile/summary.py`
- `site_config` legacy patch conversion helpers
- stale endpoint package exports

### 11. Future domain readiness

Based on the current backend structure, what should future domains like `header_nav`, `footer`, `pages`, and `media` follow?

For setup/card domains like `header_nav` and `footer`, follow the `site_profile` family.

For template/page-instance flows, follow a simpler `context -> decide? -> post_proposal -> apply` family, closer to `pages/contact`, but with normalized endpoint names and DTO conventions.

What current backend patterns will become painful if copied forward?

- `site_config`’s split public workflow (`summary` + `patch` + `apply`)
- naming drift (`site` vs `site_config`)
- `offer_switch`
- Admin Home centralizing every domain’s vocabulary
- metadata-as-hidden-write-contract conversion layers
- stale/dead legacy assistant files remaining beside the new path
