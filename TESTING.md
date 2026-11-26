---
kind: spec
domain: TST
status: current
appendix: none
---

# Testing policy

Every change is proven by tests before it merges. A test that cannot run fails and says why; it
never passes or skips quietly.

## What must pass

- Backend: `cd backend && python -m pytest` (pytest only). Every test gets a fresh temporary
  database from `tests/conftest.py`; tests never touch `backend/data/app.db`, the live database,
  `/srv/fabermax-cms` or `/etc/fabermax-cms`.
- Backend lint and types: `ruff check .` and `pyright`, both clean.
- Frontend: `astro check` with 0 errors, and `astro build` completes.
- Test paths mirror `app/` paths, shared helpers live in `tests/support/`, and each test checks one
  behavior and is named for it (see `CLAUDE.md`).

## Public pages at five screens

- Public pages are designed for the five screens in `backend/app/cms/screens.py`: phone upright
  (390 x 844), phone sideways (844 x 390), tablet upright (820 x 1180), tablet sideways
  (1180 x 820) and laptop (1440 x 900).
- A change to how a public page looks is proven in a real browser at all five sizes, with motion on
  and reduced: no sideways scroll, and the page shows what it should.
- Browser tests use Chromium through Playwright at the exact version in the FAS stage image; they
  run offline against a local build with seeded test data, never against a live site.

## Test data

- Mary Silverwood's site is the main test site for the five-screen page designs: tests use copies
  of her text and small shrunk copies of a few of her photos, kept under the tests as fixtures.
- Tests never read or change a live site, its database or its media; they use copies.

## Where tests run

- FAS runs every check in its stage image `localhost/fas-stage-fabermax-cms:py312-pw1.65.0`
  (Python 3.12 with the backend's packages, Node 22 with the frontend's packages, Chromium), with
  no network. When `backend/requirements*.txt` or `frontend/package-lock.json` change, the image is
  rebuilt from `~/.fabermax/projects/fabermax-cms/images/stage-fabermax-cms/` before the next run.
