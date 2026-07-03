# Implementation Plan: CMS Component System Consolidation

Source: `/opt/fabermax/repos/cms/fabel5/components-system.md` (architecture review, 2026-07-03)
Audience: an AI coding agent executing under human review, plus the reviewing engineers.
Ground rules for the executing agent:

- Work in small, independently shippable PRs. One phase-step per PR. Never batch phases.
- Every PR must leave `make main` bootable and existing pages rendering identically (legacy AND sections-v1 paths).
- Stored content is sacred. Nothing may mutate `cms_pages.content_json` until Phase 3, and then only behind a dry-run report + DB backup.
- Do not "improve" things outside the step's scope. Drift is the enemy; the review documented exactly where past drift happened.
- When a step says "add tests first", that is a gate, not a suggestion.

---

## 1. Highest-Priority Fixes

Ranked by (impact on scaling/AI-goal) x (risk of leaving it unfixed):

| # | Fix | Why first-order | Review ref |
|---|-----|-----------------|------------|
| P1 | Make the section registry drive rendering (add `component` to `PageSectionDefinition`; delete hard-coded dispatch in `PageSectionsRenderer.astro`) | Converts the registry from decoration into the backbone; unblocks auto-discovery, generic editors, and AI generation | W3 |
| P2 | Backend validates/normalizes ALL section/template content on write (today only `media` does) | DB is currently untrustworthy for 3 of 4 templates; every later phase assumes trustworthy stored content | W4 |
| P3 | Auto-discovery of section definitions (`import.meta.glob` frontend; module discovery backend) | Kills the 8–12-file manual registration ritual; the single biggest DX/AI win | W2 |
| P4 | Per-section `version` field + `migrate()` hook mechanism | Cheap now, very expensive to retrofit; prerequisite for evolving 200+ components safely | W9 |
| P5 | Deduplicate the editor stacks (shared dom.ts now; schema-driven form engine later) | 4x copy-pasted DOM scrapers are the largest active drift surface | W5 |
| P6 | Converge contact/content/media onto `page.sections.v1`; retire legacy content model + pageBlocks demo | Eliminates the three-content-model tax; do LAST because it touches stored data | W1 |

Quick wins that are pure hygiene (bundle into Phase 0): byte-identical `contactDom.ts`/`contentDom.ts` dedupe, `/photos` reserved-path server/client divergence, `content_json`->`content` rename completion, backend registry linear-scan -> dict.

## 2. Lowest-Risk Migration Path

Strategy: **strangler fig, additive-first, data-last.**

1. Phases 0–2 are purely additive or refactor-in-place: no stored-data changes, no URL changes, no admin workflow changes. Legacy render path stays byte-for-byte identical (guarded by snapshot tests written in step 1.0).
2. New machinery (registry-driven rendering, schemas, versioning) is proven on the ONE template already using sections-v1 (`home`) before anything else adopts it.
3. Only after the machinery is trusted does Phase 3 convert templates one at a time (contact -> content -> media, easiest to hardest), each behind upgrade-on-read first, batch migration second.
4. Legacy code is deleted only after its template has been migrated AND soaked (one deploy cycle with upgrade-on-read metrics showing zero legacy reads, or explicit human sign-off in dev).

Rollback posture: every Phase 3 step keeps the legacy normalizer importable for one release so a revert is a one-commit flip. SQLite backup (`cp backend/data/dev/app.db`) is mandatory before any batch migration script runs.

## 3. What Should Be Done First (Phase 0 + gates)

Before ANY structural change:

- **0.0 Characterization tests (the safety net).** Backend: pytest covering create/update/normalize for all 4 templates including "arbitrary dict passes through" current behavior (documenting it, even though it's a flaw). Frontend: snapshot/fixture tests for `normalizeHomeTemplateContent`, `normalizePageSectionsContent`, and rendered HTML of `HeroSection`/`ImageLinkTextSection` with fixture content. These pin current behavior so refactors are provably neutral.
- 0.1 Dedupe `contactDom.ts`/`contentDom.ts` into a shared module.
- 0.2 Backend `_registry.py`: build dict once at import; O(1) lookup. Behavior-identical.
- 0.3 Reserved paths: make server authoritative (add `/photos` server-side or remove client-side — human decision, see ADR-6), expose the list via the templates API, client consumes it.
- 0.4 Finish `content_json` -> `content` rename; delete the frontend fallback after verifying no API surface still emits `content_json`.
- 0.5 Write `docs/adding-a-section.md` documenting the CURRENT process (it becomes the diff-visible artifact that later phases simplify).

## 4. What Should NOT Be Changed Yet

- **Stored content / `cms_pages` rows** — untouched until Phase 3, and then only via reversible upgrade-on-read first.
- **The legacy render paths** for home/contact/content/media — they keep working unchanged until their template migrates in Phase 3. Do not "clean them up"; they are scheduled for deletion, and interim edits waste review budget and risk regressions.
- **The DB schema** (single JSON column) — adequate; do not normalize into relational section tables. Revisit only if enterprise querying/history requirements land.
- **Framework choices** — no Astro/FastAPI/SQLite replacements, no state-management libraries, no plugin/sandboxing infrastructure (explicitly deferred in review §8).
- **pageBlocks demo** — leave it inert until Phase 3 cleanup; deleting it early buys nothing and touches routes (`page-blocks-demo.astro`).
- **Auth, media pipeline, footer/headerNav, orion features** — out of scope entirely.
- **Draft/publish workflow, content history, audit trail** — real enterprise gaps, but separate initiatives; do not let them creep in.

## 5. Suggested ADRs

Write these BEFORE the phase that depends on them; each is a half-page decision record.

- **ADR-1: Canonical content model.** `page.sections.v1` is the single content model; legacy per-template shapes and `page.blocks.v1` are deprecated. (Gates Phase 3.)
- **ADR-2: Schema formalism.** JSON Schema per section type as the canonical, language-neutral artifact; backend validates with it (Pydantic/jsonschema), frontend derives types/validation from it. Record the rejected alternatives (zod-canonical, Pydantic-canonical) and why: AI generation and third-party components need language neutrality. (Gates Phase 2.) **This is the one decision that needs explicit human sign-off before implementation** — it shapes every section folder.
- **ADR-3: Component descriptor contract.** The full `SectionDefinition` shape: `type, version, label, description, schema, defaultContent, layouts, defaultLayout, component, editor?, summarize, migrate?`. One folder per section under `sections/library/`. (Gates Phase 1.)
- **ADR-4: Registration by convention.** `import.meta.glob` (frontend) + module discovery (backend); no central registry files edited by hand; explicitly defer entry-point plugins. (Gates Phase 1/5.)
- **ADR-5: Versioning & migration policy.** Per-section integer `version`; `migrate(old, fromVersion)` runs at read time, persists on next save; envelope stays `page.sections.v1` until a structural envelope change is needed. (Gates Phase 2.)
- **ADR-6: Reserved-path ownership.** Server is the single authority; client renders server-provided hints. Resolve `/photos` fate here.
- **ADR-7: Legacy migration mechanics.** Upgrade-on-read first, batch script second, legacy code deletion criteria (zero-legacy-read soak or sign-off), backup procedure.

## 6. Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Legacy->v1 content mapping loses data (field shape mismatch: `heading/intro/image_path` vs `headline/body/image.path`) | Medium | High | Characterization fixtures from real DB rows; dry-run migration report listing every field mapping per page; upgrade-on-read before batch write |
| Backend write-path validation (P2) rejects content the admin UI currently produces | Medium | Medium | Derive schemas from observed stored shapes first; run validation in warn-only mode for one step before enforcing |
| `import.meta.glob` eager-loading changes bundle/SSR behavior in Astro | Low | Medium | Prove on `home` registry only; compare dist output; keep manual registry as fallback export for one release |
| Generic form engine can't express a real editor need (e.g. media source picker) | Medium | Medium | `editor` escape hatch in the descriptor is mandatory from day one; migrate the simplest editor (contact) first |
| AI agent scope creep / cross-phase edits | High | Medium | PR-per-step rule, phase gates in this plan, characterization tests failing on unintended changes |
| Two content models live longer than planned (Phase 3 stalls) | Medium | Medium | Phase 3 is per-template and each conversion is independently valuable; even stalling after `contact` reduces the surface |
| Hidden couplings break editors (`window.initImagePathPickers`, `#contentJson` textarea, `name$=` selectors) | Medium | Medium | Do not refactor these until Phase 4 replaces the whole scraping approach; add a DOM-contract smoke test in Phase 0 |
| SQLite dev DB is the only data; migration script bugs are destructive | Low | High | Mandatory file-copy backup + `--dry-run` default in any migration script |

## 7. Estimated Difficulty

(1 = trivial, 5 = hard. Calendar assumes one engineer or supervised agent.)

| Phase | Difficulty | Estimate | Notes |
|-------|-----------|----------|-------|
| 0 Hygiene + safety net | 2 | 2–4 days | Test-writing dominates; code changes are mechanical |
| 1 Registry-driven rendering + discovery | 3 | 1–2 weeks | Astro component references in data structures; glob discovery; contract tests |
| 2 Schemas + versioning | 4 | 2–3 weeks | Cross-language schema plumbing is the hardest design work; warn-only rollout adds a step |
| 3 Content-model convergence | 4 | 3–4 weeks | Per-template: map -> upgrade-on-read -> batch -> delete legacy. Data risk concentrated here |
| 4 Schema-driven form engine | 4 | 2–4 weeks | Parallelizable with late Phase 3; escape hatch limits worst case |
| 5 Backend discovery + docs polish | 2 | 3–5 days | Mostly mechanical once 1–3 exist |

Total: roughly 9–14 weeks sequential; Phases 3/4 partially parallel if two workstreams are available.

## 8. Step-by-Step Implementation Order

Each step = one PR. Gate = must pass before the next step starts.

**Phase 0 — Safety net & hygiene**
- 0.0 Characterization tests (backend template normalization; frontend normalizers + section render fixtures; admin editor DOM-contract smoke test). GATE: green baseline in CI/`make test-backend`.
- 0.1 Shared `dom.ts`; delete `contactDom.ts`/`contentDom.ts` duplicates.
- 0.2 Backend registry -> dict-at-import.
- 0.3 ADR-6 + reserved-path single source (server authoritative, API-exposed).
- 0.4 `content_json` -> `content` rename completion; delete fallback.
- 0.5 `docs/adding-a-section.md` (current process).

**Phase 1 — Make the registry real**
- 1.0 Write ADR-3, ADR-4. GATE: human approval of the descriptor shape.
- 1.1 Add `component` to `PageSectionDefinition`; `PageSectionsRenderer` dispatches from registry; unknown type -> dev-visible placeholder + logged warning, silent skip in prod. Delete the hard-coded hero/image_link_text conditional. GATE: home page renders identically (Phase 0 fixtures).
- 1.2 Move `templates/home/sections/*` -> `sections/library/hero/`, `sections/library/image_link_text/` (one folder per section: definition + component + defaults + types). Fix the generic-imports-from-template inversion.
- 1.3 Auto-build the section registry via `import.meta.glob` over `sections/library/*/definition.ts`; keep the old manual export re-exporting the generated one for one release.
- 1.4 Contract tests: every discovered definition has unique type, valid defaultLayout, defaults that survive its own normalizer, a component. GATE: adding a dummy section folder in a test makes it render with zero registry edits.

**Phase 2 — Single-source validation & versioning**
- 2.0 Write ADR-2, ADR-5. GATE: human sign-off on schema formalism.
- 2.1 Author `schema.json` for `hero` and `image_link_text` derived from current stored shapes; frontend types derived/checked against them.
- 2.2 Backend: schema-driven validation for sections-v1 writes, WARN-ONLY (log violations, persist anyway). Soak.
- 2.3 Flip to enforce for sections-v1 content; extend real normalization to home/contact/content templates' legacy write paths (closing the "any dict persists" hole) — still shape-preserving, warn-then-enforce.
- 2.4 Add `version: 1` to section envelope + registry `migrate()` runner (identity migrations). Tests: unknown-version and missing-version handling.

**Phase 3 — Converge on sections-v1 (per template; repeat 3.1–3.4 for contact, then content, then media)**
- 3.0 Write ADR-1, ADR-7. Extract legacy->v1 field mappings from existing `schema/content.ts` normalizers into migration modules with fixture tests from real rows.
- 3.1 Define the new section types in `sections/library/` (`contact_details`; later `rich_text`; later `media_grid`) with schema, component, defaults, editor (custom editor allowed pre-Phase-4).
- 3.2 Upgrade-on-read: template renders legacy content through the migrator into v1; admin editor edits/saves v1. GATE: visual + fixture parity on seeded pages.
- 3.3 Batch migration script (`--dry-run` default, backup required) converts stored rows; deploy; confirm zero legacy-shape reads.
- 3.4 Delete that template's legacy schema/normalizers/layout registries/editor stack.
- 3.5 After all three: delete `pageBlocks` demo + its route; thin all `template.astro` files to header + sections doc; delete `isPageSectionsContent` branching.

**Phase 4 — Schema-driven admin editing (may start after 2.3, parallel to Phase 3)**
- 4.0 Field-type inventory across all section schemas (text, textarea, bool, enum, image-ref, action, list-of).
- 4.1 Generic form engine rendering from JSON Schema + `x-ui` hints; state in a JS object, single serialize on submit; no `name$=` selectors, no manual renumbering.
- 4.2 Adopt for `contact_details` first, then remaining sections; custom `editor` slot stays for `media_grid`-class complexity.
- 4.3 Delete `pageSectionsEditorClient.ts` string-concatenation HTML once all editors are engine- or slot-based.

**Phase 5 — Scale polish**
- 5.0 Backend section/template module auto-discovery (mirror of 1.3).
- 5.1 Regenerate `docs/adding-a-section.md` to the new one-folder process; add a `sections/library/_template/` scaffold folder.
- 5.2 Acceptance test for the AI goal: scripted check that a new section folder passing schema+contract tests renders end-to-end with zero edits outside its folder. This test is the definition of done for the whole effort.

---

## Appendix: definition-of-done checklist per PR

- [ ] Scope limited to one step; no opportunistic edits
- [ ] Phase 0 characterization tests green (unchanged unless the step intentionally changes behavior, with the change called out in the PR description)
- [ ] `make main` boots; home + one legacy template render correctly in dev
- [ ] No writes to stored content outside Phase 3 steps
- [ ] New decisions captured in the relevant ADR, not in commit messages
