---
kind: readme
domain: none
status: current
---

# Backend

The saved-copy and Picture First page-fidelity import requirements and evidence are in
[site import](app/services/site_import/README.md); CLI entry points are under
`app/utils/scripts/`. Backend tests use temporary databases, never real data.

## Preserve an existing Picture First publication

First inspect `ops/live.sh keep_picture_first_look.py --site <slug>` (dry run). Only if the list is correct, run `ops/live.sh keep_picture_first_look.py --site <slug> --apply`. The command never initialises a database or creates settings. It lists the old and new value of every changed field, then commits the approved changes in one transaction. A second run on the preserved settings writes nothing.

The `picture-first` layout in the header editor represents the original per-screen logo, compact Home and lettering, which the six measured layouts cannot express. Its neutral companion controls are the backend Classic defaults with sticky off. The tested logo-bearing site with Home and child menu entries off needs exactly `header.layout_preset: logo-site-inline-split → picture-first` and `header.sticky: true → false`. Later changes to controls, Home membership or enabled children use settings-driven drawing. Classic defaults have not changed.

Published children formerly omitted from the header can be excluded explicitly in the plan. If that would affect related links, Home is already enabled, Home has populated doors, own-look lettering or centring cannot be matched, or the site or settings are missing, the command refuses before writing. No footer, content, theme or copy is rewritten.

| Entry | Purpose |
|---|---|
| [app/](app/README.md) | Application and services |
| [tests/](tests/README.md) | Backend test policy, layout and import verification |
| `alembic.ini` | Migration configuration |
| `pytest.ini` | Test configuration |
| `requirements-dev.txt` | Development dependencies |
