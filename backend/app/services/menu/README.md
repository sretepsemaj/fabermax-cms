---
kind: readme
domain: none
status: current
---

# Menu levels and operations

`levels.py` includes pages according to their saved `show_in_nav`, including Home. `operations.py` permits Home visibility, ordering and renaming, but never groups it beneath another page. Children of an unavailable parent appear at top level. Changes, history and undo stay scoped to the active site.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `errors.py` | Menu validation errors |
| `history.py` | Change snapshots and undo |
| `levels.py` | Ordered levels |
| `operations.py` | Validated menu changes |
| `queries.py` | Read tree and hidden pages |
