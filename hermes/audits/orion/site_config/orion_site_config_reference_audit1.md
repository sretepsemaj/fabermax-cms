# Orion Step 02 Site Config Reference Audit

Branch: `site-config-overhaul-standardization`
HEAD: `4504345a83c844c54282961d0b6ead89c6219a0b`
Recent branch line: `4504345 refactor: tighten orion site config reference contract`

## Verdict

Not reference-clean yet.

This domain is much closer than earlier iterations. The ownership story is mostly correct now: Site Config is clearly trying to own shared identity, typography, theme, layout, radius, and SEO defaults, while Header Nav and Footer are treated as downstream consumers. The staged Step 02 UX is also materially better and the Orion card workflow is much more legible.

But it still fails the "candidate reference implementation" bar for one hard reason: the canonical architecture is not enforced consistently across the actual contracts and consumer read paths. The Orion flow teaches the nested contract. The generic Site Config API and schema still expose and normalize too much legacy shape. Header/Footer inheritance depends on the nested shape, while public/admin compatibility still accepts older flat theme payloads. That means the domain is cleaner in intent than it is in truth.

## Findings ordered by severity

### Must-fix before calling this a reference domain

#### 1. The generic Site Config contract still teaches the wrong architecture.

The backend schema still exposes deprecated compatibility fields as first-class payload members instead of relegating them to a clearly internal migration boundary.

Key evidence:
- `backend/app/schemas/site_config.py:20-33` keeps `brand.site_name_font` as a deprecated but still public compatibility field.
- `backend/app/schemas/site_config.py:89-151` keeps flat `theme.colors.bg/panel/text/text_muted/border/border_soft/button_*` fields directly on the read/write contract.
- `backend/app/schemas/site_config.py:173-198` keeps `theme.primary_font` on the canonical theme object.
- `frontend/src/features/siteConfig/core/types.ts:28-44` mirrors the same flat compatibility color fields in frontend types.
- `frontend/src/features/siteConfig/core/types.ts:63-69` still exposes `theme.primary_font` beside `theme.fonts.primary`.

This is not just harmless compatibility. It means a future team copying this domain will not learn a single authoritative shape. They will learn a dual-shape contract and then repeat that mistake elsewhere.

The Orion-specific flow is cleaner than the generic contract:
- `backend/app/services/orion/site_config/proposal.py:241-267` builds nested `theme.fonts`, `theme.colors.page/header/footer/button`, `theme.layout`, and `theme.radius`.
- `backend/tests/api/orion/site_config/test_proposal.py:25-55` explicitly asserts that the proposal now prefers nested theme structure and leaves legacy flat fields unset.

So the domain currently has two truths:
- Orion Step 02 truth: nested theme contract.
- Generic Site Config API truth: nested plus legacy mirrors.

That is not reference quality.

#### 2. Header/Footer inheritance relies on nested theme surfaces, but the general Site Config API still legitimizes flat-only theme writes.

This is the biggest architectural mismatch still in the codebase.

Header Nav and Footer inheritance now correctly consume nested site theme defaults:
- `backend/app/services/header_nav/_serializers.py:53-69` reads `theme.colors.header` and `theme.fonts.nav`.
- `backend/app/services/footer/_serializers.py:50-59` reads `theme.colors.footer`.
- `backend/app/services/header_nav/queries.py:12-15` and `backend/app/services/footer/queries.py:12-15` clearly treat Site Config as the source of inherited defaults.

That part is good.

The problem is that the general Site Config contract still accepts and stores payloads that only populate the old flat color shape, and the test suite still endorses that shape:
- `backend/tests/api/admin/site_config/01_post_update_site_config.py:27-64` sends a `theme.colors` object with only flat fields like `bg`, `panel`, `text`, `border`, and `button_bg`, with no nested `page/header/footer/button` surfaces at all.
- `backend/tests/api/admin/site_config/site_config_contract.py:40-45` only asserts that `theme.colors/layout/radius` are objects, not that the nested surfaces exist or are canonical.

That means the suite still treats this as acceptable:
- public site config can be flat-only,
- frontend `resolveSiteTheme()` will heuristically rehydrate it (`frontend/src/features/siteConfig/core/theme.ts:62-149`),
- but Header Nav and Footer server serializers will not infer `header` or `footer` colors from those flat fields.

Result: public page rendering can appear coherent while Header Nav and Footer inheritance silently fall off the canonical path.

That is exactly the kind of split-brain behavior a reference domain must not permit.

#### 3. The patch-era Site Config flow is still live enough to contaminate the reference architecture.

The code repeatedly labels this as legacy, but it is not actually quarantined.

Key evidence:
- `backend/app/api/endpoints/orion/site_config.py:66-78` still exposes a live `/patch` proposal endpoint.
- `backend/app/schemas/orion/site_config.py:190-229` still defines `OrionSitePatch*` request/response models.
- `backend/app/services/orion/site_config/patch.py` is still a full active service, not a dead shim.
- `frontend/src/features/orion/admin/assistant/workflowGuards.ts:25-26` and `frontend/src/features/orion/core/workflow/siteConfig/messages.ts:160-179` still explicitly support patch proposal rendering.

For an internal migration phase, this is fine. For a reference implementation, it is baggage.

The remaining patch path is no longer the architecture being taught by the main staged Step 02 flow. It is a compatibility side-channel that increases mental load, expands schema surface, and keeps old field catalogs like `style_words`, `color_preferences`, `font_preference`, and `corner_style` artificially alive (`backend/app/services/orion/site_config/patch.py:26-63`).

If this domain is meant to be the model for future staged shared-default domains, the patch path should either:
- be removed, or
- be isolated so completely that it no longer shapes the primary contract or developer mental model.

Right now it still shapes both.

### Good next cleanup

#### 4. Default behavior is coherent on fresh bootstrap, but the defaults are duplicated and resolved in different layers.

Fresh DB bootstrap is coherent:
- `backend/app/services/site_config/commands.py:28-48` creates the singleton row with a complete default payload.
- `backend/app/services/site_config/_defaults.py:6-73` provides a full nested default theme.
- `frontend/src/features/siteConfig/core/theme.ts:20-60` uses the same effective default values client-side.

That means a fresh database does boot into a coherent Step 02 baseline.

But the implementation is still duplicated across backend and frontend as separate literal default definitions. There is no single shared resolver or generated source of truth. That creates obvious drift risk for any future token tweak.

It is acceptable for MWV. It is not ideal for a reference domain that is supposed to be copied.

#### 5. Server-side read normalization is still weaker than frontend normalization.

The frontend has a robust resolver:
- `frontend/src/features/siteConfig/core/theme.ts:112-149` resolves sparse theme input into a complete effective theme.

The backend generic read path does not do equivalent normalization:
- `backend/app/services/site_config/_serializers.py:20-34` validates stored JSON but does not resolve missing nested theme surfaces into a complete effective theme object.

So today there are really three read behaviors:
- raw Site Config API read,
- frontend resolved read,
- Header/Footer custom inheritance reads.

That is survivable, but it is not minimal. A reference domain should have one obvious authoritative resolution strategy.

#### 6. Some admin summary/state labels are now mechanically correct but semantically weak.

Examples:
- `frontend/src/pages/admin/site.astro:41-50` computes `theme_configured` from `Boolean(site.theme)`, which will effectively always be true because `theme` is always an object in the model.
- `frontend/src/features/siteConfig/admin/controllers/displayController.ts:32-41` mirrors the same weak summary logic.

This is not a serious bug, but it is a maintenance smell in a domain that is supposed to teach clarity.

### Optional later polish

#### 7. Header/Footer admin UX still does not explain inherited-vs-local state explicitly.

Architecturally, Header Nav and Footer now behave as consumers with optional local overrides on GET. That is the right shape.

Evidence:
- `frontend/src/pages/admin/headerNav.astro:33-39` shows "Site default" in summary when nav font is blank.
- `frontend/src/pages/admin/footer.astro` loads Site Config alongside footer settings, keeping the pages tied to shared site identity.

But the forms do not clearly explain which blank fields are inheriting from Site Config versus which are locally authored. I would not block MWV on this, and the user specifically deprioritized affordance work here, but it remains notable debt for long-term maintainability.

## Detailed assessment by requested audit area

### 1. Domain ownership and architecture

Mostly yes, but not fully clean.

What is now correct:
- Site Config is clearly framed as the shared authority for identity, typography, theme, components, and SEO defaults.
- `backend/app/services/orion/admin_home/steps/site_config.py:21-28` explicitly says this step sets defaults used by pages, headers, footers, and components.
- `frontend/src/features/siteConfig/admin/components/SitePage.astro:57-59` explicitly says manual controls are fallback and Orion Step 02 is the primary guided flow.
- `frontend/src/features/siteConfig/admin/components/SiteThemeSection.astro:29-44` clearly documents that header and footer theme sections are inherited by Header Nav and Footer.

Where ownership is still muddy:
- The generic Site Config contract still carries old ownership residue in `brand.site_name_font` and `theme.primary_font` instead of pushing all typography truth into `theme.fonts.*`.
- The old flat `theme.colors.*` fields still blur whether page/header/footer/button are true first-class surfaces or just a nicer façade over the old flat theme.
- The live patch flow preserves legacy fields that belong to an older abstraction, not the current card-owned domain model.

Bottom line: the ownership model is mostly right in architecture docs and Orion flow, but not yet enforced tightly enough in the generic contract.

### 2. Backend contract quality

The nested theme contract is close to canonical in Orion, but not canonical enough in the whole backend.

Strong points:
- `backend/app/services/orion/site_config/proposal.py:291-344` generates proposals around the real contract.
- `backend/app/services/orion/site_config/apply.py:31-54` applies proposals into the real domain areas: identity, brand, theme, seo defaults.
- `backend/tests/api/orion/site_config/test_proposal.py:7-55` and `backend/tests/api/orion/site_config/test_apply.py:28-180` prove the Orion path understands nested fonts/colors/layout/radius.

Weak points:
- `backend/app/schemas/site_config.py` still presents deprecated fields inline in the main schema instead of sharply demoting them.
- `backend/app/schemas/orion/site_config.py:32-99` still carries many legacy summary fields (`logo_preference`, `site_name_font`, `style_words`, `color_preferences`, `font_preference`, `corner_style`) even though the card model has already moved beyond them.
- `backend/tests/api/admin/site_config/01_post_update_site_config.py:27-64` still encodes the wrong lesson for anyone reading the tests.

Proposal/apply/summary-state coherence:
- Better than before, and largely coherent for the staged flow.
- `backend/app/services/orion/site_config/summary_state.py` correctly preserves per-card ownership and merge behavior.
- But it is also visibly a transition-heavy file, because it still has to maintain both modern and legacy summary vocabulary across cards.

Does the Orion contract teach the real architecture clearly?
- Mostly yes.
- Does the total backend contract teach it clearly? No.

### 3. Fresh DB bootstrap and default theme behavior

Fresh bootstrap is coherent today.

Evidence:
- `backend/app/services/site_config/commands.py:28-48` guarantees a singleton row exists.
- `backend/app/services/site_config/_defaults.py:6-73` seeds complete defaults for identity, fonts, page/header/footer/button colors, layout, and radius.
- `frontend/src/features/siteConfig/core/theme.ts:20-60` matches those defaults closely enough for the frontend to render the same baseline.

So on a fresh database:
- public site can render from Site Config defaults,
- admin site can render from Site Config defaults,
- Header Nav can inherit from Site Config defaults,
- Footer can inherit from Site Config defaults.

That said, the safety comes from duplicate literals plus frontend resolution, not from a single enforced read model. That is why the bootstrap story is coherent but still not as future-proof as it should be.

### 4. Site Config admin experience

This is materially improved and mostly good.

Strengths:
- `frontend/src/features/siteConfig/admin/components/SitePage.astro:47-89` cleanly separates manual fallback editing from the staged Orion flow.
- `frontend/src/features/siteConfig/admin/controllers/displayController.ts:85-181` overlays staged Orion state onto the manual page without pretending it is persisted.
- `frontend/src/features/orion/core/workflow/siteConfig/messages.ts:88-179` makes the two-step pattern legible: per-card apply first, final save later.
- `frontend/src/features/orion/admin/assistant/labels.ts:77-87` explicitly distinguishes "prepare a proposal" from final "Save identity & theme".
- `frontend/src/features/orion/admin/assistant/steps/siteConfigStep.ts:76-140` cleanly models card-by-card apply followed by final persisted apply.

Theme card grouping is now clear and maintainable:
- `frontend/src/features/siteConfig/admin/components/SiteThemeSection.astro:22-74` groups theme fields by header, main site, and footer surfaces.
- `frontend/src/features/siteConfig/admin/forms/themeFields.ts:34-61` defines a clean grouped field inventory.

Preview-era leftovers:
- I did not find Step 02-specific preview scaffolding still distorting the page. The current display overlay reads as staged state, not a parallel preview product. That is the right direction.

Main weakness:
- the page communicates staged vs persisted state well enough for now, but it still leans on internal implementation words like "draft" and "fallback" rather than making Site Config’s shared-authority role unmistakable on every downstream page.

### 5. Header/Footer inheritance follow-through

For MWV, the inheritance model is strong enough.

What is good:
- Header Nav GET resolves site defaults when local fields are blank (`backend/app/services/header_nav/_serializers.py:47-71`).
- Footer GET does the same (`backend/app/services/footer/_serializers.py:44-61`).
- Tests exist and are focused (`backend/tests/api/admin/header_nav/test_site_config_inheritance.py`, `backend/tests/api/admin/footer/test_site_config_inheritance.py`).

What is still ambiguous or risky:
- the inheritance logic is only as good as the nested theme data it receives,
- but the broader Site Config API still allows compatibility-shaped data that does not populate the nested header/footer surfaces.

So the follow-through is conceptually right, but still vulnerable to contract drift introduced elsewhere in the same domain.

### 6. Reference implementation readiness

Direct answer: no, this is not yet a true clean reference domain.

What still blocks reference status:
1. The generic Site Config contract still exposes and legitimizes legacy mirrors too prominently.
2. Header/Footer inheritance depends on nested theme surfaces, while the general Site Config API and tests still validate flat legacy writes.
3. The patch-era alternate flow is still live enough to pollute the mental model and copied architecture.

If those three are fixed, this domain becomes a credible reference candidate quickly, because the underlying staged UX and ownership direction are already substantially better.

### 7. Code quality / maintenance risk

Main transitional scars still visible:
- Deprecated mirrors remain embedded in primary schema objects rather than isolated at the boundary.
- Summary state still has to carry both modern and legacy field vocabularies (`backend/app/services/orion/site_config/summary_state.py`).
- The patch planner/service/schema stack is still present even though the main flow is no longer organized around it.
- Tests still encode migration-era rather than final-reference-era expectations.

Should the remaining patch flow still exist?
- As a migration crutch: maybe.
- As part of a reference domain: no.

At this point it is mostly legacy baggage.

## Template-readiness assessment

Current state: strong near-reference, not reference.

Why it is close:
- ownership direction is right,
- staged card flow is coherent,
- manual fallback page is much cleaner,
- fresh bootstrap defaults are coherent,
- Header/Footer consumer model is now correctly downstream in intent and implementation.

Why it is not there yet:
- the codebase still teaches two different contracts,
- the compatibility contract can still break the inheritance contract,
- the patch-era architecture is still present enough to be copied.

## Follow-up cleanup checklist

### Must-fix before reference
- Remove or sharply quarantine flat `theme.colors.*` compatibility fields from the main Site Config contract.
- Remove or sharply quarantine `theme.primary_font` and `brand.site_name_font` from the main reference-facing contract, leaving `theme.fonts.primary/brand/nav` as the obvious source of truth.
- Tighten admin/public Site Config contract tests so they assert the nested theme surfaces directly.
- Add a server-side normalization/validation rule that guarantees Header/Footer consumers always receive nested `page/header/footer/button` theme surfaces, even if compatibility input is accepted temporarily.
- Remove or fully retire the live Orion Site Config patch endpoint/stack from the reference path.

### Good next cleanup
- Consolidate backend/frontend default literals into one authoritative default source or one generated contract artifact.
- Add a server-side effective-theme resolver instead of relying on frontend-only rehydration.
- Strengthen summary semantics on `/admin/site` so "theme configured" actually means something beyond "theme object exists".
- Add one targeted test proving that a sparse/compatibility-shaped Site Config payload still yields correct inherited Header/Footer defaults, or forbid that payload entirely.

### Optional later polish
- Make inherited-vs-local behavior more explicit on Header Nav and Footer admin pages.
- Prune residual legacy summary vocabulary once migration compatibility is truly no longer needed.

## Verification notes

Code inspection was performed against branch `site-config-overhaul-standardization` at `4504345a83c844c54282961d0b6ead89c6219a0b`.

I also attempted to run the most relevant backend tests directly:
- `pytest -q ...` failed because `pytest` is not installed in this environment.
- `python3 -m pytest -q ...` failed because the `pytest` module is unavailable.

So the runtime test verdict here is based on inspected test code and implementation paths, not a successful local pytest run in this shell.