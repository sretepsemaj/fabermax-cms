---
kind: reference
domain: none
status: current
---

# Templates Plan: Sections, Pages and Sites by Business Type

> Since DES-ONE-7 (2026-12-31) the section library holds only the ten layouts Picture First
> draws; templates named below that are not among them were removed. This note is kept for its
> reasoning; `frontend/src/site/designs.md` is the current contract.

Status: drafted 2026-10-29. T1 done (looks, tags, hints and sample text
on the three built-in layouts). T2 done (eleven templates, three looks
each, and the templates page). T3 done (the maker studio type, four maker
templates, recipes and starter). T4 done (Joyce on the maker starter). T5 done
(the import organizer, Ask Orion). Next: T6. Replaces the order of S5 and S6 in
the agent-sections plan (removed with the section builder, DES-ONE-6): hand-designed templates come first, and the
agent's main job becomes choosing and filling them, not designing.

## Goal

A new customer picks what kind of business they are and gets a complete,
good-looking site on day one: the right pages, each made of sections that
suit that kind of business, with clear placeholders for their words and
photos. Orion fills and adjusts it from plain words. Designing something
new is the exception.

The offer stays the same: **you bring the content, FaberMax designs it.**
What changes is who designs: FaberMax designs the building blocks once, by
hand and to a high standard; the agent picks, arranges and fills them.

## Why the order changes

S4 (2026-10-29) gave the section builder its first real runs on Joyce's
site. It works and is cheap (about 8 cents a section), but the results are
plain:

- **It designs blind.** It writes HTML and CSS and never sees the result.
- **It sees one section, not the page** around it.
- **It starts from nothing** every time; the only examples are three plain
  built-in layouts.

Each of these can be improved, but a strong model designing from scratch
will stay uneven. Choosing among good designs and filling them is work
models do reliably and cheaply. So: good designs first, then the agent.

## Three levels

| Level | What it is | Example for a maker |
|---|---|---|
| **Section template** | one building block, with a few variants | collection showcase; story beside a photo |
| **Page recipe** | a page made of chosen templates, in order | home: hero, new pieces, the story, collections, visit |
| **Site starter** | the whole set: pages, menu, a theme suggestion, a first style guide | Home, Jewelry (Earrings, Necklaces...), About, The material, Commissions, Contact |

A recipe **refers to** templates; it holds no copies. Improving a template
improves every recipe and every new site that uses it. Once a section is
on a customer's page it is theirs to edit, and it always follows their
theme, so color and font changes reach it.

## Business types

The site profile already knows 19 types, each with starter pages
(`services/site_profile/_site_profile_types.py`: home service, food
service, creative service, product business, ...). Orion's signup asks
what the business does and picks one. This plan builds on that list.

None fits makers and artists, who show or sell work they make: Joyce
(jewelry), Wendy (painting), potters, woodworkers, photographers selling
prints. A new type, **maker studio**, comes first, because both real
customers are makers.

Templates are shared through tags, not copied:

- **Shared core**, tagged for every type: hero, story, features, quote,
  testimonials, FAQ, call to action, contact and visit, gallery strip.
- **Type sets**, tagged for one or a few types: for makers a piece
  showcase, the material or process, collections, commissions; for food
  a menu and hours; for services a list of services and how it works.

A bakery and a jeweler both use "story" and "testimonials"; only the
bakery gets "menu".

## Section templates

A section template is what `app/cms/slot_layouts/builtin.py` already holds
(a layout with slots and its CSS, kept in code, filled in on every save)
plus:

- **Variants**: two to four named looks of the same template, such as
  photo left or right, two or three columns, on a plain or soft
  background, compact or airy. A variant is a setting on the section
  (`settings.variant`, which every section already has room for), drawn
  with CSS the template ships; it never changes the slots or the words.
  Most "make it look different" requests become a variant change: free,
  instant, no model call.
- **Purpose and tags**: what it is for ("show a few pieces from one
  collection"), and which business types it suits.
- **Placeholders**: sample words and a sample photo for each slot, shown
  in a new site until replaced, and recognized by the publish check (see
  Placeholders).
- **Slot hints**: one line per slot for people and for Orion ("a heading
  of a few words", "two or three short paragraphs").

The quality bar, for each template and variant: designed by hand from the
`fm-*` components and theme variables only; checked with screenshots at
phone and desktop width; checked with the three text sizes, three
contrasts and three spacings of the theme scale, and with at least two
very different themes; readable with long and short content.

### The first set

Shared core (about 10):

| Template | Variants |
|---|---|
| Hero | large photo with words over it; photo beside words; words only, centered |
| Story | photo left; photo right; words only, narrow |
| Features | three in a row; two by two; a list with icons left out |
| Quote | large and centered; beside a photo |
| Testimonials | a row of cards; one at a time, large |
| FAQ | plain list; two columns on desktop |
| Call to action | a band on a soft background; plain and centered |
| Contact and visit | details beside a map-free note; details in a row |
| Gallery strip | a row of photos; a grid of photos |
| Text | one column of paragraphs, at a readable width |

Maker set (about 5):

| Template | Variants |
|---|---|
| Piece showcase | grid with prices; large first piece, then a grid; a scrolling row |
| Collections | a card per collection; a list of names with one photo each |
| The material or process | steps with photos; one photo with the story beside it |
| Featured piece | one piece large, with its story and price |
| Commissions | how it works in steps, with a button to ask |

The three built-in layouts from S3c become the first versions of Story,
Piece showcase and Features.

## Page recipes

A recipe is an ordered list of templates with their variants, and which
content goes where. For a maker studio:

| Page | Sections |
|---|---|
| Home | hero (photo beside words), piece showcase (newest), story (photo left), collections (cards), call to action (visit or contact) |
| About | story (photo right), quote, the material or process, testimonials |
| The material | the material or process (steps), gallery strip, text |
| Commissions | commissions, FAQ, call to action |
| Contact | contact and visit, FAQ |

Collection pages are the existing gallery pages (until gallery layouts
become sections; see Later).

## Site starters

A site starter is the business type's recipes, its menu (with groups such
as Jewelry ▸ Earrings, Necklaces), a theme suggestion and a first style
guide. It is used in two places:

1. **At signup**: the site profile's business type picks the starter, and
   the site is created from it with placeholders, instead of the starter
   pages it gets today.
2. **For imports**: the importer, and later the migration architect, maps
   the old site's content onto the starter: Joyce's products go into the
   piece showcase and collections, her tagua text into the material page,
   her About text into the story. Fitting content into a known shape is
   far easier than inventing a layout.

## Placeholders

- Sample words and photos are clearly sample ("Your story goes here", a
  neutral photo), so nobody mistakes them for content.
- The admin marks a section that still holds placeholders.
- Publishing warns while any page still has placeholders, and lists them.
- Orion's first job on a new site is replacing placeholders from what the
  customer gives it.

## The interpreter

People give directions like "make it look nicer and put my new stuff up
top". A small, cheap model turns that into a precise **brief** that code
can act on:

| Brief field | Example |
|---|---|
| goal | feature the newest necklaces, first thing on the home page |
| action | add, change variant, swap template, move, fill, or new design |
| template and variant | piece showcase, "large first piece" |
| content | the necklaces collection, newest 6; heading in the site's voice |
| place | top of the home page, above the welcome section |
| question | asked instead of guessing when the request is too vague |

Code carries out the brief: it adds the template, sets the variant, fills
the slots, and puts the result in the editor unsaved, as S4b does now.
Only when the brief says "new design" is the section builder called.

When the request is vague, the interpreter asks one plain question
("Which pieces are new: the last month, or ones you pick?") instead of
guessing.

### What it is sent

Short summaries, never the whole site:

- the business: its type and profile;
- the look: the style guide, the theme, and the templates for its type,
  each with purpose, variants and slot hints;
- the place: the page, and a one-line summary of each section on it;
- the content: collections with counts and categories, photos with their
  descriptions, and the words given;
- the section being changed, when it is a change.

## The designer, as a fallback

The S4 section builder stays for requests no template covers. It gets the
brief and the same context, plus, later, screenshots of its own result to
correct once. A design that is kept can be saved as a site's own template
(S5's "save as template"), and good ones can be promoted into the shared
library after review.

## What people see

- A new site arrives with its pages and sections, in placeholders.
- Each section shows its variants as a simple choice ("Look: photo left,
  photo right, words only"); switching is instant and free.
- "Ask Orion" on a page or section takes plain words; Orion answers with
  the change in the editor, unsaved, or with one question.
- Words and photos are edited by hand, as today, with Orion off.

## Milestones

Each ships on its own.

### T1: Templates with variants (M)

The built-in layout code gains variants, purpose, tags, placeholders and
slot hints. The editor shows a template's variants as a choice. The three
existing built-ins move onto it with two variants each. No new designs.

Done 2026-10-29: each built-in has three looks (`settings.variant`, drawn
under `:scope[data-variant="..."]`); an unknown look falls back to the
default and custom layouts have none. Hints show under each field and
examples as the empty field's grey sample text, never stored. Section
settings now survive a save in the editor (they were dropped before).
Sample photos, and marking placeholders before publishing, move to T6.
Found: "soft background" is faint where a theme's soft color is close to
its page color; T2 decides the look of each band.

### T2: The shared core, designed (L)

The ten shared templates and their variants, designed by hand and checked
with screenshots across scales and themes. A page in the FaberMax admin
shows every template and variant with sample content, as the design
reference.

Done 2026-10-29: hero, story, text, features, photos, quote,
testimonials, questions and answers, call to action, and contact and visit,
plus the collection showcase, each with three looks, one module each in
`app/cms/slot_layouts/templates/`. Motion is one trusted component,
`fm-reveal` (a part rises into place as it scrolls into view; CSS only,
off for reduced motion and in browsers without scroll timelines); photos
zoom gently on hover. "Soft background" is now a tint of the theme's text
color, visible in every theme. Fold-outs use `details` and `summary`,
newly allowed. `template_gallery.py --site <slug>` builds the templates
page (`/templates`, out of the menu) with sample words and the site's own
photos. Checked with screenshots on Joyce's and Wendy's themes, at phone
and desktop width, and with the largest text and spacing: nothing scrolls
sideways, and every revealed part ends fully visible.

### T3: The maker studio (M)

The maker business type in the site profile, the five maker templates,
the maker page recipes, and the maker site starter.

Done 2026-10-30: `maker_studio` in the site profile types (makers, artists
and art words; a house painter stays a home service), starting pages Home,
Work, About, Process, Commissions and Contact. New templates: collections,
featured piece, the material or process, and commissions, each with three
looks; the piece showcase from T2 completes the five. Recipes and the
starter live in `app/cms/starters/`; `apply_starter.py --site <slug>
--starter maker_studio [--apply] [--replace]` puts its pages on a site with
sample words and the site's photos, unpublished, keeping pages already
there unless `--replace`, and sets the style guide only when empty.
Tried on Joyce's dev copy. Found and fixed: numbered steps lost their
numbers (only list items draw them), and the footer squeezed the site name
to one letter a line when the menu grew.

### T4: Joyce on the maker starter (M)

Joyce's site rebuilt on the maker starter with her real content: by hand
first, to learn what the mapping needs, then by the importer. Done 2026-10-30 by the importer: `import_squarespace.py --starter
maker_studio --collection jewelry [--fresh]` builds every page from the
starter's templates with the old site's words and photos (no invented
content, so starter pages with nothing to fill are left out and noted),
files shop collections as categories (/jewelry/necklaces/<piece>), makes
a gallery page per category grouped under /jewelry, skips lines that were
only a link's label ("PLEASE CLICK HERE"), and sets the starter's style
guide. Gallery pages at /<collection>/<category> show that category and
win over the automatic listing. A deleted image's address is free again,
so a fresh import keeps clean addresses. This is the
test of the whole plan: if her site looks great, it works. The piece
address change (backlog: collection, category, title) lands here, before
her site is published.

### T5: The interpreter (M)

The brief, its contract and checks, and "Ask Orion" in the editor carrying
it out. The section builder becomes its fallback. Costs measured per
request, as in S4.

Split in two, as the first real import showed the larger need:

- **T5a, the import organizer.** Done 2026-10-29
  (removed 2026-12-31, DES-ONE-6): `import_squarespace.py --orion` had Orion plan
  an imported site's pages from the starter's templates, merging, dropping
  (with reasons) and filling them with the old site's content by id; code
  checks every reference and section, and `--outline latest --apply`
  applies the reviewed plan. Mary Silverwood's site: About merged from three
  pages with her whole CV, a Press page of her PDFs, Contact with Joyce's
  words and photo; about ten cents.
- **T5b, "Ask Orion" in the editor.** Done 2026-10-30 (`interpreter.md`),
  operators only for now: a request in plain words about the page; Orion
  answers with the new order, looks, templates and slot values by
  reference; code checks it (nothing lost by accident) and the editor shows
  it unsaved with Undo. About two cents a request.

### T6: Starters at signup (M)

A new site is created from its type's starter with placeholders; the
publish check for placeholders.

### Later

- Starters for other business types, one at a time as real customers
  arrive, reusing the shared core.
- Gallery and piece pages as templates (agent-sections S6), so one choice
  changes every piece page.
- The designer looking at its own screenshots; promoting a site's own
  templates into the shared library.
- Header and footer as templates.

## How it fits what exists

| Exists | Becomes |
|---|---|
| Slot sections and their editor (S3) | the engine every template runs on |
| `builtin.py`, three layouts (S3c) | the template library, with variants |
| Section builder (S4) | the fallback designer |
| Site profile types and starter pages | the business types and their starters |
| Style guide (S2c) | part of every starter, and of the interpreter's context |
| Squarespace importer | maps content onto a starter (T4) |

## Measuring success

- Joyce's site, rebuilt on the maker starter, is something she is proud of
  and would choose over her Squarespace site.
- A new maker site looks finished before any content is added.
- Most requests are carried out without the designer: a variant, a
  template or filling. Track the share, and the cost per request.

## Risks

- **Templates look generic.** Variants, the theme and the style guide are
  the answer; if sites still look alike, add variants before templates.
- **Too many templates to keep up.** Start with about 15, add only when a
  real customer needs one, and retire any nobody uses.
- **Placeholders get published.** The publish check lists them.
- **The interpreter misreads people.** It asks one question when unsure,
  and every change arrives unsaved.

## Open questions

- Should variants ever combine (photo right and soft background), or is
  each variant one complete look? One complete look is simpler to keep
  good; start there.
- Does a customer ever see the template's name, or only "Look: ..."?
- How does an existing site (Wendy's) move onto a starter: page by page,
  or not at all?
