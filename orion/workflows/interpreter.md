---
kind: reference
domain: none
status: current
---

# The Interpreter: "Ask Orion" in the Page Editor

Status: first version 2026-10-30 (templates-plan.md, T5b). Operators only
for now. Ask Orion is a panel that floats over the page editor (bottom left;
Help is bottom right). Code: `backend/app/services/orion/interpreter/`, the card
`frontend/src/features/pages/sections/admin/AskOrionCard.astro` and
`editor/ask.ts`. Layer 5 in `design-architecture.md`.

## What it is for

The owner says what should change on a page, in their own words: "remove
the get in touch band and put the series cards after the hero", "use the
soft background for the series cards", "turn the story into plain text
without the photo". Orion decides what that means for the page; code
carries it out; the editor shows the result **unsaved**, with Undo. Saving
the page keeps it.

## What Orion is sent

- The request.
- The site: its name, style guide, and pages (for links).
- The page: title, address, and its sections in order as the editor has
  them now (saved or not), each as a ref (`s1`, `s2`...), its template, look
  and values. Long text is shortened: Orion never needs to repeat it.
  Older kinds of section show as "other": they can be moved or removed.
- Every template with its looks and slots (`services/orion/templates_catalog.py`,
  shared with the import organizer).
- The site's photos placed on pages (`m1`...) and its collections.

## What it answers

```json
{"kind": "change",
 "summary": "I removed the band and moved the series cards after the hero.",
 "question": "",
 "order": ["s1", "s4", "s2", "s3"],
 "updates": [{"ref": "s4", "template": "", "variant": "soft_band", "values_json": "{}"}],
 "new_sections": []}
```

- `kind`: `change`; `question` when the request is too unclear ("make it
  nicer": it asks one short question); `elsewhere` when it is done on
  another screen ("make the buttons green": Site settings, with a link);
  `design` when no template can do it: the panel offers "Design it with
  Orion", which asks the section builder for a new section and adds it at
  the end, unsaved.
- `order`: the sections after the change; one left out is removed.
- `updates`: a new look, a new template, or slot values, for the sections
  the request is about. `{"from": "story"}` moves a slot's content whole
  (text Orion only sees shortened); `null` drops a slot on purpose.
- `new_sections`: new sections from templates, filled with the owner's
  words, photos by id, links and collections.

## Checks (code)

- Every ref, template, look, slot, photo and link exists.
- A template change keeps the values its slots share. Content the new
  template has no place for must be carried over into a slot of the same
  kind, or dropped on purpose with `null`; otherwise the answer is
  refused, so nothing is lost by accident.
- Every changed or new section passes the same checks as a save.
- Sections the answer does not touch come back exactly as sent.
- All problems go back at once; two attempts.

The editor lists what changed, in plain words, from code, not from the
model: "Removed Call to action “Get in touch”", "New look for Collections
“Series” (cards, on a soft background)".

## Cost

About 6,000 tokens in and 60 to 350 out per request with gpt-5.4, two to
five seconds: about two cents. Each call is logged (`view_orion_log.py`).
`ORION_INTERPRETER_MODEL` chooses the model.

## Learned on the first runs (Mary Silverwood's home page)

- Asked for a look a template does not have, it swapped to another
  template, which would have dropped the series cards. Code now refuses a
  change that loses content, and Collections got the soft background look
  most templates have.
- "Without the photo" was refused at first: dropping content on purpose
  is now said with `null`.

## Help, the chat

The chat at the bottom right of every admin screen is **Help**
(`services/orion/help/`, small model): it answers how-to questions from a
written guide to the admin (`help/guide.py`) and offers one button to the
right screen. Asked for a change to a page, it offers "Open <page> with Ask
Orion", which opens that page with the request in this panel (or fills the
panel, without a reload, when the page is already open). Help never changes
the site. The setup steps keep their own chat on their screens.

## Next

- Open it to site owners, with a monthly allowance, once it has been used
  on real sites for a while.
- Remember the conversation, so an answer to Orion's question continues it.
- Requests across pages ("add the press list to About too").
