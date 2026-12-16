---
kind: readme
domain: none
status: current
---

# Menu levels and operations

Home is absent from both admin menu levels and the hidden list. Its public membership is saved on the Home page; menu operations and undo do not edit that choice. Other included pages retain their ordered levels and children of an unavailable parent appear at top level. Changes, history and undo stay scoped to the active site. The dropdown switch affects only header drawing, not these editable levels.

| Entry | Purpose |
|---|---|
| `__init__.py` | Package |
| `errors.py` | Menu validation errors |
| `history.py` | Change snapshots and undo |
| `levels.py` | Ordered levels |
| `operations.py` | Validated menu changes |
| `queries.py` | Read tree and hidden pages |
