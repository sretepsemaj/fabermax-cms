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
Saved values outside the offered controls survive a save. Title and four-picture guards
still run on whole-page edits. No diagnostic requests or notices were added.

DES-CRD-1: `sections/admin/editor/storyCard.ts` keeps one numbered disclosure with the existing move/delete buttons. `slot.ts` builds Picture, Words, Button and Look from the filtered story slots and reads their direct field wrappers, without descending into nested list items. `fields.ts` and `slotLink.ts` opt in to story-specific preview sizing and labels; the picker and link behavior are shared. `checks.ts` names invalid story fields by their part headings in the save-error list. `summary.ts` keeps the bar numbered and `init.ts` keeps its expanded state on the disclosure button.

DES-CRD-2/3: `sections/admin/editor/slot.ts` offers Picture size and Picture side on Picture First story cards. Each Same as site removes only its own setting. `PageSectionsEditor.astro` no longer offers a page-wide split; `editor/init.ts` preserves the saved `picture_split` through section operations and submission for historical settings too.

DES-CRD-4: `slot.ts` reads explicit alignment, size and colour with the picture controls. `editor/storyColors.ts` keeps a story’s colour separate from the site’s recent dots, using the existing site-config PATCH and palette contrast function. Undo restores the section with the current dots. A low-contrast warning does not enter the form’s validation path.

DES-CRD-5: `storyColors.ts` offers Black and White between the named site dots and recent colours. An exact match in the normalized site palette keeps its site name instead of adding a second dot. Choosing a fixed dot saves only the section’s `words_color`; it does not update the site’s recent colours.

DES-LNK-1 adds per-paragraph help on Picture First only: paragraphHelp.ts supplies the
sentence to generated slot controls (including nested list templates), typed legacy
controls and the server-rendered media introduction. It reuses the same design flag;
no new settings request, editor syntax or serialization is introduced.

| Entry | Purpose |
|---|---|
| [admin/](admin/README.md) | Settings handoff, editing and unchanged drawing diagnostics |
| `core/` | Page types and path rules |
| [public/](public/README.md) | Public data and terminal Picture First response, including visitor recovery |
| `sections/` | Shared sections and Picture First recursive controls, opaque legacy round trips and effective Home-choice guards |
| `templates/` | Editor components, section registries/defaults and media schema/serialization; no visitor templates |

Evidence: frontend/tests/features/pages/admin/draws-editor.test.mjs builds actual EditPage
components in a disposable Astro tree, uses real built-in metadata and Chromium, and submits
through the actual action route with its backend faked. The existing title, picture-limit
and drawing-notices tests retain their behavior assertions.
