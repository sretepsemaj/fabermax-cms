---
kind: readme
domain: none
status: current
standard: 1.3.0
---

# FaberMax CMS

A multi-site website builder: a FastAPI backend (`backend/app`) and an Astro admin and public site
(`frontend/`). Artists' and businesses' sites are edited in the admin and published as static
sites. See [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) to work in it, and
[ops/README.md](ops/README.md) for live operations.

This project is built with the Fabermax Agent System (FAS). Only the folders listed as documented
source roots follow the documentation standard; the rest of the code predates it.

Documented source roots: `frontend/src/site/` · Test root: `frontend/tests/` · Testing policy: [TESTING.md](TESTING.md).

## Index

| Entry | Purpose |
|---|---|
| [architecture.md](architecture.md) | Layout and the domain code registry |
| [TESTING.md](TESTING.md) | Testing policy |
| [frontend/src/site/](frontend/src/site/README.md) | The visitor site drawing (Picture First) |
| [backend/app/services/media/media.md](backend/app/services/media/media.md) | Picture Size and offline Squarespace recovery: CLI usage and focused verification |
| [frontend/tests/](frontend/tests/README.md) | Tests of the documented source roots |
