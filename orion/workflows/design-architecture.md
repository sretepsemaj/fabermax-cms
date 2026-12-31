---
kind: reference
domain: none
status: current
---

# Design Architecture: How a FaberMax Page Is Put Together

> Since DES-ONE-7 (2026-12-31) the section library holds only the ten layouts Picture First
> draws; templates named below that are not among them were removed. This note is kept for its
> reasoning; `frontend/src/site/designs.md` is the current contract.

Status: written 2026-10-29, before animations and more templates are
built, so each new piece has one right place. Plain words first; file
names are at the end of each part for whoever builds it.

## The idea in one paragraph

A FaberMax page is built like a house from a catalog. **FaberMax designs
the parts** (sections, their looks, how they move) once, by hand and
well. **The account picks its finishes** (colors, fonts, sizes, how lively
the motion is). **The owner brings the content** (words, photos, PDFs).
**Orion is the builder**: it reads the content, understands it, and decides
which parts to use and what goes where. Code inspects Orion's work before
anything is built, so the builder can never damage or invent the
owner's content.

## The five layers

Think of them stacked: each layer **points at** the ones below it and
**never copies** them.

| # | Layer | Answers | Decided by | Example |
|---|---|---|---|---|
| 1 | Theme | What does this account look like? | the account | Mary's site: warm off-white, serif headings, airy spacing, subtle motion |
| 2 | Templates and looks | What shapes can a section take? | FaberMax, by hand | "Story" with the photo left, right, or no photo |
| 3 | Motion | How do things move? | FaberMax, by hand | "rises into place as you scroll" |
| 4 | Content | What does it say and show? | the owner (or the import) | Mary's biography, 109 pastels, 8 press PDFs |
| 5 | Semantics | Which template, which look, what goes where? | Orion, checked by code | "her CV becomes titled text sections on About" |

### Why "point, never copy" matters

- A section on a page stores only **"story, look: photo left"** and its
  content. It does not store the design. So when FaberMax improves the
  Story template, **every site using it gets better at once**, with
  nothing to migrate and no page to save again.
- Templates never contain a color or a font, only the theme's names for
  them ("the accent color", "the heading font"). So **changing an
  account's theme reaches every template at once**.
- Orion never writes design or animation code, and never retypes the
  owner's words. It **points**: at a template by name, at a look by name,
  at a paragraph by id. So **a model's mistake can be refused, never
  shipped**.

## Layer 1: the theme (the account's finishes)

Every account has one theme. Templates read it; nothing else sets colors,
fonts or sizes.

| Part | Choices today | What it changes |
|---|---|---|
| Colors | text, muted text, background, soft background, accent, borders | every template's colors |
| Fonts | heading, body, menu | every template's type |
| Text size | smaller, standard, larger | all text, from the body size up |
| Contrast | subtle, balanced, dramatic | how much bigger headings are |
| Spacing | compact, comfortable, airy | the room between and around things |
| **Motion (new)** | **none, subtle, lively** | **how far, how fast and how many things move** |

Motion becomes the fourth plain choice next to text size, contrast and
spacing. It is the account's personality: lively for a young jewelry
brand, subtle for an artist's estate, none for someone who wants a still
site.

*For the builder:* `SiteThemeScale` in `backend/app/schemas/site_config.py`
gains `motion`; the theme writes it out as CSS variables
(`--site-motion-distance`, `--site-motion-duration`, `--site-motion-stagger`)
like the other scale choices.

## Layer 2: templates and looks (the parts)

A **template** is one kind of section: a hero, a story, a list of press
links. It has **slots** (the places content goes: a title, a photo, a
list of pieces) and **two to four looks** (photo left or right, on a soft
background, three across or two).

Rules every template follows:

1. **Designed by hand**, from FaberMax's building blocks (the `fm-`
   components) and the theme's variables only.
2. **Checked by screenshots** at phone and desktop width, with the
   largest text and spacing, on at least two very different themes, with
   long and short content.
3. **Every word and photo is a slot**, so people can edit it; the
   template itself has no words.
4. **A look changes only the arrangement**, never the slots. Switching
   looks is free and instant and never loses content.
5. **Each slot has a hint** ("a heading of a few words") for people and
   for Orion, and an example shown as grey sample text.
6. **Motion is marked by role** (layer 3), never written into the
   template as an animation.

Templates are shared through **tags**: a bakery and a jeweler both use
"story" and "testimonials"; only the jeweler gets "collections".

*For the builder:* one module per template in
`backend/app/cms/slot_layouts/templates/<job>/`, registered in `builtin.py` and
listed in `SlotLayoutKey` (`schemas/page_content/slot_section.py`).

## Layer 3: motion (how things move)

The rule: **templates say what moves; the account says how much; the
visitor can always say no.**

### What moves: motion roles

A template marks its parts with a **role**, a plain name for the job the
movement does. FaberMax keeps a short list of roles, each designed once:

| Role | What the visitor sees | Typical use |
|---|---|---|
| reveal | rises gently into place as it scrolls into view | headings, a block of text (exists today as `fm-reveal`) |
| reveal-in-turn | items arrive one after another | cards, a row of pieces, steps |
| photo-zoom | a photo grows slightly when pointed at | piece cards, collection cards (exists in some templates) |
| photo-drift | a large photo moves a little slower than the page | a hero's big photo |
| emphasis | a line or underline draws itself in | a key quote, a call to action |
| scene | a theme-coloured backdrop dissolves while a section gently settles into view | opt-in sections on a narrative homepage or service page |

The scene role is implemented in `frontend/src/styles/motion/scenes.css`,
imported by the shared component stylesheet. A recipe selects it through
`settings.transition = "scene"`; it does not alter every use of that template.
The theme supplies `scene-distance` and `scene-scale` (none: 0/1, subtle:
1.5rem/0.985, lively: 3rem/0.97). Content stays opaque and in document flow;
only its background dissolves. A page-level control can disable the effect,
and keyboard focus holds a scene still. Reduced motion, motion none, no
JavaScript and unsupported scroll timelines produce a still page.

New roles are added to this list, designed and checked once, and then any
template may use them. A template never invents its own movement.

### How much: the account's motion choice

| Motion | reveal distance | speed | items in turn | photo-drift |
|---|---|---|---|---|
| none | nothing moves | | | off |
| subtle | small | slow, calm | short gaps | off |
| lively | larger | quicker | clear rhythm | on |

The same template therefore feels calm on Mary's site and energetic on a
young brand's, without being a different template.

### The visitor always wins

People who ask their phone or computer for **reduced motion** get none,
whatever the account chose. Browsers that cannot do scroll animation show
everything in place. Motion never hides content: a part that has not
moved in yet is still there to read and to search.

*For the builder:* roles are classes in `frontend/src/styles/components.css`
(`fm-reveal`, then `fm-reveal-in-turn`, ...), each reading the motion
variables from layer 1, each inside `prefers-reduced-motion:
no-preference`. The section builder's list of components
(`services/orion/section_builder/contract.py`) is kept in step.

## Layer 4: content (what the owner brings)

Words, photos with descriptions, PDFs, and the collection of pieces with
their categories. Content belongs to the owner: **nothing above this
layer may invent it**. An import copies it faithfully; Orion arranges it;
people edit it.

*For the builder:* pages in `cms_pages` (sections and their slot values),
images and pieces in `media`, documents under `media/sites/<id>/files/`.

## Layer 5: semantics (Orion, the builder)

Orion's job is **understanding and choosing**, not designing:

- reading what content means ("this is the rest of her biography", "this
  page only repeats the menu", "this is a list of exhibitions");
- choosing the template and look that suit it;
- choosing the order of sections and the menu;
- placing content into slots **by pointing at it**;
- suggesting the account's theme choices, motion included ("an artist's
  estate: subtle").

Everything Orion proposes goes through code checks (does the template
exist, does every id exist, does every link go somewhere, is every old
page used or dropped with a reason) and then **a person approves it**
before the site changes.

Orion appears in three places, all with the same rules:

| Where | What it does | Status |
|---|---|---|
| Import organizer | plans a whole imported site | removed 2026-12-31 (DES-ONE-6) |
| "Ask Orion" in the editor | one request on a page: "put my new necklaces first" | done for operators (T5b, `interpreter.md`) |
| Section builder | designs a new section when no template fits | exists, the fallback, offered by Ask Orion |
| Help (the chat) | answers how-to questions, points to the right screen or to Ask Orion; changes nothing | done (`interpreter.md`, Help) |

## How to add things the right way

**A new template.** Design it by hand in its own module with slots, two to
four looks, hints and examples; mark moving parts with roles; check the
screenshots; tag it for the business types it suits. Orion can use it
the moment it is registered, because Orion reads the catalog.

**A new animation.** Design it as a new role in layer 3, reading the
motion variables, off for reduced motion. Then add the role to the
templates that should have it. Never put an animation inside one
template only.

**A new account style** (say, "bold"). It is a theme: colors, fonts,
scale and motion choices together. No template changes.

**A new business type** (a bakery). A starter: its page recipes (which
templates, which looks, in which order) and a first style guide, reusing
the shared templates and adding a few of its own (a menu and opening
hours).

**A new Orion skill.** A contract (what it is given, what it answers), a
check in code for everything it answers, a person's approval before
anything changes, and its cost logged per call.

## What exists today and what is next

| Piece | Today | Next |
|---|---|---|
| Theme | colors, fonts, text size, contrast, spacing | the motion choice |
| Templates | 16 templates, 3 looks each | more as customers need them |
| Motion | the account's choice (none, subtle, lively) and the roles fm-reveal, fm-in-turn, fm-enter, fm-zoom, fm-drift, on every template (done 2026-10-30) | emphasis (a line drawing itself in) |
| Content | pages, pieces, documents (PDFs) | a place in the admin for documents; links inside paragraphs |
| Semantics | import organizer, Ask Orion (operators), section builder | Ask Orion for owners; Orion suggests the theme and motion |

## Checklist for every change

- Does it live in **one** layer only?
- Does it **point** at the layers below rather than copy them?
- Does it use the **theme's variables**, never its own colors, fonts or
  sizes?
- If it moves: is it a **role**, scaled by the **account's motion
  choice**, and **off for reduced motion**?
- If Orion decides it: is the answer **checked by code** and **approved by
  a person**?
- Has it been **seen in screenshots** at phone and desktop width?
