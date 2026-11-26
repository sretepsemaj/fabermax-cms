---
kind: reference
domain: none
status: current
---

# Schema Audit

Phase 1 of `site-tenancy-plan.md`. Read-only audit of every model, API schema
and the services that shape stored data, graded against the Schema Standard
(M1-M8, S1-S8) in the plan. Audited 2026-10-26 at commit `1c38320` on
`feat/cms-foundation`.

Detailed findings, each with file:line, every reader of the field, the
proposed fix and its risk:

- `schema-audit-pages-media.md`: pages, page templates, media (P1-P29)
- `schema-audit-settings.md`: site config, site profile, header nav, footer (C1-C28)
- `schema-audit-platform.md`: auth, API envelope and errors, export, Orion schemas, DB setup (A1-A40)

## Overall

97 findings: 20 High, 36 Medium, 41 Low. Overall grade: C. The code is
consistent within each domain; the problems are drift between domains,
leftovers from earlier migrations, and validation the backend leaves to the
frontend.

| Area | Grade | Main reasons |
|---|---|---|
| Pages | B- | Sound logic; section content is not validated by the backend |
| Page templates | C | Two registries; vestigial `structured_fields` |
| Media | D | JSON in Text columns, string ids and dates, no request schema, slug bug |
| Site config | D | 13 compatibility mirror fields that cause real bugs |
| Site profile | C- | Two state fields, free-string status, logic keys hidden in metadata |
| Header nav | B- | Clean after bug #5; its own color and font fields are never rendered |
| Footer | C | Same dead fields as the header, plus the bug #5 freeze not yet fixed |
| Admin auth | C+ | Secure and well tested; naive datetimes, string-matched errors |
| API envelope and errors | C- | Validation, path and unhandled errors bypass the envelope |
| Export | D+ | Hard-coded customer repo, one global run history, failed publish reports success |
| Orion schemas | C- | Audit only, fixes later per the owner |
| DB setup | D | `create_all()` plus hand-written SQLite ALTERs |

## Verified independently

These claims were re-checked in the code after the audit agents reported:

| Finding | Confirmed |
|---|---|
| P1 media slug flips on every save | `ensure_unique_slug_db` matches the row being saved, so it appends `-2`, then flips back on the next save |
| C11 footer save freezes theme colors | Admin footer GET returns merged values, the same pattern as header bug #5 |
| A24 failed publish returns `ok: true` | `post_export_publish` catches every exception and returns success |
| A39 Postgres cannot start | `connect_args={"check_same_thread": False}` is passed for every database |
| C4 brand font cannot be cleared | The serializer falls back to the stored `brand.site_name_font` mirror |

## Bugs to fix before Phase 3

Real behavior bugs, not standards work. Each gets a failing test first, as with
bugs #1-#6.

| # | Bug | Risk |
|---|---|---|
| P1 | Media slug, and so its public URL, changes on every save | Medium |
| C11 | Saving the footer unchanged freezes theme colors (fix depends on decision 1) | Medium |
| P17 | One page with a long SEO title or empty title makes every page list return 500 | Low |
| C24 | Every export manifest names the site "site" | Low |
| A24 | A failed publish reports success (contract depends on decision 6) | Medium |

## Where every finding goes

| Batch | Findings | When |
|---|---|---|
| Bugs first | P1, P17, C24, A24 (C11 is fixed by batch 3d) | Before Phase 2, one fix per commit |
| Phase 2: Alembic | A38, A39 | Next phase |
| 3a Shared foundations | Timestamps: P4, C14, A1, A2, A3, A30. Errors and envelope: A7, A13, A14, A15, A16, A17, A18, P26, A11. Strict request schemas: C8, P18, A6. Auth responses: A4, A5. Naming: P14, C22. Cleanup: C21, A20, P29 | First, alone; touches every domain |
| 3b Media | P2, P3, P5, P6, P7, P8, P9, P10, P11, P12, P13 | After 3a, parallel |
| 3c Site config | C1, C2, C3, C4, C5, C6, C7 | After 3a, parallel; see decision 2 |
| 3d Header and footer | C9, C10, C11, C12, C13, C16, C25, C28 | After 3a, parallel; see decision 1 |
| 3e Site profile and i18n | C17, C18, C19, C20, C23, C26, C27 | After 3a, parallel |
| 3f Page content validation | P19, P20, P21, P22, P23, P24, P25, P27, P28 | After 3a; High risk, dry-run against stored pages and content proposals first |
| Phase 4-5: sites | P15, P16, C15, A12, A21, A22, A23, A25, A26, A27, A28, A29, A40 | With the tenancy work |
| Phase 6: signup | A8, A9, A10 | With invites that create sites |
| Orion, later | A19, A31-A37 | When Orion work resumes; the mirror part of A33 moves with 3c if decision 2 is accepted |

## Decisions for the owner

Recommendations are from the detailed reports; each needs a yes or a change.

**Needed before Phase 3 starts** (all four decided yes by the owner on 2026-10-26)

1. **Header and footer color and font fields** (C11, C12, C13). Nine fields
   are stored and editable but never shown, because the theme always wins.
   Recommendation: remove them; the site theme owns colors and fonts. This
   also removes the footer freeze bug. **Decided: remove, in batch 3d.**
2. **Site config compatibility leftovers** (C1-C5, A33). Thirteen duplicate
   fields cause real bugs. Removing them requires changing two Orion files
   that still write or describe the old shape (`services/orion/site_config/page_context.py`,
   `services/orion/site_config/setup/proposal.py`) and the frontend Orion
   theme definition. Recommendation: remove them in batch 3c and allow that
   limited Orion change, since leaving Orion writing the old shape keeps the
   bugs alive. **Decided: remove in 3c, including the limited Orion change.**
3. **Page section validation source** (P20, D7 in the pages report).
   Recommendation: Pydantic models in the backend are the source of truth,
   with JSON Schema exported for the frontend and Orion. **Decided: yes.**
4. **Validation errors in the envelope** (A13, O1 in the platform report).
   Recommendation: return the standard envelope with code `VALIDATION_ERROR`
   and a new `error.details` list. **Decided: yes, in batch 3a.**

**Can be accepted together** (5-10 all accepted as recommended by the owner on 2026-10-26)

5. Media: delete keeps the editorial status instead of also setting
   `archived`; drop unused columns but expose `alt_text`; keep `price` as
   display text; store no collection or category instead of "general" (pages
   report D1, D2, D3, D6).
6. Export: a failed publish returns `ok: false` with an error code; run
   history moves to an `export_runs` table (platform report O3, O4).
7. Pages: a template change between media and sectioned templates must send
   new content; remove `structured_fields` (pages report D4, D5).
8. Site profile: keep `status` with fixed values and drop `is_active`; keep
   the `site_profiles` table name (settings report D3, D4).
9. Naming: PUT bodies are `XReplace`, PATCH bodies `XUpdate`; site profile
   moves to PUT; Orion keeps its own Context, Summary, Decision and Proposal
   names (settings report D5, platform report O8).
10. Auth: the 401 from the login check keeps reporting `admin.auth`; error
    codes only get their casing fixed; email becomes the login identity and
    legacy password hashes are upgraded on login, both in Phase 6 (platform
    report O2, O5, O6, O7).

## Test coverage notes

- Already recorded as strict expected failures: S2 and the validation
  envelope for footer, header nav and site config; the page path error
  envelope; media error code casing; upload 413; media price clearing; i18n
  locale not enabled.
- Not yet recorded and to be added with their fixes: P1, P17, P18, P20, P21,
  C4, C5, C9, C11, C18, C24, and S2 for site profile and i18n.
- No pytest endpoint coverage for export or Orion yet.
