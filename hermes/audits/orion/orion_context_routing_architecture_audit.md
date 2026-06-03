# Orion context and routing architecture audit

Branch audited: `feature/orion-site-profile-flow`
Repo: `joycerobins`
Scope audited only:
- `backend/app/services/orion/site_context.py`
- `backend/app/services/orion/admin_home/`
- `backend/app/services/orion/site_config/`
- `backend/app/services/orion/site_profile/`

## Executive summary

The core problem is not that Orion lacks enough context metadata. It is that ownership metadata currently lives in too many layers, with different names, different scopes, and different shapes.

Right now Orion has four competing routing systems:

1. A global domain/topic map in `site_context.py`
2. Admin-home step routing in `admin_home/topic_hints.py` and `admin_home/steps/*`
3. Page-local routing in `site_config/page_context.py`
4. Card-local out-of-scope maps and fallback answer logic in each card contract

That is why Site Config worked as a first card iteration, but also exposed the deeper problem: the architecture currently routes by repeated local heuristics instead of by one authoritative ownership model.

Bottom line:
- Global domain/topic ownership should live in one shared Orion context module, not in `admin_home` and not in individual cards.
- `page_context.py` should own page/step metadata and page-local card routing, not global CMS ownership.
- `card/contract.py` should own only positive in-scope card contracts.
- Cards should not define repeated out-of-scope maps.
- `decide.py` should emit one normalized routing shape across admin home, page-level flows, and card-level flows.
- Site Profile should not continue with its current whole-step `decide/summary/proposal` shape; it should be rebuilt card-first on top of the shared routing/context system before more behavior is added.

## High-confidence current observations

### 1. `site_context.py` is the right idea, but it is not yet the system of record
`backend/app/services/orion/site_context.py` defines:
- `CMS_DOMAINS`
- `CMS_TOPIC_ROUTES`

That is directionally correct, but today it appears effectively unintegrated. The audited Orion flows do not use it as the routing authority.

Instead:
- `admin_home/decide.py` uses its own `_topic_from_message()` and `ADMIN_HOME_TOPIC_HINTS`
- `site_config` cards carry their own `OUT_OF_SCOPE` maps
- `site_profile` cards carry their own `OUT_OF_SCOPE` maps

So the shared map exists, but the behavior still comes from local duplication.

### 2. Naming is drifting across layers
There are already several names for the same conceptual area:
- global domain key: `site_config`
- admin_home step key: `site_identity`
- site_config page context page key: `site_identity_theme`
- admin_home route/action text: `Site Identity & Theme`

The same kind of drift exists elsewhere:
- `header_nav` in `site_context.py`
- `header` in `admin_home`
- `contact_page` in `site_context.py`
- `pages` as a broad admin step even though page-specific subdomains exist

This is the biggest immediate architecture risk. If Orion is supposed to produce stable routing/training/eval data, it cannot have three valid names for the same destination.

### 3. Site Config proved the card pattern, but still mixes card-native runtime with legacy step-level contracts
What Site Config got right:
- explicit card registry in `site_config/cards/registry.py`
- per-card contracts
- per-card summary extraction
- page context that lists cards and card controls
- apply/post separation from decision/summarization

What is still transitional:
- `OrionSiteSummary` is still a legacy step-wide shape, not a card-native summary shape
- `site_config/decide.py` still carries old modes like `create_summary`, `update_summary`, `confirm_summary`, while the active flow is really `update_card`, `answer_question`, `save_card`, `out_of_scope`
- card contracts repeat global/page routing knowledge in `OUT_OF_SCOPE`
- fallback answer logic is duplicated in each card
- card summaries map card-native data back into old aggregated fields, which is lossy

Example of lossy shape drift:
- branding summary writes `site_name_font` into `OrionSiteSummary.font_preference`
- theme summary writes `primary_color` / `accent_color` into `OrionSiteSummary.color_preferences`

That makes runtime behavior work, but it weakens future training/eval quality because the emitted artifacts no longer faithfully represent the active card contract.

### 4. Site Profile is only partially rebuilt and is currently split across two architectures
`site_profile/cards/registry.py` and the three new card contracts point toward the new architecture.

But `site_profile/page_context.py`, `site_profile/decide.py`, `site_profile/summary.py`, and `site_profile/proposal.py` are still fundamentally whole-step oriented.

Symptoms:
- `site_profile/page_context.py` returns a whole-step `OrionSiteProfileContext`, not a page/card context comparable to Site Config
- `site_profile/decide.py` has no active-card input and no card routing output
- `site_profile/summary.py` generates a whole proposal draft directly from the step, instead of summarizing one active card at a time
- the new card registry is not yet the runtime center of gravity

If Site Profile continues from this split state, it will repeat Site Config’s transitional mistakes and add a second inconsistent routing system.

### 5. Admin Home currently owns knowledge that should come from the shared global map
`admin_home/topic_hints.py` hardcodes topic ownership for logo, colors, fonts, seo, navigation, images, uploads, etc.

That duplicates the purpose of `site_context.py`.

Admin Home should not be the source of truth for what the CMS owns. It should be a consumer of the shared ownership map plus a presenter of visible steps.

## The architecture Orion should converge to

Use three explicit ownership layers.

### Layer 1: Global Orion domain context
Owns CMS-wide domain/topic ownership.

Recommended responsibility:
- canonical domain keys
- domain titles/purposes
- canonical topic keys
- aliases for those topics
- owning domain/page key for each topic
- optional step key / admin route metadata for cross-page routing

This is the system of record for:
- “what part of the CMS owns this topic?”
- “if the active card does not own this, where does it go?”
- “what page should admin_home mention for this topic?”

This should be a shared Orion module, not an admin_home module.

Practical answer: keep it in a shared file such as `backend/app/services/orion/site_context.py` for now, or rename later to something clearer like `backend/app/services/orion/context/global_context.py`. But conceptually it belongs in shared Orion infrastructure.

### Layer 2: Page context
Owns one admin page/step.

Recommended responsibility:
- canonical `page_key`
- canonical `domain_key` or `step_key`
- title/purpose/route
- ordered cards on that page
- page-local topic-to-card ownership
- page-local aliases/switch targets
- page-level allowed actions/modes
- page-level explanation text for the model/UI

This is the system of record for:
- “which cards exist on this page?”
- “which card owns topic X on this page?”
- “when a request is out of active-card scope but still in-page, which card should it switch to?”

### Layer 3: Card contract
Owns only active-card scope.

Recommended responsibility:
- `card_key`
- title/purpose
- positive allowed fields
- required fields
- field help
- field aliases / extraction hints for its own fields only
- allowed card-local actions
- optional card-local normalization rules
- optional card-local summary schema

This is the system of record for:
- “what can this active card change?”
- “which fields are missing for this card?”
- “how should the model understand only this card’s scope?”

It should not own broader routing maps.

## Direct answers to the requested questions

## 1. What should the final Orion context architecture be?

A three-tier ownership stack:

1. Global domain context
   - Canonical CMS domains/pages/topics
   - Cross-page routing ownership
   - Shared topic aliases

2. Page context
   - One page/step definition
   - Visible cards on that page
   - In-page topic-to-card ownership
   - Page-level allowed actions

3. Card contract
   - Positive in-scope card fields only
   - Card extraction/help rules only

Then all `decide.py` modules should emit a shared routing payload that references those canonical keys.

Recommended conceptual tree:

```text
backend/app/services/orion/
  context/
    global_context.py        # or keep current site_context.py as this role
    routing_types.py         # optional shared enums/helpers

  admin_home/
    page_context.py          # presents visible steps
    decide.py                # uses global_context + page_context
    steps/

  site_profile/
    page_context.py          # page metadata + cards + in-page topic ownership
    decide.py                # page/card router only
    cards/
      registry.py
      site_type/
        contract.py
        summary.py
      starter_pages/
        contract.py
        summary.py
      assets/
        contract.py
        summary.py
    proposal.py              # card summaries -> saved proposal
    apply.py

  site_config/
    page_context.py
    decide.py
    cards/
      registry.py
      branding/
        contract.py
        summary.py
      typography/
        contract.py
        summary.py
      theme/
        contract.py
        summary.py
      components/
        contract.py
        summary.py
      seo/
        contract.py
        summary.py
    proposal.py or post.py
    patch.py
    apply.py
```

## 2. Should global CMS domain/topic ownership live in `site_context.py`, `admin_home`, or somewhere else?

It should live in a shared Orion context module.

Short answer:
- yes to `site_context.py` if that file is repurposed as the canonical shared context source
- no to `admin_home`

Reason:
- `admin_home` is a consumer/presenter of setup structure, not the owner of CMS-wide routing truth
- cards and page routers also need the same ownership map
- future steps like header/pages/footer/contact will need the same source

So the ownership map belongs in shared Orion infrastructure. The current `site_context.py` is the right place conceptually, though I would consider renaming it later because it is broader than “site”.

## 3. What should `page_context.py` own?

`page_context.py` should own page-scoped context only.

It should own:
- canonical page key
- canonical domain key / step key
- page title/purpose/route
- ordered cards
- per-card labels and progression info
- page-local topic ownership map
- page-local topic aliases
- page-level rules for answer/switch/save/update
- model-facing compact page context

It should not own:
- CMS-wide topic ownership for unrelated pages
- repeated global out-of-scope routing rules
- persistence proposal/apply schemas unless those are genuinely page-wide and stable

In the current codebase, `site_config/page_context.py` is the closest to the right direction because it already describes cards and page rules.

What is still missing there:
- a canonical page-local topic map that decides ownership between `branding`, `typography`, `theme`, `components`, and `seo`
- canonical page/domain naming alignment with admin_home and global context

## 4. What should `card/contract.py` own?

Only positive in-scope card ownership.

It should own:
- `card_key`
- title
- purpose
- allowed fields
- required fields
- field help
- local extraction hints for those allowed fields
- card-local allowed modes/actions
- optional card-local missing-field rules

It should not own:
- global topic ownership
- cross-page routing
- repeated out-of-scope topic maps for every other page/card
- duplicated fallback explanations for every foreign topic

A card contract should answer:
- “what do I own?”
not
- “who owns every other thing in Orion?”

## 5. Should cards define out-of-scope maps, or only positive in-scope ownership?

They should define only positive in-scope ownership.

This is the most important design recommendation in the audit.

Why:
- repeated `OUT_OF_SCOPE` maps are the main source of routing drift
- they duplicate knowledge already intended for `site_context.py`
- they force every card to know about every other page and future domain
- they make additions expensive: adding one new domain means touching many unrelated cards
- they pollute training/eval data because out-of-scope results become dependent on whichever card happened to answer

Instead:
- card contract says what it owns
- page context resolves whether another card on the same page owns the topic
- global context resolves whether another page/domain owns the topic

That gives a clean routing cascade:
1. If topic is in active card fields -> active card update/help
2. Else if topic is owned by another card on current page -> in-page switch suggestion
3. Else if topic is owned by another page/domain -> cross-page route suggestion
4. Else -> unknown/off-topic

## 6. What should `decide.py` output shape look like for consistent routing and future training/eval data?

It should be one shared, normalized routing shape across admin_home, site_config, and site_profile.

Recommended shape:

```json
{
  "intent": "update_card|answer_question|save_card|switch_card|route_page|off_topic|unknown",
  "scope": {
    "level": "card|page|domain|external",
    "topic_key": "string|null",
    "field_keys": ["string"],
    "owner_page_key": "string|null",
    "owner_card_key": "string|null"
  },
  "current": {
    "page_key": "string|null",
    "card_key": "string|null"
  },
  "target": {
    "page_key": "string|null",
    "card_key": "string|null",
    "step_key": "string|null",
    "route": "string|null"
  },
  "ui": {
    "offer_switch": false,
    "offer_route": false,
    "action_label": "string|null"
  },
  "draft": {
    "should_change_draft": false,
    "operation": "none|create|patch|confirm"
  },
  "answer": "string|null",
  "reason_key": "string|null",
  "confidence": "low|medium|high"
}
```

Key design rules:
- stable English enum values only
- `reason_key` should be short and machine-stable, not a prose essay
- `topic_key`, `page_key`, and `card_key` must be canonical keys from the shared context system
- `intent` should describe user intent
- `draft.operation` should describe state mutation behavior
- `scope.level` should describe where ownership was resolved

This is far better for future training/eval than the current mix of:
- `mode`
- `operation`
- `target_card_key`
- `target_step_key`
- page-specific booleans like `offer_route` vs `offer_switch`

Those fields can still exist in response adapters if the frontend wants them, but the underlying model-facing decision artifact should be normalized.

## 7. How should `admin_home` use the global context map?

`admin_home` should use the global context map as its topic ownership source.

Recommended behavior:
- `admin_home/steps/*` or its registry still defines visible step order and route labels
- `admin_home/page_context.py` presents those visible steps
- `admin_home/decide.py` asks the global context map: “what page/domain owns this topic?”
- then it asks the step registry: “is that owner visible here, and what route/action label should I show?”

So admin_home should stop hardcoding broad topic ownership in `topic_hints.py`.

Better split:
- global context owns topic -> owner mapping
- admin_home owns visible-step presentation and generic map-level explanation text

`topic_hints.py` can still exist if it becomes purely admin-home phrasing/help copy, but not ownership truth.

## 8. How should Site Profile be implemented so we do not repeat the mistakes from Site Config?

Site Profile should be completed as a fully card-native page, not as a whole-step draft generator with card metadata bolted on.

That means:

1. Make `site_profile/page_context.py` page-native
   - add canonical `page_key`
   - add ordered cards from `cards/registry.py`
   - add page-local topic -> card ownership
   - add page rules similar to Site Config

2. Rebuild `site_profile/decide.py` to accept active card context
   - input should include `card_key`, `current_card_draft`, optional `saved_card_values`
   - output should use the normalized routing shape
   - routing should resolve through card -> page -> global ownership

3. Add per-card summary modules
   - `site_type/summary.py`
   - `starter_pages/summary.py`
   - `assets/summary.py`

4. Treat proposal generation as a later composition step
   - card summaries should stay card-native
   - proposal builder should compose confirmed card data into `OrionSiteProfileProposal`

5. Keep page-wide persistence logic separate
   - `proposal.py` = compose confirmed page data into save payload
   - `apply.py` = persistence adapter only

6. Do not let Site Profile cards write repeated cross-page ownership maps
   - use page/global routing instead

The key discipline: Site Profile should not jump straight from raw message to full site-profile proposal during the active editing flow. That was acceptable for the previous step-oriented architecture, but it is the wrong center of gravity for the new card system.

## 9. What should we keep from the Site Config implementation?

Keep these parts:

1. Card registry pattern
   - `site_config/cards/registry.py`
   - explicit order and one module per card

2. Per-card contract modules
   - each card clearly declares positive field ownership

3. Per-card summary modules
   - card-scoped extraction is the right runtime unit

4. Page context that lists cards
   - `site_config/page_context.py` is the best current hint of the intended architecture

5. Separation between routing, summarization, and persistence
   - `decide.py`
   - card `summary.py`
   - `apply.py` / `post.py`
   - keep those concerns separate

6. Compatibility layer idea in apply/post/patch
   - translating Orion card/page outputs into existing saved schemas is fine
   - adapters are good
   - they just should not define routing truth

7. Model metadata capture
   - storing `model_status`, `model_input`, provider/model metadata is useful for debugging and eval

## 10. What should we change before continuing Site Profile?

Change these first, before adding more Site Profile behavior:

### Must change now

1. Establish canonical keys
   Pick one canonical vocabulary and use it everywhere.

Suggested direction:
- page/domain key: `site_profile`, `site_config`, `header`, `pages`, `assets`, `footer`, `contact_page`
- if UI wants different titles, titles can differ, keys should not

Specifically stop mixing:
- `site_identity`
- `site_identity_theme`
- `site_config`

2. Make shared global context authoritative
   Move topic ownership truth into the shared global context module and make page/admin routers consume it.

3. Remove card-owned out-of-scope maps as the routing source
   Cards can temporarily keep local fallback copy if needed, but ownership resolution should stop depending on `OUT_OF_SCOPE`.

4. Rebuild Site Profile `page_context.py`
   It should become page/card context, not a whole-step proposal schema holder.

5. Rebuild Site Profile `decide.py`
   It should be card-aware and produce the same normalized routing artifact you want Site Config to converge toward.

### Should change soon after

6. Separate card-native summaries from legacy aggregate summary models
   Avoid losing card semantics by forcing them back into old step-wide summary fields too early.

7. Normalize admin_home to consume shared context
   Replace ownership duplication in `topic_hints.py`.

8. Rename or refactor stale mode enums
   In Site Config, old modes like `create_summary` / `update_summary` / `confirm_summary` no longer describe the real runtime very well.

## Detailed recommendations by file area

## `backend/app/services/orion/site_context.py`

Recommended final role:
- canonical shared Orion domain/topic ownership source

What to change conceptually:
- make keys canonical and shared with admin_home/page contexts
- add topic aliases in structured form instead of relying on ad hoc message heuristics everywhere
- add route metadata or owner page keys if needed
- make other modules consume this instead of duplicating ownership rules

What not to do:
- do not let this become another prose-only reference file that runtime ignores

## `backend/app/services/orion/admin_home/`

Recommended final role:
- setup-map presentation layer
- route explainer and step chooser

What to keep:
- visible step registry and action labels
- home-specific welcome/help behavior

What to change:
- `topic_hints.py` should not be the ownership source
- `decide.py` should resolve topics via shared global context
- step keys should align with page/domain keys

## `backend/app/services/orion/site_config/`

Recommended final role:
- example implementation of the card-native page architecture

What to keep:
- registry
- per-card contracts
- per-card summaries
- page context shape direction
- persistence adapters

What to change:
- remove repeated card out-of-scope routing authority
- introduce page-local topic map
- normalize decision schema
- stop relying on legacy aggregate summary semantics as the primary artifact

## `backend/app/services/orion/site_profile/`

Recommended final role:
- second card-native page built on the cleaned shared routing system

What to keep:
- the three card boundaries are good
- `site_type`, `starter_pages`, `assets` is a sensible first split

What to change:
- do not keep the current whole-step `decide/summary/proposal` flow as the core runtime
- make the card registry the runtime center
- add per-card summary modules
- make page context card-aware
- compose proposal from confirmed card summaries after card flow, not during it

## Exact mistakes to avoid while building Site Profile

1. Do not let cards own repeated knowledge of other pages.
2. Do not invent another step-specific decision schema unrelated to Site Config.
3. Do not keep multiple names for the same destination.
4. Do not make page context double as persistence proposal context.
5. Do not collapse card-native outputs too early into a lossy legacy summary shape.
6. Do not let admin_home keep a second topic routing map.

## Practical staged plan

### Stage 1: stabilize shared routing vocabulary
Before more Site Profile work:
- choose canonical page/domain keys
- make `site_context.py` authoritative
- define normalized routing output shape

### Stage 2: align admin_home and site_config to that vocabulary
- admin_home consumes shared ownership map
- site_config page context adds explicit page-local topic ownership
- site_config decide uses card -> page -> global cascade

### Stage 3: rebuild Site Profile on the same contract
- page context becomes card-native
- decide becomes active-card-aware
- add per-card summary modules
- compose proposal only after card confirmation

### Stage 4: only then expand more Orion domains
- header
- pages
- footer
- contact_page

## Keep vs change summary

### Keep
- card registry pattern
- per-card contracts
- per-card summaries
- page-level context concept
- apply/post/patch as persistence adapters
- captured model metadata

### Change now
- shared canonical naming
- global ownership source of truth
- page-local routing ownership in page_context
- cards to positive ownership only
- one normalized decision output shape
- Site Profile rebuilt as truly card-native

## Bottom-line recommendation

Do not continue Site Profile from the current split architecture.

First, promote shared context/routing to a real system:
- global context owns CMS domains/topics
- page context owns cards and in-page ownership
- card contracts own only positive in-scope fields
- decide output is normalized across pages

Then rebuild Site Profile directly on that system.

If you do that, Site Config becomes a useful prototype.
If you do not, Site Profile will harden the current duplication and make later cleanup much more expensive.
