---
kind: readme
domain: DES
status: current
---

# Visitor export services

**Status:** Current
**Spec:** [Five-screen page designs](../../../../frontend/src/designs/designs.md), DES-ALL-4.

After existing route/media preflight and snapshot/media preparation, every snapshot invokes the bounded Node checker before any Astro build or source staging. Historical design values and local-demo builds use the same gate. Every drawing issue is recorded on the ExportRun; malformed checker output or
process failure is also a failed run, never permission to build.

Only an explicit own-look Picture First snapshot stages `frontend/public/fonts` into the
exporter's temporary public directory; Astro carries those original files and per-family
licences into the artifact. Default, absent and invalid historical Look choices retain the
original font-loading policy and do not require that asset package. A missing font package
still fails an own-look export closed. `test_own_look_export.py` checks both the gate and real
production staging with byte-for-byte asset checks; callers do not copy fonts into publicDir.

Astro runs directly so a timeout terminates the build rather than only an npm parent. Structured
PICTURE_FIRST_EXPORT_ISSUE payloads are validated before output truncation. Failure removes this
run's staged source and partial dist/repo, retaining diagnostic records and the input snapshot,
without touching previous successful runs. Repository shaping preserves the generated Picture
First 404.html and keeps explicit old-address redirects intact. The builder replaces the explicit
`@export-routes` marker in each staged dynamic route with its page, category or detail/grid enumerator.
Missing or duplicate markers abort staging; no drawing import or layout text is a patch anchor.
Media discovery/copy, publishing targets and live copy storage are unchanged.
The Picture First importer now calls draw_picture_first with the explicit --include-html
protocol, validating both ordered drawing issues and successful route HTML before any import
mutation. Existing check_picture_first callers retain their original protocol and behavior.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `builder.py` | Snapshot preparation, strict drawing gate, bounded static build, structured failures and run-local cleanup |
| `picture_first.py` | Snapshot Look detection, Node checker invocation and validated issue/marker protocol |
| `repo.py` | Shape publish-ready repo and preserve Picture First not-found output |
| `connection.py` | Existing repository connection |
| `errors.py` | Existing error handling |
| `manifest.py` | Existing ExportRun records and workspaces |
| `media.py` | Existing media discovery and copying |
| `preflight.py` | Existing route/media preflight |
| `publisher.py` | Existing publishing |
| `redirects.py` | Explicit old-address redirects only |
| `repository.py` | Existing repository operations |
| `snapshot.py` | Existing database snapshot and serialized files |
| `targets.py` | Existing publish targets |
| `types.py` | Existing service types |

Evidence: backend/tests/services/export/test_picture_first_export.py uses disposable DB/media
workspaces and real Node/Astro, including final artifacts and static-only Chromium. Existing
named picture_first, static_export_src, repo, local_demo and diagnostic_boundaries tests cover
unchanged boundaries. No real database, external service or dependency installation is needed.
