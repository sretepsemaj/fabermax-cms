---
kind: reference
domain: none
status: current
---

# Backend tests

pytest, run from the repo root:

```bash
make test            # SQLite, a fresh temporary database per test
make test-postgres   # the same suite on Postgres (fabermax_cms_test)
```

No server is needed; tests call the app directly. They never touch
`backend/data/app.db`.

## Where things live

| Folder | What it holds |
| --- | --- |
| `api/endpoints/<admin\|public\|internal>/` | one file per endpoint module, or a folder with one file per route |
| `api/orion/` | Orion's routes |
| `services/`, `schemas/`, `db/`, `core/`, `utils/` | the matching `app/` folders |
| `support/contracts/` | response shapes, shared by every test that reads a domain |
| `support/payloads/` | request bodies and seed data |
| `support/helpers/` | URLs and small functions shared by a split folder |
| `fixtures/` | files read by tests: images, stored page content |

The rules (paths mirror `app/`, one behavior per test, helpers never copied)
are in the repo's `CLAUDE.md`.
