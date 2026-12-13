---
kind: spec
domain: ARCH
status: current
appendix: none
---

# FaberMax CMS — Architecture

**Status:** Current layout. Most of the code predates the documentation standard and is described
in [CLAUDE.md](CLAUDE.md); new work is documented in the source roots named in
[README.md](README.md).

## Layout

| Folder | What it holds |
|---|---|
| `backend/app/` | FastAPI backend: models, schemas, services, endpoints |
| `backend/tests/` | Backend pytest suite, mirroring `backend/app/` |
| `frontend/src/` | Astro admin and public pages |
| `frontend/src/designs/` | Five-screen page designs (documented source root) |
| `frontend/tests/` | Tests of the documented source roots |
| `ops/` | Live operations runbook and scripts |

## Domain code registry

| Code | Spec |
|---|---|
| `DOC` | The FAS Documentation Standard 1.3.0, kept in FAS |
| `ARCH` | Layout and rules (this document) |
| `TST` | [Testing policy](TESTING.md) |
| `MED` | [Picture details](backend/app/services/media/media.md) |
| `DES` | [Five-screen page designs](frontend/src/designs/designs.md) |
| `IMP` | [Moving a site into FaberMax](backend/app/services/site_import/site-import.md) |
