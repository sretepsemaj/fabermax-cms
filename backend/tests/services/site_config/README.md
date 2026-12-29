---
kind: readme
domain: none
status: current
---

# Site configuration tests

- `test_story_words_colors.py`: recent story dot requests and persisted JSON, safe historical reads, tenant isolation, unrelated saves, clear and export.
- `test_look.py`: default/invalid Look, PUT/PATCH preservation, public and snapshot settings,
  changed-font-only rejection before mutation, historical font preservation, and packaged
  catalogue parity through importlib.resources. Uses only disposable test database fixtures.
- `test_editor_saves.py`: repeated form-shaped authenticated writes preserve sparse, empty and historical theme fields in storage.
- `test_serializers.py`: existing safe historical settings and default serialization.
- `palette/`: existing palette validation and derived-colour tests.
