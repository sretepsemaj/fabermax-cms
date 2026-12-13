---
kind: readme
domain: none
status: current
---

# Backend

The saved-copy and Picture First page-fidelity import requirements and evidence are in
[site import](app/services/site_import/README.md); CLI entry points are under
`app/utils/scripts/`. Backend tests use temporary databases, never real data.

| Entry | Purpose |
|---|---|
| [app/](app/README.md) | Application and services |
| [tests/](tests/README.md) | Backend test policy, layout and import verification |
| `alembic.ini` | Migration configuration |
| `pytest.ini` | Test configuration |
| `requirements-dev.txt` | Development dependencies |
