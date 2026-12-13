---
kind: readme
domain: DES
status: current
---

# CMS definitions

**Status:** Current
**Spec:** [Five-screen page designs](../../../frontend/src/designs/designs.md)

DES-ALL-3's picture_first_draws.json is an identical-byte mirror of
frontend/src/designs/picture-first/draws.json. The frontend original owns new-write
capabilities separately from immutable public-rendering compatibility. The Python loader
uses a package resource; service enforcement lives in services/cms_pages/_draw_policy.py.
Transport/default exceptions and Home legacy choice reservations are explicit policy data,
not additional editable choices. No compiler, template, schema or visitor translation changed.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `demos/` | Existing demonstration definitions |
| `design_families/` | Existing design-family definitions |
| `scenes.py` | Existing scene registry |
| `screens.py` | Existing five-screen vocabulary |
| `starters/` | Existing starter definitions |
| `picture_first_draws.json` | Shared nested drawing/write description and compatibility/default exceptions |
| `picture_first_draws.py` | DRAWS loader naming the frontend original |
| `slot_layouts/` | Existing built-ins, metadata, compiler and security validation |
| `templates/` | Existing template definitions and validation |

Evidence: backend/tests/services/cms_pages/test_draw_policy.py checks byte parity,
raw pre-compilation refusals and normal security/schema checks through direct services
and temporary-database HTTP writes. Frontend draws.test.ts checks complete Mary output.
