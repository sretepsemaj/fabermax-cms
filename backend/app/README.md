---
kind: readme
domain: none
status: current
---

# Backend application

Saved-copy imports: [services/site_import](services/site_import/README.md),
invoked by `utils/scripts/import_squarespace.py`.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `main.py` | Application entry point |
| `api/` | API endpoints |
| `cms/` | CMS definitions and starters |
| `core/` | Configuration |
| `db/` | Database setup and migrations |
| `i18n/` | Translations |
| `models/` | Database models |
| `schemas/` | Validated input/output shapes |
| [services/](services/README.md) | Domain operations, including site import |
| `utils/` | Shared utilities and command-line scripts |
| `requirements.txt` | Runtime dependencies |
