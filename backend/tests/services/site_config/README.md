---
kind: readme
domain: none
status: current
---

# Site configuration tests

- `test_look.py`: default/invalid Look, PUT/PATCH preservation, public and snapshot settings,
  changed-font-only rejection before mutation, historical font preservation, and packaged
  catalogue parity through importlib.resources. Uses only disposable test database fixtures.
- `test_serializers.py`: existing safe historical settings and default serialization.
- `palette/`: existing palette validation and derived-colour tests.
