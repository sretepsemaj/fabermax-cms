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
| `frontend/src/pages/` | Astro addresses for the admin and public site |
| `frontend/src/admin/` | Owner and operator screens, CMS readers and publish adapters, grouped by Home tile |
| `frontend/src/admin/home/` | Home screen and tile definitions (documented source root) |
| `frontend/src/site/` | The visitor site drawing, Picture First (documented source root) |
| `frontend/tests/` | Tests of the documented source roots |
| `ops/` | Live operations runbook and scripts |

## Domain code registry

| Code | Spec |
|---|---|
| `DOC` | The FAS Documentation Standard 1.3.0, kept in FAS |
| `ARCH` | Layout and rules (this document) |
| `TST` | [Testing policy](TESTING.md) |
| `MED` | [Picture details](backend/app/services/media/media.md) |
| `DES` | [The visitor site drawing](frontend/src/site/designs.md) |
| `IMP` | [Moving a site into FaberMax](backend/app/services/site_import/site-import.md) |
