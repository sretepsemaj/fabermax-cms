# Architecture Review: CMS Component System

Reviewer role: Staff Software Engineer (pre-enterprise-release review)
Scope: full component/template/section lifecycle — registration, discovery, metadata, schemas, validation, rendering, editing, persistence, serialization, page assembly, styling, defaults, versioning, error handling, developer workflow.
Repository: `/opt/fabermax/repos/cms` (FastAPI + SQLAlchemy backend, Astro frontend)
Status: review only — no code was modified.

---

# 1. Executive Summary

The CMS component system is a **young but disciplined codebase caught mid-way through an architectural migration**. It currently contains **three coexisting content models** (legacy per-template content, `page.sections.v1` registry-based sections, and a `page.blocks.v1` demo), which is the single largest source of complexity and duplication.

What exists is clean at the micro level: files are small, naming is mostly consistent, the feature-folder layout (`core` / `admin` / `public` per feature) is sound, and both backend and frontend normalize untrusted JSON defensively. The `page.sections.v1` direction — a schema-tagged JSON document plus a section registry with defaults, layouts, and summaries — is the right architectural bet.

However, the system is **not yet a component system in the architectural sense**. It is a set of hand-wired templates:

- Registration is manual in at least five places across two languages.
- The "registry" on the render path is decorative — the actual renderer hard-codes an `if/else` over section types.
- Validation is asymmetric: the backend passes arbitrary JSON dicts into the database for 3 of 4 templates; real normalization lives (duplicated) in the frontend.
- Admin editors are DOM-scraping scripts copy-pasted per template (`readHomeJson` / `readContactJson` / `readContentJson` / `readImageJson` are ~90% identical; `contactDom.ts` and `contentDom.ts` are byte-identical).
- There is no machine-readable schema, no per-component versioning, and no automated discovery — all of which block the stated goal of AI-generated components.

**Verdict:** solid foundations, clear engineering hygiene, but the component contract must be consolidated and formalized before scaling to 200+ components, multiple developers, or AI generation. The good news: the migration is already half-done, and the remaining work is consolidation rather than rewrite.

Overall score: **5.9 / 10** (see §9).

---

# 2. Current Architecture

## 2.1 High-level data flow

```
Admin browser (DOM-scraped form)
  └─ JSON serialized into hidden <textarea id="contentJson">
       └─ Astro action endpoint (frontend/src/pages/admin/action/pages/*)
            └─ FastAPI admin endpoint (backend/app/api/endpoints/admin/cms_pages.py)
                 └─ services/cms_pages/commands.py
                      ├─ _templates.normalize_*_payload()   ← template-aware normalization
                      ├─ _paths.validate_page_path_db()     ← reserved path + uniqueness
                      └─ CmsPage.content_json (SQLite JSON column)
                           └─ _serializers.serialize_page_row()  (content_json → "content")
                                └─ public API (ApiResponse envelope)
                                     └─ frontend ssr.ts / api.ts fetch + normalizeCmsPage()
                                          └─ [...path].astro → CmsPageRenderer.astro
                                               └─ cmsTemplateRegistry[template] → template.astro
                                                    ├─ legacy: normalize<T>TemplateContent() → layout registry
                                                    └─ sections v1: PageSectionsRenderer → section components
```

## 2.2 Persistence

- Single table `cms_pages` (`backend/app/models/cms_pages.py`): route identity (title/path/template), publishing, navigation, SEO, and a `content_json` JSON blob owned by the template.
- Pydantic schemas (`schemas/cms_pages.py`) expose the blob as `content`; the serializer performs the `content_json` → `content` rename. A frontend TODO confirms the rename migration is incomplete (`normalize.ts` still falls back to `content_json`).

## 2.3 Backend template registry

`backend/app/cms/templates/`:
- `_types.py` — TypedDict contract: `PageTemplateDefinition { value, metadata, get_default_content, normalize_content }`.
- One module per template (`home.py`, `contact.py`, `content.py`, `media.py`), each exporting `get_template_definition()`.
- `_registry.py` — a **hard-coded list** of the four definitions; lookup is a linear scan that rebuilds the whole list per call.
- `_service.py` — appends a hard-coded `custom` template and exposes `get_template` / `list_templates` / `is_structured_template`.
- `_templates.py` (in `services/cms_pages/`) applies `normalize_content` on create/update and falls back to a generic structured-field flattener for metadata-only templates.

Crucially, **only `media.py` implements real normalization** (type coercion, allowed-value choices, link filtering). `home`, `contact`, and `content` accept any `dict` unchanged: `if isinstance(content, dict): return content`. The database can therefore hold arbitrary JSON for three of four templates.

## 2.4 Frontend rendering

- Catch-all route `src/pages/[...path].astro` delegates to `CmsPageRenderer.astro`, which fetches site config + page, resolves the template via a **manually maintained** `cmsTemplateRegistry` map, and throws on unknown templates.
- Each template's `public/template.astro` branches:
  - If content matches `page.sections.v1` → `PageSectionsRenderer` (currently only wired for `home`).
  - Else → legacy normalization (`schema/content.ts`) + per-template layout registry (`left`/`center`/`right` variants).
- `PageSectionsRenderer.astro` accepts a `registry` prop **but ignores it for rendering**: it hard-codes `section.type === 'hero' ? <HeroSection/> : section.type === 'image_link_text' ? <ImageLinkTextSection/> : null`. The registry (`PageSectionDefinition`) carries labels, layouts, defaults, and `summarize()` — but **no component reference**, so it cannot drive rendering.

## 2.5 Admin editing

- `PageContentSection.astro` hard-codes an `if/else` chain over template names to pick the right editor component, plus template-specific i18n strings inline.
- Legacy editors (`templates/*/admin/json/`): four near-identical read/write/DOM/sectionsEditor module sets that scrape values from `data-*` attributes, re-run the same normalizers used at render time, and write JSON into a hidden textarea on every `input`/`change` event.
- Sections-v1 editor (`sections/admin/pageSectionsEditorClient.ts`, 321 lines): a generic client that receives the registry serialized via `JSON.stringify` into a `data-section-registry` attribute, builds section cards with string-concatenated HTML (`escapeHtml` + template literals), and serializes on submit.

## 2.6 Metadata, defaults, versioning, error handling

- Metadata is split: backend `PageTemplateMetadata` (label/description/structured_fields, served over the API) vs frontend registries (labels, layout descriptions, defaults). Two sources of truth in two languages.
- Defaults are defined **three times** for home content: backend `home.py DEFAULT_CONTENT` (legacy shape), frontend `schema/content.ts DEFAULT_HOME_*` (legacy shape), and `sections/defaults.ts` (sections-v1 shape) — and the legacy backend/frontend defaults have already drifted (flat `heading/intro/image_path/primary_label` vs the v1 `headline/body/image/primary_action` shapes).
- Versioning exists only as the document-level `schema: 'page.sections.v1'` string. Individual section types are unversioned.
- Error handling: API uses a consistent `ApiResponse`/`ApiException` envelope (good). Render-side, unknown templates throw a hard error; unknown section types silently render nothing; fetch failures fall back to a hard-coded default `SiteConfig` inline in the renderer.
- Assets: images referenced by path, resolved via `resolveCmsImageSrc`; a shared `ImagePathPicker` is re-initialized imperatively via `window.initImagePathPickers` (a hidden global dependency).

---

# 3. Strengths

1. **Feature-folder organization with core/admin/public separation.** Each feature carries its types, normalization, admin UI, and public rendering side by side. This is genuinely good and should be preserved.
2. **Defensive normalization at trust boundaries.** Both sides treat JSON as untrusted (`asObject`/`asString`/`asBool` coercers, `_as_object`/`_as_string`/`_choice` on the backend). Malformed content degrades to defaults rather than crashing.
3. **Typed contracts.** TypedDicts + Pydantic on the backend, TypeScript types on the frontend, `satisfies Record<...>` on layout registries. Small, readable files (most under 130 lines).
4. **Consistent API envelope** (`ApiResponse` / `ApiMeta` / `ApiException` with resource/action/code) — enterprise-grade API discipline.
5. **Sound domain modeling in the DB layer.** Reserved-path validation, root-path/home-template coupling, path normalization, unique path constraint, exclude-self on update.
6. **The `page.sections.v1` direction is right.** Schema-tagged documents, stable per-section IDs, type + layout + content separation, registry entries with defaults and `summarize()` — this is the correct shape for a scalable component system.
7. **Legacy-migration awareness.** Explicit TODOs, backward-compatible fallbacks (`content_json`, `text_alignment` → `layout_variant`), and dual-path rendering show a team that migrates deliberately rather than breaking data.
8. **CQRS-lite service split** (`commands.py` / `queries.py`) keeps write-path normalization separate from read-path serialization.

---

# 4. Weaknesses

Ordered by severity.

## W1 — Three concurrent content models (critical)
Legacy per-template shapes, `page.sections.v1`, and the `page.blocks.v1` demo coexist. Every template renderer, every editor, and the DB all branch on which model a page happens to use. Cost: every concept (defaults, normalization, editors, renderers) exists 2–3 times; new engineers cannot tell which model is canonical.

## W2 — Registration is manual and scattered (critical for scale)
Adding a new template today touches, minimally:
backend `cms/templates/<t>.py` + `_registry.py` list, frontend `public/registry.ts`, `PageContentSection.astro` if/else + inline i18n, a `templates/<t>/` tree (schema, layouts, admin json editors, public layouts + registry), and section registries if sections are used. That is **8–12 files across two languages with no compiler or runtime check that they agree**. At 200 components this is unworkable.

## W3 — The render registry is decorative (high)
`PageSectionsRenderer` receives a registry but hard-codes the component mapping. `PageSectionDefinition` has no `component` (render) or `editor` reference. The registry is therefore metadata-only, and the real dispatch lives in a JSX conditional. This is the exact point where the plugin/extensibility story currently breaks.

## W4 — Validation asymmetry and duplication (high)
- Backend: only `media` truly normalizes; `home`/`contact`/`content` persist any dict. The DB is not a trustworthy source; every consumer must re-normalize.
- Frontend re-implements normalization per template (`schema/content.ts`) — duplicating backend logic in a second language, with observable drift (legacy hero shape vs v1 hero shape; default content differs between backend `home.py` and frontend defaults).
- Path validation is duplicated in `pagesEditor.ts` (client) and `_paths.py` (server) **and has already diverged**: `/photos` is reserved only on the client.
- No schema formalism (JSON Schema / zod / Pydantic models for content) — validation is hand-rolled coercer soup.

## W5 — Admin editors are copy-pasted DOM scrapers (high)
`contactDom.ts` ≡ `contentDom.ts` (byte-identical). `read{Home,Contact,Content,Image}Json.ts`, `*SectionsEditor.ts`, `sectionTemplate.astro`, `layoutCards.astro`, `layoutPicker.astro`, `sectionsEditor.astro` are structural clones per template. The editors couple to markup via `name$="-image_path"` attribute-suffix selectors and manual index renumbering — maximally fragile under refactoring. The sections-v1 client editor builds HTML by string concatenation, a second (divergent) rendering path for the same components.

## W6 — Mixed responsibilities and hidden dependencies (medium)
- `CmsPageRenderer.astro` does data fetching, error handling, SEO resolution, a hard-coded fallback `SiteConfig`, and template dispatch in one file.
- `window.initImagePathPickers` global; hidden `#contentJson` textarea as the editor↔form contract; `template="home"` string props threaded through but unused.
- `_registry.py` linear-scans a freshly rebuilt list on every lookup (trivial now, wrong pattern).

## W7 — Naming and convention drift (medium)
- `media` template lives in `templates/media/` but its editor files say `image` (`readImageJson`, `ImageTemplateEditor`, `imageDom`); `layout_variant` vs `layout` vs `text_alignment`; `heading/intro` (legacy) vs `headline/body` (v1); backend private-module underscore convention (`_registry.py`) is used inconsistently (`_templates.py` in services is imported cross-package anyway).
- Home sections v1 components live under `templates/home/sections/` but are imported by the generic `sections/public/PageSectionsRenderer` — an inverted dependency (generic layer imports from a specific template).

## W8 — Missing developer-facing documentation and tests for the component contract (medium)
`backend/tests/` exists, but there is no visible test coverage of the template/section contract, no "how to add a component" doc, no ADR explaining the v1 migration. A new engineer must reverse-engineer three content models to add one section type.

## W9 — No versioning below the document level (medium, blocking for marketplace/AI)
`page.sections.v1` versions the envelope only. Section types have no version; changing `hero`'s content shape silently breaks stored pages, with the only safety being lossy coercer fallbacks.

---

# 5. Recommended Architecture

The guiding principle: **one content model, one component contract, one source of truth per fact, registration by convention.** No framework change is needed; Astro + FastAPI are fine.

## 5.1 Converge on `page.sections.v1` as the only content model
- Every template becomes a thin shell: page header + a sections document. `contact`, `content`, and `media` sections become section types (`contact_details`, `rich_text`, `media_grid`) in the shared system.
- Write one-time migration normalizers (backend) that upgrade legacy shapes to v1 on read or via a batch script, then delete legacy paths. The existing legacy→v1 mapping logic in `schema/content.ts` is most of this migration already.
- Delete `pageBlocks` (demo) or fold its ideas into sections v1.

## 5.2 Formalize the component contract as a complete descriptor
Extend `PageSectionDefinition` so the registry can drive everything:

```ts
type SectionDefinition = {
  type: string;              // 'hero'
  version: number;           // per-type schema version
  label: string;
  description: string;
  schema: ZodSchema;         // single validation source (see 5.4)
  defaultContent: () => Content;
  layouts: LayoutDefinition[];
  defaultLayout: string;
  component: AstroComponent; // public renderer
  editor: AstroComponent;    // admin editor fields
  summarize: (s: Section) => string;
  migrate?: (old: unknown, fromVersion: number) => Content;
};
```

`PageSectionsRenderer` then becomes fully generic: `const Def = registry[section.type]; return Def ? <Def.component section={...}/> : <UnknownSection/>`. The editor shell likewise renders `Def.editor`. **This one change converts the registry from decoration into the system's backbone.**

## 5.3 Registration by convention (auto-discovery)
- Frontend: use `import.meta.glob('../sections/*/definition.ts', { eager: true })` (Vite/Astro native) to build the registry from the filesystem. Adding a component = adding a folder. No central file edits, no forgotten registrations.
- Backend: replace the hard-coded `_registry.py` list with `pkgutil.iter_modules` discovery over `app/cms/templates/` (or a decorator `@register_template`), built once at import time into a dict (O(1) lookup).
- A full plugin architecture (third-party packages, entry points) is **not warranted yet** — convention-based discovery gives 90% of the benefit at 10% of the cost, and is the stepping stone to plugins later.

## 5.4 Single source of truth for schemas
Options, with trade-offs:

1. **JSON Schema as the canonical artifact** (recommended): each section ships `schema.json`. Backend validates with `jsonschema`/Pydantic-from-schema; frontend validates/derives types with `json-schema-to-ts` or zod conversion. Language-neutral — critical for AI generation and third-party components. Cost: JSON Schema authoring ergonomics are mediocre.
2. Zod as canonical, JSON Schema generated (`zod-to-json-schema`), backend consumes generated schema. Nicer DX, but TypeScript becomes the privileged language.
3. Pydantic canonical, JSON Schema exported to frontend. Symmetric to (2).

Any of these eliminates the duplicated hand-rolled coercers. The backend must **validate/normalize on every write for every type** — the DB becomes trustworthy, and frontend normalization shrinks to a thin decode step.

## 5.5 Schema-driven admin editors
Replace the four copy-pasted DOM-scraper editor stacks with one generic form engine that renders fields from the section schema (string → text input, enum → select, image ref → ImagePathPicker, action → action group). The `structured_fields` metadata concept already in the backend is the seed of this — extend it (or derive it from JSON Schema `x-ui` annotations) instead of hand-writing editors. Custom editors remain possible via the `editor` slot in the descriptor for the rare complex case.

State should live in a JS object (single `readSections` on submit is fine), not scraped from `name$=` suffix selectors with manual renumbering.

## 5.6 Per-type versioning and migrations
- Store `{ type, version, layout, content }` per section.
- Registry `migrate(old, fromVersion)` hooks run at read time (and lazily persist on next save). This is the mechanism that makes 200+ evolving components, marketplaces, and AI generation safe.

## 5.7 Slim the render path
- `CmsPageRenderer` → orchestration only; extract SEO resolution and the fallback site config into `core/` helpers.
- Unknown section type → a visible dev-mode placeholder + logged warning, silent skip in production (current silent `null` hides data bugs).
- Move `templates/home/sections/*` up to a shared `sections/library/` — section components are page-agnostic by design and the generic renderer must not import from a template.

## 5.8 Kill the remaining duplication
- One shared `dom.ts` (delete the identical contact/content copies).
- One reserved-path module: backend is authoritative; expose the reserved list via the templates API so the client hint can never diverge again.
- Finish the `content_json` → `content` rename end-to-end and delete the fallback.

---

# 6. Suggested Folder Structure

Frontend (evolution of the current layout, not a rewrite):

```
frontend/src/features/pages/
├── core/                      # CmsPage types, path utils, SEO helpers
├── sections/
│   ├── core/                  # envelope types, normalize, versioning/migrate runner
│   ├── library/               # ← THE component library (one folder per section)
│   │   ├── hero/
│   │   │   ├── definition.ts  # descriptor: schema, defaults, layouts, migrate
│   │   │   ├── schema.json    # canonical content schema (or zod)
│   │   │   ├── Hero.astro     # public renderer (layout variants inside or per-file)
│   │   │   ├── HeroEditor.astro   # only if generic editor is insufficient
│   │   │   └── hero.test.ts
│   │   ├── image_link_text/
│   │   ├── contact_details/
│   │   ├── rich_text/
│   │   └── media_grid/
│   ├── registry.ts            # auto-built via import.meta.glob — no manual edits
│   ├── admin/                 # generic schema-driven editor shell + form engine
│   └── public/                # generic PageSectionsRenderer
├── templates/                 # thin page shells only (header + sections doc)
│   ├── registry.ts            # auto-built
│   └── {home,contact,content,media}/template.astro
└── admin/                     # page CRUD UI (create/edit/list)
```

Backend:

```
backend/app/cms/
├── sections/                  # mirrors the frontend library: one module per type
│   ├── registry.py            # auto-discovery, O(1) dict
│   ├── validation.py          # JSON-Schema-driven normalize/validate
│   └── hero.py …              # or pure schema.json consumption, no per-type code
├── templates/                 # template metadata + default sections doc
└── migrations/                # legacy-content → sections.v1 upgraders
```

---

# 7. Migration Plan

Ordered by impact/effort ratio; each phase ships independently. No big-bang rewrite.

**Phase 0 — Paper cuts (days, zero risk)**
1. Deduplicate `contactDom.ts`/`contentDom.ts` → shared module.
2. Backend registry → dict built once; fix `/photos` reserved-path divergence (server-side authoritative).
3. Finish `content_json`→`content` rename; remove frontend fallback (after a data check).
4. Write `docs/adding-a-section.md` capturing the current process — even the imperfect one.

**Phase 1 — Make the registry real (1–2 weeks, high impact)**
5. Add `component` (+ later `editor`) to `PageSectionDefinition`; make `PageSectionsRenderer` dispatch from the registry; delete the hard-coded conditional.
6. Move home's section components into `sections/library/`; auto-build the section registry with `import.meta.glob`.
7. Add contract tests: every registry entry has defaults that pass its own normalizer; renderer handles unknown types gracefully.

**Phase 2 — Single-source validation (2–3 weeks)**
8. Choose the schema formalism (§5.4; JSON Schema recommended). Implement backend write-path validation for all section types; frontend consumes the same schemas.
9. Add per-section `version` + `migrate` hooks (start with version 1 everywhere; the mechanism matters more than the migrations).

**Phase 3 — Converge content models (3–4 weeks, the payoff)**
10. Model contact/content/media as section types; write legacy→v1 upgraders (the mapping already exists in `schema/content.ts`); batch-migrate or upgrade-on-read.
11. Delete legacy schemas, legacy layout registries, and the four copy-pasted editor stacks as each template flips. Remove `pageBlocks` demo.

**Phase 4 — Schema-driven editing (2–4 weeks, parallelizable with Phase 3)**
12. Build the generic form engine over section schemas; retire DOM-suffix-selector scraping; keep custom `editor` escape hatch.

**Phase 5 — Scale features (as needed)**
13. Auto-discovery on the backend, template thin-shelling, dev-mode unknown-section placeholders, component docs generation from descriptors.

Risk notes: Phase 3 touches stored data — require a dry-run migration report and DB backup (SQLite file copy) before batch migration; upgrade-on-read is the safer default. Phases 1–2 are additive and low-risk.

---

# 8. Future Readiness

**AI-generated components — currently poor, structurally fixable.**
Today an AI agent would need to correctly edit 8–12 hand-wired files in two languages with no machine-checkable contract — high failure probability, low reviewability. After §5: a component is *one folder with a descriptor and a JSON Schema*, auto-discovered, validated at write time, versioned, and contract-tested. That is precisely the shape AI generation needs: (a) a small, closed contract to generate against, (b) schema validation as a safety net so a bad component cannot corrupt stored content, (c) a registry boundary so a bad component degrades to a placeholder instead of breaking pages, (d) generated components reviewable in isolation. Recommendation: treat "an AI can add a section type by writing one folder that passes `make test`" as the acceptance criterion for Phases 1–2.

**Plugins — not ready; sensible path exists.** Convention-based discovery (Phase 1/5) is the prerequisite. True third-party plugins additionally need sandboxing decisions (Astro components execute arbitrary code at build/SSR time — a real supply-chain consideration). Defer until there is demand; do not build speculative plugin infra now.

**Reusable component library — close.** The `sections/library/` structure with page-agnostic sections is inherently reusable across templates and, later, across sites. Blocked only by W3/W7 (template-owned sections, decorative registry).

**Versioning — absent below the envelope; the §5.6 design (per-type version + migrate hooks) is standard and cheap to add early, expensive to retrofit later.**

**Marketplace — far off (needs plugins + versioning + sandboxing + licensing), but nothing in the recommended architecture forecloses it.**

**Enterprise usage — API discipline, auth separation, and path safety are already decent. Gaps: no audit trail on content changes, no draft/publish workflow beyond a boolean, no content history/rollback, single-JSON-blob storage limits querying. None are blockers at current scale; content history is the first one an enterprise buyer will ask for.**

---

# 9. Final Score

| Dimension | Score | Rationale |
|---|---|---|
| Architecture | 6/10 | The layering (core/admin/public, commands/queries, registries) is right-minded and the sections-v1 bet is correct; docked for three coexisting content models, a decorative registry, and validation living on the wrong side of the trust boundary. |
| Maintainability | 5/10 | Small, readable files and consistent envelopes help; but 4× copy-pasted editor stacks, duplicated normalizers in two languages, and drift already observed (defaults, reserved paths) mean every change must be made in several places or it rots. |
| Scalability | 4/10 | Fine at 4 templates / 2 section types. At 200+ components, manual multi-file registration, per-template editor clones, and linear-scan registries collapse the workflow. The data model (JSON blob + envelope schema) scales; the wiring does not. |
| Extensibility | 5/10 | Adding a layout variant is easy; adding a section type requires editing a hard-coded renderer conditional, a registry, an editor client, and defaults; adding a template touches ~10 files. The descriptor+auto-discovery fix is straightforward, hence not lower. |
| Developer Experience | 5/10 | Feature folders make code findable and existing templates serve as examples; but there is no contract documentation, no component tests, three content models to reverse-engineer, and hidden couplings (hidden textarea, `window.initImagePathPickers`, `name$=` selectors) that punish newcomers. |
| AI Friendliness | 3/10 | No machine-readable schema, no closed contract, no single-folder component unit, no automated validation gate — an AI agent cannot safely add a component today. The target architecture would raise this to 8+. |
| Code Organization | 7/10 | The strongest dimension: coherent feature-first layout, clean core/admin/public separation, consistent file granularity. Docked for template-owned sections imported by generic layers, `media`-vs-`image` naming drift, and the orphaned `pageBlocks` demo. |

**Overall: 5.9/10 — a well-groomed codebase in the middle of the right migration, one consolidation effort away from being a genuinely professional component system.**

---

*Report generated 2026-07-03. Files referenced are relative to `/opt/fabermax/repos/cms`. Key evidence: `frontend/src/features/pages/**` (registries, templates, sections, admin editors), `backend/app/cms/templates/**`, `backend/app/services/cms_pages/**`, `backend/app/models/cms_pages.py`, `backend/app/schemas/{cms_pages,page_templates}.py`, `backend/app/api/endpoints/{admin,public}/cms_pages.py`.*
