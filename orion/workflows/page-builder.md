---
kind: reference
domain: none
status: current
---

# The Page Builder: One Card for the Form, the Gallery and Orion

Status: written 2026-10-30, after building Joyce's and Mary's home pages by
hand and with Ask Orion. Plain words first; notes for the builder at the
end of each part. Fits layer 2 (templates) and layer 5 (Orion) of
`design-architecture.md`, and builds on the cards of `template-library.md`.

## What went wrong on real pages

All on 2026-10-30, adding to Joyce's and Mary's home pages:

- **"Page content does not fit its template: content.sections.0.slot_section:
  Value error, the image in "photo" needs a description (alt text)."** A
  photo was picked; the form did not fill its description, said nothing,
  and the save failed with a developer's message.
- **"…the link in "link" must go to a page (/about), a site (https://...),
  an email (mailto:) or a phone (tel:)."** A card was added with a link
  whose address was not one yet; again only at save, and in code words.
- **"Add item" on a section, without knowing it was the contact template.**
  Nothing showed what was being added or where it would appear.
- **Grey sample text that looks like data.** Empty fields show examples
  (written from Joyce's jewelry) as if they were the page's words.
- **Photos are hard to find.** The picker shows the 24 newest; Ask Orion
  sees only photos already placed on pages, not the pieces in collections.
- **No way to choose a whole page.** Owners coming from Squarespace or Wix
  think "pick a design", not "add a hero, then a showcase, then...".

## Why: the form does not read the card

How a section is edited today:

```
Template (design + slots)  ->  Form (one field per slot)  ->  Values  ->  Page
                  \-> Card (job, hints, use when)  ->  Orion only
```

The form is made straight from the template's slots, so it speaks the
template's code names ("link", "action", "items"), checks nothing until the
page is saved, and then shows the server's message as it is. Everything we
taught the card for Orion (what each part is for, examples, when to use the
template) barely reaches people.

## The rule: one card, read by everyone

```
                        /-> the gallery    (what to add: pictures, use when)
Template + its CARD ---+--> the form       (labels, help, pickers, checks)
                        \-> Orion          (choosing and filling)
```

The card is the one place that knows a template; the gallery, the form and
Orion all **read** it, none keeps its own copy (the "point, never copy" rule
of `design-architecture.md`). Improve a card and the form, the gallery and
Orion all get better together; add a template with its card and it appears
everywhere, properly described.

## What the card holds

Today: name, purpose, job, page kinds, use when, don't use when, looks with
moods, slots with a hint and an example each. Added:

| Card part | Example (Features) | Used by |
|---|---|---|
| **Field names** people read, per slot | `cards.link` -> "Card button", `action` -> "Button" | form, errors |
| **Item name** for a list, singular | "card", so "Add a card", "Card 2" | form |
| **Rules** per slot, the server's own | a link: a page, a site, an email or a phone; a photo: a description | form checks, errors |
| **Pictures** of each look | the screenshot check's picture, calm theme, desktop | gallery |

The rules are the ones the server already enforces (`values.py`); the card
states them so the form can check the same thing as you type. The server
still checks everything on save.

## The form, field by field

- **Text and paragraphs:** the field's name and help from the card, a
  character count near the limit, and the example shown **below** the
  field as "Example: …", never inside it as grey text that looks like data.
- **Photo:** a picker with **search** and a **collection filter** (Necklaces,
  Pastels), not only the 24 newest. Picking a photo fills its description
  from Media (its alt text, else its title); the description stays editable
  and is asked for, in place, if the photo has none.
- **Link:** a picker, not a free address. Choose **one of your pages** (a
  list of the site's pages, collections and categories included), or
  **a website**, **an email** or **a phone**; the right address is built
  (`mailto:`, `tel:`, `https://`) and nothing invalid can be typed.
- **Collection:** a choice of the site's collections and their categories.
- **List:** "Add a card", "Add a question", from the item name; each item
  titled ("Card 2: Necklaces"), with move and remove.
- **Checks as you type**, from the card's rules: a problem shows at its
  field in plain words, and the Save button says what is left ("2 things
  to fix") and jumps to the first.
- **Server messages in plain words**, when one still gets through:
  "Section 1, Contact and visit: the button needs an address" instead of
  "content.sections.0.slot_section".

## Adding a section: a gallery, not two dropdowns

"Add section" opens a gallery:

- grouped by **job**: Opening, Showcase, Story, Proof, Information, Next
  step, so people pick by what they want the section to do;
- each template as a **picture**, with its name and its "use when" line,
  and its looks as small pictures to choose from;
- the pictures are the screenshot check's, so they are always the
  templates as they are now;
- picking adds the section **below the one you are on**, opens its form, and
  scrolls to it; its fields start empty, with examples as help.

Older kinds of section (the ones before templates) stay on pages that use
them but are no longer offered for new sections.

## Seeing it: Preview, then a live preview

- **Preview** (done, 2026-10-30): the page with unsaved changes in a new tab.
- **Live preview, later:** the section being edited drawn beside its form
  as you type, with the site's theme and the real template.

## Choosing a whole page: "Choose a design"

For a page as a whole, a button **Choose a design** shows three to five
designs for that kind of page as pictures, for a maker's home page:

| Design | Sections, by job |
|---|---|
| Gallery first | hero over a photo, showcase, story, next step |
| Story first | story, showcase, quote, next step |
| Simple | hero, two or three big cards (Joyce's home page) |
| Shop | featured piece, showcase, collections, next step |

A design is a page recipe (`app/cms/starters/`): templates and looks in an
order, nothing more. Picking one asks Orion to **fill it with the page's
own words and the site's photos** (the import organizer's rules: nothing
invented, nothing lost), shown unsaved with Preview, Save and Undo, so a
design can be tried and dropped. About two cents a try. Better templates
make every design better at once.

## Photos Orion can use

Ask Orion and "Choose a design" see, besides the photos on pages, each
collection's and category's best pieces (featured first, then newest) with
their titles and descriptions, so "use a necklace photo for the Jewelry
card" works.

## Milestones

Each ships on its own, smallest first:

- **P1, no more save errors:** photo descriptions filled from Media; the
  link picker; checks at the field as you type; server messages in plain
  words; examples below fields, written neutrally (not Joyce's words).
  Done 2026-10-30.
- **P2, the gallery:** "Add section" as pictures grouped by job, with use
  when; field names and item names from the card. First step done
  2026-10-30: templates sit in a folder per job; "Add a section" is one
  Template choice grouped by job and limited to the page's kind (home,
  content and about, contact), then its Look and "Use it for…", added below
  the open section; "Show all" lists every template and the older kinds of
  section (the contact form among them); fields carry the card's names
  ("Card link", "Who said it") in the form and in save messages, and lists
  say "Add a card", "Card 2". The pictures come next.
- **P3, finding photos:** search and collection filter in the picker;
  Orion sees the collections' best pieces.
- **P4, Choose a design:** page designs from the starters' recipes, filled
  by Orion, with Preview and Undo.
- **P5, live preview** beside the form.

The better templates (step 3b of `template-library.md`) run alongside:
each makes the gallery, the designs and Orion's choices better.

## Notes for the builder

- The card: `BuiltinLayout` (`app/cms/slot_layouts/template.py`) gains
  `field_labels` (slot path to name), `item_names` (list name to its
  singular) and per-slot `rules`; `builtin_layout_list()` serves them to the
  editor with the rest of the card. Rules are written once and enforced by
  `values.py`; the editor reads the same rules from the card, never its
  own copy.
- The form is `frontend/src/features/pages/sections/admin/editor/slot.ts`
  (fields), `fields.ts` (the photo picker), `read.ts` (reading values back).
- Errors: the page save path (`services/cms_pages/_templates.py`,
  `content_invalid`) turns a validation error into "Section N, <template
  label>: <field name> …" using the card.
- Gallery pictures: a script copies the approved screenshot check pictures
  (calm theme, 1280, short words) as small images into the frontend's
  public folder, run and committed with any template change, so the live
  site has them.
- Designs: recipes in `app/cms/starters/`; filling them reuses the import
  organizer's outline checks (`site_import/apply/outline*.py`) on a page's
  own content.
