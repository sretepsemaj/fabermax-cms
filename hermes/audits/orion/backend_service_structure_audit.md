# Backend service structure audit

## Scope

Reviewed with focus on backend service layout, Orion workflow boundaries, and naming consistency:

- `backend/app/services/`
- `backend/app/services/orion/`
- `backend/app/services/orion/site/`
- `backend/app/services/orion/site_profile/`
- `backend/app/services/orion/pages/contact/`
- `backend/app/services/site/`
- `backend/app/services/site_profile/`
- `backend/app/services/cms_pages/`
- `backend/app/services/assets/`
- `backend/app/api/endpoints/admin/`
- `backend/app/api/endpoints/orion/`
- `backend/app/schemas/`
- `backend/app/schemas/orion/`

## Executive summary

Short version: the repo already has the right high-level instinct: domain-first folders, Orion separated from persistence services, and private helpers often marked with `_*.py`.

The biggest remaining problem is not folder count. It is naming drift.

Today the backend mixes three patterns:

1. normal CRUD/persistence services (`commands.py`, `queries.py`)
2. Orion workflow-stage services (`capabilities`, `summary`, `decide`, `proposal`, `apply`, `patch`)
3. transitional wrappers that still use CRUD names even when the file is really doing workflow work

That drift is already visible in:

- `backend/app/services/orion/site/queries.py` — not really “queries”; it contains capabilities + summary/model orchestration
- `backend/app/services/orion/site/commands.py` — not really “commands”; it mostly builds a proposal, plus apply logic
- `backend/app/services/orion/site/catalog.py` — effectively internal-only support data, but named as if public
- `backend/app/services/orion/site_profile/queries.py` — now just a compatibility barrel that re-exports `capabilities`, `decide`, and `summary`
- `backend/app/api/endpoints/orion/__init__.py` — exports only `site_profile`, which no longer matches package reality

My bottom-line recommendation:

- Keep normal domain services on the CRUD pattern.
- Keep Orion services on a stage-based pattern.
- Use `_*.py` consistently for private helpers and internal catalogs/mappings/prompts.
- Avoid introducing shared `_shared/` folders until at least two Orion domains need multiple shared helper modules.
- Prove the final Orion stage pattern on Pages first, then normalize Site and Site Profile to match.

## Current observations

### What is already working well

#### 1. Domain-first folder layout is good

The top-level split is directionally strong:

- `services/site/`
- `services/site_profile/`
- `services/cms_pages/`
- `services/assets/`
- `services/orion/site/`
- `services/orion/site_profile/`
- `services/orion/pages/contact/`

That gives you a usable backbone for future domains like:

- `services/orion/pages/home/`
- `services/orion/pages/content/`
- `services/orion/assets/`
- `services/orion/navigation/`
- `services/orion/footer/`
- `services/orion/launch/`

#### 2. Normal domain services already show the target pattern

The clearest normal-domain packages are:

- `backend/app/services/cms_pages/`
- `backend/app/services/assets/`

Why they work:

- public entrypoints are obvious: `commands.py`, `queries.py`
- private helpers are easy to spot: `_payloads.py`, `_paths.py`, `_serializers.py`, `_templates.py`, `_normalizers.py`, `_policies.py`
- persistence logic stays in the domain package
- helper names describe narrow responsibilities

`backend/app/services/site/` is also clean, just much smaller.

#### 3. Orion is already separated from persistence

This is an important architectural win.

Examples:

- `app.services.orion.site.commands` uses `app.services.site.commands.update_site_settings`
- `app.services.orion.site.commands` uses `app.services.site.queries.get_site_settings`
- `app.services.orion.site_profile.commands` uses `app.services.site_profile.commands.update_site_profile`
- `app.services.orion.pages.contact.commands` uses `app.services.cms_pages.commands.update_admin_page_db`

That separation is worth preserving:

- Orion should plan, summarize, decide, propose, and patch
- domain services should persist and serialize

### Where the structure is transitional

#### 1. `services/orion/site/` is logically good but semantically mislabeled

Current files:

- `commands.py`
- `queries.py`
- `decide.py`
- `patch.py`
- `catalog.py`

What the files really do:

- `queries.py` contains both capability construction and summary/model orchestration
- `commands.py` contains proposal-building logic and apply/persistence logic
- `catalog.py` is internal support data for the workflow

This is the clearest example of a package that wants to be stage-based but still carries CRUD-era names.

#### 2. `services/orion/site_profile/` is closer to the target, but still half-migrated

Current files:

- `capabilities.py`
- `summary.py`
- `decide.py`
- `commands.py`
- `pages.py`
- `_utils.py`
- `queries.py`

What is odd here:

- `queries.py` is now just a compatibility re-export layer, not a real query module
- `commands.py` still mixes proposal-building and apply logic
- `pages.py` is a side-effect/persistence support module, not a workflow stage
- helper utilities in `_utils.py` are shared across site profile and site, but still live under `site_profile/`

That last point is the biggest hidden coupling. `orion/site/*` imports `site_profile/_utils.py`, which makes Site depend on Site Profile internals.

#### 3. `services/orion/pages/contact/` is cleanly scoped but still incomplete as a reusable pattern

Current files:

- `queries.py`
- `commands.py`

It is compact and easy to understand, but it has not yet proven the full Orion routine because it currently lacks:

- `decide.py`
- a real model-backed `summary.py`
- internal support modules like `_prompts.py`, `_mapping.py`, or `_catalog.py`

So Contact is a good pilot domain, but not yet evidence that every Orion page domain should be normalized all at once.

#### 4. Schema organization is improving, but imports still rely on a broad barrel

The folder split is good:

- `backend/app/schemas/orion/shared.py`
- `backend/app/schemas/orion/site.py`
- `backend/app/schemas/orion/site_profile.py`
- `backend/app/schemas/orion/pages/contact.py`

But many files still import through:

- `from app.schemas.orion import ...`

That is convenient, but it means the package barrel is still the aggregation hotspot.

This is acceptable for now, but it reinforces why service modules need especially clear naming: schema imports are already broad, so service paths should carry more semantic signal, not less.

#### 5. Endpoint packages are domain-aligned, but exports are stale

`backend/app/api/endpoints/orion/` is structurally good:

- `site.py`
- `site_profile.py`
- `pages/contact.py`

But `backend/app/api/endpoints/orion/__init__.py` only exports `site_profile`, which is plainly stale and should either be normalized or removed as a public package surface.

## Direct answers

### 1. What service folders currently have the cleanest structure?

Best current normal-domain structures:

1. `backend/app/services/cms_pages/`
2. `backend/app/services/assets/`
3. `backend/app/services/site/`

Why:

- clear public-vs-private split
- `commands.py` / `queries.py` mean what they say
- private helpers already follow `_*.py`
- persistence ownership is obvious

Best current Orion-domain structure:

- `backend/app/services/orion/site_profile/`

It is the closest to the desired workflow-stage pattern because it already has separate `capabilities.py`, `summary.py`, and `decide.py`.

However, it is not fully clean yet because `commands.py`, `pages.py`, and `queries.py` still reflect transitional naming.

### 2. Where is the structure inconsistent or likely to become confusing?

Highest-risk inconsistencies:

1. `backend/app/services/orion/site/`
   - stage-based behavior hidden behind CRUD names
2. `backend/app/services/orion/site_profile/queries.py`
   - a fake `queries.py` that only re-exports other modules
3. `backend/app/services/orion/site_profile/_utils.py`
   - shared helper code living inside one domain and imported by another domain
4. `backend/app/services/orion/site/catalog.py`
   - internal-only support data not marked private
5. `backend/app/services/orion/site_profile/pages.py`
   - name does not clearly say whether this is workflow planning, page provisioning, or persistence support
6. `backend/app/api/endpoints/orion/__init__.py`
   - stale package export surface
7. mixed public API shapes across Orion domains
   - Site uses `decide` and `patch`
   - Site Profile uses `decide` but not `patch`
   - Contact has no `decide`

That last point is okay for now, but it will become confusing if the repo claims a standard Orion routine before Pages proves it.

### 3. Should private helpers always use `_*.py`?

Yes, for internal modules that are not intended as the public package surface.

Recommended rule:

- public modules: no leading underscore
- internal helper/support modules: leading underscore

Examples:

- public: `commands.py`, `queries.py`, `summary.py`, `decide.py`, `proposal.py`, `apply.py`, `patch.py`, `capabilities.py`
- private: `_serializers.py`, `_normalizers.py`, `_payloads.py`, `_catalog.py`, `_prompts.py`, `_mapping.py`, `_utils.py`

This is worth making universal because it gives immediate visual signal in imports and file trees.

One caveat: do not hide true public workflow stages behind underscores just because they are “not endpoints.” If other modules are expected to import them directly, they should stay public.

### 4. Should shared internal helper folders use names like `_shared/` or should we keep single `_helpers.py` files per domain?

Default to single helper files per domain first.

Recommendation:

- prefer `_helpers.py` / `_utils.py` / `_mapping.py` / `_prompts.py` within a domain while the helper surface is small
- introduce `_shared/` only when all of the following are true:
  - at least two sibling domains use the same helper concepts
  - there are multiple helper modules, not just one file
  - the shared code is genuinely workflow-generic, not domain-owned business logic

For this codebase today:

- do not introduce `_shared/` broadly yet
- but do extract truly cross-domain Orion helper code out of `site_profile/_utils.py`

A good near-term move would be something like:

- `backend/app/services/orion/_summary_utils.py`

or, if it grows beyond one file later:

- `backend/app/services/orion/_shared/summary_utils.py`

Do not jump to `_shared/` yet just to look organized.

### 5. For normal domain services, what should the standard file pattern be?

Yes, the normal domain pattern should stay CRUD/persistence-oriented.

Recommended standard pattern:

```text
backend/app/services/<domain>/
├── __init__.py
├── commands.py         # create/update/delete or side-effecting writes
├── queries.py          # reads / fetch / list / get operations
├── _serializers.py     # DB row -> schema/read model
├── _normalizers.py     # input cleanup or canonicalization
├── _payloads.py        # patch/update dict shaping
└── _policies.py        # domain rules/limits/validation that are not generic
```

Optional modules only when needed:

- `_paths.py`
- `_filters.py`
- `_templates.py`
- `_storage.py`
- `_pagination.py`
- `defaults.py`
- `vocabulary.py`

Naming rules:

- `commands.py` and `queries.py` should be the only obvious public entry modules for normal services
- avoid creating public modules like `helpers.py`, `utils.py`, or `common.py`
- if `defaults.py` or `vocabulary.py` is imported broadly, consider whether it is actually domain-public; if yes, keeping it non-underscored is fine

### 6. For Orion workflow services, what should the standard file pattern be?

Use a workflow-stage pattern, not CRUD naming.

Recommended standard pattern:

```text
backend/app/services/orion/<domain>/
├── __init__.py
├── capabilities.py     # what this Orion step can do, output shapes, allowed values
├── summary.py          # build/update the working summary from admin input
├── decide.py           # classify message intent for this step
├── proposal.py         # convert summary into a proposed domain payload
├── apply.py            # apply proposal through the owning persistence service
├── patch.py            # optional; small post-save edits or incremental change planning
├── _catalog.py         # internal field catalogs / taxonomies / allowed-value metadata
├── _prompts.py         # large prompts / model system instructions / schemas if they grow
├── _mapping.py         # internal translation from Orion summary/proposal to domain payloads
└── _utils.py           # small local-only helpers when truly local
```

Notes:

- `patch.py` should be optional, not required for every domain
- `decide.py` should be optional until a domain actually needs intent routing
- `apply.py` is worth naming explicitly because it is the point where Orion crosses into persistence side effects
- `proposal.py` should not also hide apply logic unless the package is still tiny and temporary

For page domains, this generalizes well:

```text
backend/app/services/orion/pages/contact/
backend/app/services/orion/pages/home/
backend/app/services/orion/pages/content/
backend/app/services/orion/pages/images/
```

### 7. Should `backend/app/services/orion/site/commands.py` be renamed to `proposal.py`?

Yes in spirit, but not as a one-step partial rename.

Best end state:

- split `commands.py` into:
  - `proposal.py`
  - `apply.py`

Reason:

- `propose_site_from_summary()` is proposal-stage logic
- `apply_site_proposal()` is apply-stage logic
- keeping both in `commands.py` preserves the exact ambiguity you are trying to remove

Safest answer to the specific question: yes, the proposal-building portion wants to be `proposal.py`, but do not simply rename the whole file if `apply_site_proposal()` stays inside it.

### 8. Should `backend/app/services/orion/site/queries.py` be split into `capabilities.py` and `summary.py`?

Yes.

This is the highest-value structure fix in the current Orion services.

Reason:

- `get_site_capabilities()` is not a query
- `summarize_site_context()` is not a query
- the file is currently combining static step metadata with model-backed summary generation
- this is exactly the pattern you want future domains to copy, so the naming should be corrected before it spreads

### 9. Should `backend/app/services/orion/site/catalog.py` become `_catalog.py`?

Yes.

It is internal support data used by the Site Orion workflow, not a public domain surface.

That rename would improve immediate readability with low conceptual risk.

### 10. Should Site Profile and Site Settings use the same Orion folder pattern now?

Yes at the target-state level, but no as a forced same-day refactor.

They should converge on the same folder pattern:

- `capabilities.py`
- `summary.py`
- `decide.py`
- `proposal.py`
- `apply.py`
- optional `patch.py`
- private `_catalog.py`, `_mapping.py`, `_prompts.py`, `_utils.py`

But they should not be refactored in lockstep before Pages proves which stages really repeat.

In practice:

- normalize Site now because it is the most mislabeled
- normalize Site Profile next because it is already halfway there
- let Pages determine whether page domains also need `decide.py` and `patch.py` routinely

### 11. What should we avoid refactoring until Pages proves the pattern?

Avoid these for now:

1. a generic Orion workflow engine
   - do not build one base class to handle summary/decide/proposal/apply for every domain
2. a deep shared `services/orion/_shared/` hierarchy
   - too early, and likely to hide domain differences
3. universal schema inheritance across all Orion domains
   - summary/proposal shapes are still domain-specific
4. mass endpoint renaming or route normalization
   - the route surface is understandable enough today
5. normal-domain service rewrites
   - `assets/`, `cms_pages/`, `site/`, and `site_profile/` are not the current source of confusion
6. broad barrel-import cleanup across all schemas and endpoints
   - useful later, but not the safest first move

Most importantly: do not abstract page planning, asset planning, navigation planning, footer planning, and launch planning behind one generic “stage framework” before at least two or three of those domains exist.

### 12. What is the safest staged migration plan?

#### Stage 1: low-risk naming alignment in Orion Site

Do first:

1. `services/orion/site/catalog.py` -> `_catalog.py`
2. split `services/orion/site/queries.py` into:
   - `capabilities.py`
   - `summary.py`
3. split `services/orion/site/commands.py` into:
   - `proposal.py`
   - `apply.py`
4. keep `services/orion/site/__init__.py` as a stable import surface

This gives the cleanest immediate payoff with limited blast radius.

#### Stage 2: remove transitional wrappers in Site Profile

Next:

1. stop treating `site_profile/queries.py` as a real module
2. either:
   - keep it temporarily as a compatibility shim, or
   - remove it after imports are updated
3. split `site_profile/commands.py` into:
   - `proposal.py`
   - `apply.py`
4. rename `pages.py` to something clearer based on intent:
   - `_page_provisioning.py` or `_default_pages.py`

#### Stage 3: extract genuinely shared Orion internals

Only after Stages 1-2:

1. move cross-domain helper functions out of `site_profile/_utils.py`
2. create a very small shared internal helper module, for example:
   - `services/orion/_summary_utils.py`

Keep it tiny. This should hold only truly cross-domain string/missing-field/summary-compaction helpers.

#### Stage 4: validate the page-domain pattern on Contact and the next page domain

When the next page domain lands:

1. compare `pages/contact/` with the new page domain
2. decide whether page workflows also need:
   - `decide.py`
   - `patch.py`
   - `_catalog.py`
   - `_mapping.py`
3. only then publish a “standard page Orion package” pattern

#### Stage 5: optional cleanup after the pattern proves stable

Later, if needed:

1. normalize `api/endpoints/orion/__init__.py`
2. reduce stale re-export modules
3. decide whether broad `app.schemas.orion` imports should be narrowed in the most coupled services

## Recommended folder/file tree

### Normal domain services

```text
backend/app/services/
├── assets/
│   ├── __init__.py
│   ├── commands.py
│   ├── queries.py
│   ├── _normalizers.py
│   ├── _pagination.py
│   ├── _paths.py
│   ├── _policies.py
│   ├── _serializers.py
│   ├── _storage.py
│   └── images/
│       ├── __init__.py
│       ├── uploads.py
│       └── _processing.py
├── cms_pages/
│   ├── __init__.py
│   ├── commands.py
│   ├── queries.py
│   ├── _paths.py
│   ├── _payloads.py
│   ├── _serializers.py
│   └── _templates.py
├── site/
│   ├── __init__.py
│   ├── commands.py
│   ├── queries.py
│   └── _serializers.py
└── site_profile/
    ├── __init__.py
    ├── commands.py
    ├── queries.py
    ├── _serializers.py
    ├── defaults.py
    └── vocabulary.py
```

### Orion workflow services

```text
backend/app/services/orion/
├── __init__.py
├── _summary_utils.py                 # optional tiny shared helper module
├── model/
│   ├── __init__.py
│   └── client.py
├── site/
│   ├── __init__.py
│   ├── capabilities.py
│   ├── summary.py
│   ├── decide.py
│   ├── proposal.py
│   ├── apply.py
│   ├── patch.py
│   ├── _catalog.py
│   ├── _mapping.py                   # only if needed
│   └── _prompts.py                   # only if prompts/schemas get larger
├── site_profile/
│   ├── __init__.py
│   ├── capabilities.py
│   ├── summary.py
│   ├── decide.py
│   ├── proposal.py
│   ├── apply.py
│   ├── _default_pages.py             # or _page_provisioning.py
│   ├── _utils.py
│   └── _prompts.py                   # optional
└── pages/
    ├── __init__.py
    ├── contact/
    │   ├── __init__.py
    │   ├── capabilities.py
    │   ├── summary.py
    │   ├── proposal.py
    │   ├── apply.py
    │   ├── decide.py                 # optional; only if/when needed
    │   ├── patch.py                  # optional; only if/when needed
    │   ├── _catalog.py               # optional
    │   ├── _mapping.py               # optional
    │   └── _prompts.py               # optional
    ├── home/
    ├── content/
    └── images/
```

### Schemas and endpoints

```text
backend/app/schemas/orion/
├── __init__.py
├── shared.py
├── site.py
├── site_profile.py
└── pages/
    ├── __init__.py
    └── contact.py

backend/app/api/endpoints/orion/
├── __init__.py
├── site.py
├── site_profile.py
└── pages/
    ├── __init__.py
    └── contact.py
```

## Naming convention rules

### Rule 1: public modules are stage names or CRUD names, never vague helpers

Allowed public names for normal services:

- `commands.py`
- `queries.py`

Allowed public names for Orion services:

- `capabilities.py`
- `summary.py`
- `decide.py`
- `proposal.py`
- `apply.py`
- `patch.py`

Avoid public modules named:

- `helpers.py`
- `utils.py`
- `common.py`
- `catalog.py` when it is internal-only
- `queries.py` when it does model orchestration or proposal generation
- `commands.py` when it does stage planning rather than commands

### Rule 2: private/internal modules use a leading underscore

Use `_*.py` for:

- serializers
- normalizers
- payload shapers
- catalogs
- mappings
- prompts
- local cross-function utilities
- policy helpers
- path helpers

### Rule 3: do not hide persistence behind Orion naming

- `apply.py` may call persistence services
- actual DB row creation/update logic should still live in the owning domain service package

### Rule 4: do not hide workflow stages behind CRUD naming

If a file exists to support the Orion flow lifecycle, name it after the stage, not after generic data access concepts.

### Rule 5: avoid domain-internal helpers being imported cross-domain

If `orion/site/*` and `orion/site_profile/*` both need a helper, it should not live under just one of those domains.

## Risks of over-abstraction

### 1. One generic Orion engine

Risk:

- makes all domains look identical on paper while hiding real differences in summary shapes, decision modes, and proposal logic

### 2. Shared internal folders too early

Risk:

- `_shared/` becomes a dumping ground
- true ownership becomes less obvious
- future refactors get harder because shared code is assumed generic before it is proven generic

### 3. Forcing all domains to have every stage

Risk:

- page domains may not all need `decide.py` or `patch.py`
- empty ceremonial files create noise rather than clarity

### 4. Barrel-heavy import surfaces everywhere

Risk:

- makes it harder to see real dependency direction
- encourages cross-domain reach-through

### 5. Conflating proposal generation with persistence apply

Risk:

- makes tests and refactors harder
- blurs the line between planning and saving

## First small refactor I would do

If I were making only one small refactor first, I would do this:

1. rename `backend/app/services/orion/site/catalog.py` to `backend/app/services/orion/site/_catalog.py`
2. split `backend/app/services/orion/site/queries.py` into:
   - `capabilities.py`
   - `summary.py`
3. leave `backend/app/services/orion/site/__init__.py` exporting the same public functions so no callers need to change immediately

Why this first:

- it fixes the most misleading package with the least architectural churn
- it creates the clearest repeatable example for future Orion domains
- it does not require endpoint changes
- it preserves the important separation between Orion planning and persistence services

## Bottom line

Recommended standard:

- normal domain services: `commands.py`, `queries.py`, plus private `_*.py` helpers
- Orion workflow services: `capabilities.py`, `summary.py`, `decide.py`, `proposal.py`, `apply.py`, optional `patch.py`, plus private `_*.py` support modules
- use `_*.py` consistently for private modules
- avoid `_shared/` until shared helper code is both cross-domain and multi-file
- normalize Site first, then Site Profile, then let Pages prove the broader pattern before abstracting further

That gives you a backend structure where:

- public service modules are easy to spot
- private helper modules are visually obvious
- Orion workflow stages are easy to identify
- persistence stays separate from Orion planning
- future domains can follow the same routine without premature framework-building
