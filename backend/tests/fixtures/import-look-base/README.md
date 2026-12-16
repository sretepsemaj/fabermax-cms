---
kind: readme
domain: none
status: current
---

# Import look compatibility base

Verbatim pre-edit sources from the supplied worktree at
33ef4912b58d478aae84672ffa43018550ba70a4, frozen before implementation as
non-discoverable `.py.txt` fixtures. Git metadata points outside the container;
the supplied baseline identity is recorded, not claimed independently verified.

| Entry | Purpose |
|---|---|
| [manifest.json](manifest.json) | Full base commit, provenance and source SHA256 hashes |
| [backend/](backend/README.md) | Original relative Python source paths |

`tests/utils/scripts/test_import_squarespace_look_compat.py` verifies each hash,
restores these bytes as `.py` into a temporary backend, and invokes the ordinary
Python module loader in a bounded subprocess. The candidate uses the same loader,
Python environment, synthetic data and unchanged frontend. The worker is
`tests/support/helpers/import_look_compat.py`; no candidate output is a base golden.
