---
kind: readme
domain: DES
status: current
---

# Page features

**Status:** Current
**Spec:** [Five-screen page designs](../../designs/designs.md)

DES-ALL-3's Picture First-only editor consumes the shared draws.json through draws.ts.
The existing EditPage settings load gates Home/content/contact recursive section controls
and the media heading/intro/title form. Unsupported saved sections retain opaque data,
move/delete/undo and a read-only note; supported sections omit undrawn values on submit.
The new-write projection never runs on public input. Backend policy remains authoritative.
Classic pickers, forms and serialized content are unchanged. Title and four-picture guards
still run on whole-page edits. No diagnostic requests or notices were added.

| Entry | Purpose |
|---|---|
| [admin/](admin/README.md) | Settings handoff, editing and unchanged drawing diagnostics |
| `core/` | Page types and path rules |
| [public/](public/README.md) | Public loading and unchanged visitor recovery |
| `sections/` | Shared sections and Picture First recursive controls, opaque legacy round trips and effective Home-choice guards |
| `templates/` | Existing templates and Picture First-only media form/serialization |

Evidence: frontend/tests/features/pages/admin/draws-editor.test.mjs builds actual EditPage
components in a disposable Astro tree, uses real built-in metadata and Chromium, and submits
through the actual action route with its backend faked. The existing title, picture-limit
and drawing-notices tests retain their behavior assertions.
