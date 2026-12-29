---
kind: readme
domain: DES
status: current
---

# CMS definitions

Slot value validation names the failing nested field for malformed links and photos. These schema checks still apply to existing layouts as well as new Picture First sections.

**Status:** Current
**Spec:** [Five-screen page designs](../../../frontend/src/designs/designs.md)

DES-ALL-3's picture_first_draws.json is an identical-byte mirror of
frontend/src/designs/picture-first/draws.json. The frontend original owns new-write
capabilities separately from immutable public-rendering compatibility. The Python loader
uses a package resource; service enforcement lives in services/cms_pages/_draw_policy.py.
Transport/default exceptions and Home legacy choice reservations are explicit policy data,
not additional editable choices. Doorways adds a Home-only built-in with strict raw schema validation before compilation; its photo/link controls reuse the ordinary slot metadata.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `demos/` | Content values for the private Blueprint demonstration |
| `design_families/` | Existing design-family definitions |
| `scenes.py` | Existing scene registry |
| `screens.py` | Existing five-screen vocabulary |
| `starters/` | Existing starter definitions |
| `picture_first_draws.json` | Shared nested drawing/write description and compatibility/default exceptions |
| `picture_first_draws.py` | DRAWS loader naming the frontend original |
| `slot_layouts/` | Retained slot definitions, compiler and security validation; not a visitor renderer |
| `slot_layouts/templates/showcase/doorways.py` | DES-HOM-2 Home-only ordered picture/title/button list, exposed through ordinary recursive slot controls |
| `templates/` | Existing template definitions and validation |

Evidence: backend/tests/services/cms_pages/test_draw_policy.py checks byte parity,
raw pre-compilation refusals and normal security/schema checks through direct services
and temporary-database HTTP writes. Frontend draws.test.ts checks complete Mary output.
