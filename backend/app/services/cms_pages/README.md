---
kind: readme
domain: DES
status: current
---

# Page write policy

**Status:** Current
**Spec:** [Five-screen page designs](../../../../frontend/src/site/designs.md)

DES-ALL-3 checks the original request, not just the separately compiled content, before any row mutation. Invalid schema and unauthorized layout changes retain their own errors. Missing/reset content
on a section page starts with no sections. Media's schema-generated defaults remain valid
transport; controls do not advertise them.

DES-ONE-5: a page's template is home, content, contact or media (no unchecked `custom`
template), and home, content and contact pages hold slot sections only; the older section
types are refused by the page content schemas before the draw policy runs.

`show_children_as_dropdown` is a strict boolean in create and update payloads. New pages and existing rows at migration start with `true`; an omitted PATCH keeps the saved choice. `serialize_page_row` includes the value for admin reads, public reads and visitor snapshots.

DES-CNT-3: `_draw_policy.py` admits the schema-validated page-level `picture_split` on content/contact only. Neither reads nor writes supply a default. On a transition to Home without new content, `commands.py` and `_templates.py` use `content_for_home` to remove both story settings before checking and saving sections.

Home's saved menu membership can be edited like any page's, but Home cannot be nested under a parent (including via a direct create or update request).

Grandfathering consumes exact saved violation occurrences by identity/type/layout/field/value.
It permits metadata saves, unchanged legacy sections, moves/removal and allowed-field edits,
including Mary's old Home CTA action. Existing Home choices reserve occurrences, not new
shadowed sources or duplicate sections. Above the normal single-choice capacity, every
populated choice must match a saved identity/type/layout/field occurrence, including the
first choice. Prepending a new choice cannot spend the old effective choice's reservation
as a shadow; duplicate identities consume separate occurrences. The value-level checks
still protect undrawn fields and shadowed photos. A prior violation is not a budget for another one.
Unsupported custom source/CSS remain part of their opaque identity. Nothing repairs live data.
Normal schema/security, layout-ownership and DES-ORD-1 checks are not bypassed. Historic design values grant no exceptions.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `_nav.py` | Navigation-parent checks |
| `_paths.py` | Tenant-scoped path checks |
| `_serializers.py` | Existing page read projection |
| `errors.py` | Plain service errors |
| `preview.py` | Existing previews |
| `queries.py` | Page queries |
| `rules.py` | Existing template rules |
| `sections.py` | Section helpers |
| `template_gallery.py` | Internal recipe catalog and public sample page: one example per drawable story layout, within the story picture limit |
| `commands.py` | Shared build/create/update boundary, policy before mutation |
| `_draw_policy.py` | Shared-description projection, raw refusals, exact-occurrence grandfathering and safe defaults |
| `_picture_limit.py` | Existing tenant-scoped four-picture rule and non-increasing repair allowance |
| `_picture_sections.py` | Existing story-picture counting; contact photos excluded |
| `_templates.py` | Existing schema/template validation and default handling |
| `_layouts.py` | Existing layout ownership checks |

Evidence: backend/tests/services/cms_pages/test_draw_policy.py covers direct services,
real temporary-database HTTP paths, nested/raw refusals, messages, all templates, allowed
writes, atomicity, legacy changes/exchanges/duplication, tenant isolation and security.
R3-001 regressions repeat prepended CTA/strip writes through direct services and HTTP,
assert unchanged title/path/content after refusals, and retain legacy reorder/removal,
effective-choice edits, outright replacement and Mary's saved CTA edits.
The named picture_sections, page_title and contact_visit regressions retain their assertions;
legacy Home/media fixtures are seeded as existing rows, not accepted as new ignored content.
