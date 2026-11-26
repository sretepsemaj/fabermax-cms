---
kind: reference
domain: none
status: current
---

# The Template Library: How FaberMax's Templates Are Kept, Grown and Checked

Status: written 2026-10-30, after Ask Orion and the import organizer began
choosing templates on real sites (Joyce Robins, Mary Silverwood). Plain
words first; notes for whoever builds it are at the end of each part. Fits
layer 2 of `design-architecture.md`.

## Why this matters now

Orion chooses and fills templates; it does not design them. So **Orion is
only as good as the library**: a missing template means "No template does
this yet", a vague one means Orion picks the wrong one, a broken one breaks
every page that uses it. And since templates are drawn as they are now on
every read (`slot_layouts/current.py`), **one edit reaches every live page
at once**. The library needs the care of a product, not of a folder.

## What the library is today

Twenty templates, each a file in `backend/app/cms/slot_layouts/templates/<job>/`,
one folder per job (opening, showcase, story, proof, information, next_step):

| Template | What it is | Looks | For |
|---|---|---|---|
| hero | the first thing visitors see | beside, over photo, centered, editorial, panorama | all |
| story (feature_split) | photo and words | photo left, photo right, soft band | all |
| text | paragraphs | left, centered, title beside, article | all |
| features (card_row) | cards in a row | three across, two across, soft band | all |
| collection showcase | pieces from a collection, kept up to date | grid, large first, soft band, reveal (name and price on hover) | shops, creative work, makers |
| moving gallery | one or two rows of a collection's pieces drifting slowly across, words between; name and price on hover | two rows, one row, words first, soft band | makers, shops, creative work |
| photos (gallery_strip) | photos or project studies, with optional labels, titles and links | row, grid, mosaic, editorial, contrast | all |
| quote | one quotation | centered, beside photo, soft band | all |
| testimonials | what customers say | cards, large, plain | all |
| questions and answers | a list that opens | stacked, title beside, soft band | all |
| list of links | press, documents, other sites | stacked, title beside, soft band | all |
| call to action | one clear next step | soft, accent, plain | all |
| contact and visit | how to reach and find them | beside photo, in a row, panel | all |
| collections | a card per collection | cards, tiles, wide, soft band, reveal (name on hover) | makers, shops |
| featured piece | one piece, large, with its story | photo left, photo right, open | makers, shops |
| the material or process | steps | row, alternating, numbers | makers, creative and professional services |
| commissions | how to order one | panels, beside, line | makers, creative services |
| service overview | numbered, text-only service summaries | columns, stacked | all |
| process overview | one overview photo beside a numbered sequence | photo left, photo right | all |
| enquiry introduction | closing invitation with an expandable explanation, not a form | band, plain | all |

The approved brand-led homepage is now saved as **Blueprint v1**, a named
header/body/footer/theme combination with a one-page recipe. See
[blueprint-family.md](blueprint-family.md) for its definition, private reuse
proof and operator commands. Customer content is not part of the family.
Hero and Photos now have five looks each; the new choices are explicit,
opt-in compositions rather than replacements for existing looks.

## The five rules

### 1. Templates live in code, one file each

Not in the database and not editable from the admin. Every change goes
through a pull request, is tested, and can be undone with git. A template
is FaberMax's product; a site's content is the owner's. Keeping them apart
is what lets one improvement reach everyone safely.

### 2. Every template has a card

The card is what people see in the editor and what Orion reads to choose.
It has:

| Part | Example (Collections) | Status |
|---|---|---|
| Name and purpose | "A card for each of your collections, with a photo and its name" | exists |
| **Use when** | "two to six groups of work, each with a photo and its own page or site" | **new** |
| **Don't use when** | "one piece (featured piece); many pieces of one collection (showcase)" | **new** |
| Looks | cards, tiles, wide, soft band, each with a plain label | exists |
| Slots, with a hint each | "photo: a photo for this card; it may be cropped" | exists |
| Sample content | shown as grey sample text, never stored | exists |
| Business types | maker studio, product business | exists |
| Motion roles | which parts move, and how (layer 3) | later |

"Use when" and "don't use when" are the biggest gain for the least work:
they are how Orion tells Collections from Showcase, or Quote from
Testimonials, without guessing.

### 3. One page shows the whole library

The templates page (`/templates`, built by `template_gallery.py`) shows
every template in every look with sample words and the site's own photos.
It is where the library is browsed, judged and compared, by you and by me,
before and after any change.

### 4. Nothing changes without a picture

Because an edit reaches every live page at once, every template change is
checked before it merges:

- a screenshot of every template in every look,
- at phone and computer width,
- on two very different themes (a light, calm one and a dark or bold one),
- with short content and long content,
- compared with the screenshots from before the change, with the
  differences shown side by side.

If something moved that should not have, it is caught before Joyce's or
Mary's site shows it.

Built 2026-10-30. Run it from the repository root, on the development
server, before merging a template change:

```
.venv/bin/python backend/app/utils/scripts/template_check.py
.venv/bin/python backend/app/utils/scripts/template_check.py --approve   # after the merge
```

It keeps its own site (`template-check`, made-up photos, two themes: calm
and bold), pictures every section alone with motion off (396 pictures,
about four minutes, no cost), plus the top of the dev copies of Mary's and
Joyce's home pages, and prints the line for the pull request, such as
"Screenshot check: 12 changed, 384 unchanged". `report.html` in the run's
folder shows each change as before, after, and the change in red. Tried
with a one-line change to Quote: exactly Quote's twelve phone pictures
were reported, nothing else.

### 5. Real use decides what comes next

Every Orion call is already logged. Once a month, a short report:

- **Chosen**: which templates Orion picks, how often, on which sites.
- **Undone**: which of Orion's changes were undone. A template that keeps
  being undone is confusing or weak: improve its card or its design.
- **Missing**: every "No template does this yet", grouped. A request that
  comes back is the next template to design.
- **Asked**: what owners ask Help, to spot what the admin explains badly.

## Sorting the cards, so Orion can reason about a page

Added 2026-10-30. Besides "use when" and "don't use when", each card says
what job it does and where it belongs, and each look says what mood it has.
Then Orion can reason like a designer: "a home page opens, shows the work,
tells the story, gives proof, and ends with a next step; this site is calm,
so calm looks".

| Label | Values | Example |
|---|---|---|
| Job | opening, story, showcase, proof, information, next step | Quote: proof |
| Page kinds | home, about, contact, content (any other page) | Hero: home, about, content |
| Mood of each look | calm, classic, bold, modern | Hero "over photo": bold |
| Motion (later) | the motion roles its parts use | Collections: items arrive in turn |

A good page in most businesses, by job: **opening → showcase → story →
proof → next step**. Orion is told this as a guide, not a rule.

## Gallery and piece pages get looks too

Added 2026-10-30. A collection's gallery page (/pastels/landscapes) and a
piece's own page are fixed designs today: the gallery has one layout, a
grid, and a piece's page takes its shape from its photo (tall, wide or
square). They should be chosen like everything else:

- **Gallery looks:** even grid; masonry (photos keep their shape); large
  first, then a grid; a list with words beside each photo.
- **Piece page looks:** photo beside the details; a wide photo with the
  details below; the photo alone first, details as you scroll.

The look is set per gallery page (so Necklaces can differ from Earrings),
Orion can choose it, and every piece page of a collection follows one look.
This is bigger than a template: these pages are drawn by their own code
today, so they move onto the same template, look and theme system.

## Keep the brand, modernise the rest

Added 2026-10-30. Migrating is only worth the bother if the new site is
clearly better. So when Orion organises an import, it also reads the old
site's style:

- **Keep** what is theirs: colors, logo, fonts when they are good (else the
  closest good ones), and the voice of their words, written into the style
  guide.
- **Modernise** what ages: spacing, type sizes and contrast, the choice of
  templates and looks, and motion.

The result is a theme, a style guide and a look for every section, shown
as **before and after screenshots side by side**: the old page and the new
one. That picture is what convinces people to move.

## Complete design starters: learn from one migration a day

Agreed direction: develop complete, coordinated website starters, beginning
with a fictional roofing business informed by business requirements, not
copied website content. Use original sample copy and owned/licensed images;
no source branding, testimonials or metadata. Real migrations follow with
owner permission. Aim for one build/migration-and-review cycle a day, not a
guarantee that every complex site is finished in a day. This section is a
plan, not shipped functionality.

Implementation sequence and verified code gaps:
[Coordinated design families and the first roofing starter](design-family-starters-plan.md).
The first seven-page local fictional example is built; see
[Roofline Studio demo](roofing-demo.md) for viewing, checks and limitations.

### Save the outfit, not the customer's content

A named design family coordinates the header, footer, theme settings and
section looks. A business starter combines that family with page recipes
and content/SEO guidance. For construction, candidate pages are Home,
Services, Projects, About and Contact; the actual source decides what is
needed, and empty or unsupported pages are not invented.

The reusable definition references existing pieces rather than copying
their designs. It contains:

- header and footer preset/settings;
- theme defaults: fonts, colours, spacing and supported component styles;
- page recipes: section template keys, looks and ordering;
- guidance for content and SEO on each page type;
- neutral examples and reviewed desktop/mobile reference screenshots.

Customer words, photos, logos, contact details and generated metadata stay
with the site. Deleting a demonstration site must not delete its starter;
promoting a design into the library must not carry customer data with it.

Headers and footers already have four layout presets each, exposed in
admin (`schemas/header_nav.py`, `schemas/footer.py`). Start by evaluating
these, not replacing them blindly. Basic layout presets are not yet a
saved, coordinated design family. Audit how existing starters can include
these settings before adding a separate mechanism.

Prefer a new look for a new presentation of the same content, a recipe for
a new arrangement, and a family for a coordinated visual identity. Add a
new section template only for a genuinely missing content structure.
Substantial redesigns should be opt-in looks; applying or changing a
starter must not silently overwrite a delivered site's content or styling.

### The daily migration and review cycle

1. Inventory source pages, URLs, text, media and metadata; capture before
   screenshots and retain source references.
2. Review a proposed site structure, navigation and page recipes. Account
   for every source page and important content item; record merges,
   omissions and required redirects explicitly.
3. Import into a private demonstration site. Keep a faithful source copy;
   propose rewritten headings and copy separately for approval, preserving
   facts and voice. Missing facts are questions, not generated claims.
4. Run a focused SEO pass against the reviewed page content and a short
   site-wide summary: unique titles/descriptions, sharing metadata,
   appropriate image descriptions and internal-link suggestions. Save
   business-specific output with the site, not the starter. Recheck it
   whenever the content changes.
5. Use deterministic checks for metadata completeness, canonical URLs,
   sitemap/indexing rules, heading structure, link/redirect targets and
   supported structured-data shapes. Review factual accuracy separately;
   valid markup alone does not prove a claim. Log Orion calls by stage.
6. Compare before/after at phone and desktop widths. Review content
   coverage, navigation, header/footer, section composition, long text,
   image crops, accessibility, forms and other source features. Mark
   unsupported functionality explicitly rather than imitating it visually.
7. Improve the reusable pieces revealed by that review; run the existing
   screenshot regression check. Save the approved combination as a named
   starter and record remaining gaps, time and model cost.

First deliverable: one reviewed fictional roofing demonstration and its
reusable starter, with original sample content, a content/SEO review,
desktop/mobile screenshots and a clear list of unfinished features. For
later authorised migrations, also require a source-to-destination page map
and before/after screenshots. Build the family-saving capability from that
concrete combination rather than designing a large classification system
in advance. The demo must be deletable without deleting the shared designs.

## The sales preview

Added 2026-10-30. The same import makes a pitch: with the owner's permission,
import their public site into a **private preview site** (no search engines, on FaberMax's
account, not theirs), and send them the before and after with the price:
"here is your site, modernised; $X to set up, $Y a year to run". If they
say yes, an invite hands them the site, as signup already works by invite.
Rules: only for the owner being pitched, since it is their content; never
published or shown to anyone else; deleted if they say no. Preview access
must be enforced for pages, media and APIs, including direct origin access;
`noindex` is additional protection against indexing, not authentication.
Invitation unlocks review; payment and the agreed service terms unlock
launch/handover. Preview hosting versus live hosting, and what the first
year of service includes, must be agreed before offering the package.

## Editorial project showcase

The Photos template now has an opt-in `editorial` look: a large first study
beside two smaller supporting cards on desktop, a full-width feature on
tablets, and ordered cards on phones. Additional items flow into rows below;
one item becomes a feature with its description alongside. Images are shown
whole rather than cropped in this look.

Its existing `photo` and `caption` fields are unchanged. Optional `label`,
`title` and `link` fields add context, and remain visible when switching to
other looks. The existing row/grid/mosaic appearances with legacy data were
checked in 36 before/after screenshots: all pixel-identical. A 76-case
rendered matrix covered light/dark themes, phone/desktop, short/long captions,
missing optional details, mixed image shapes and zero to five items.
Temporary evidence: `/tmp/gallery-before-editorial/` and
`/tmp/gallery-after-editorial/`; these are not permanent regression baselines.

The roofing homepage and Projects page use this look with original,
explicitly fictional studies. The source template remains business-neutral.

## Growing and retiring templates

**A new template** needs:

1. a real need: from the report's "Missing" list, or a customer (a
   musician's player, a bakery's menu);
2. a design by hand from the `fm-` components and theme variables only;
3. two to four looks;
4. its full card, use when and don't use when included;
5. the screenshot check, passed;
6. a line in this document's table.

**Improving a template** is the usual work: a new look, a better card,
motion, a fix. Its key, its slots and their names stay, so pages that use
it keep their content. A slot may be added (pages without it simply leave
it empty) but never renamed or removed while pages use it.

**Retiring a template** never deletes it. It is hidden from Orion and from
the editor's choices; pages that use it keep working, and a note says which
template replaces it. Orion may offer to move a page onto the replacement,
as a change you approve.

## When the library grows

Today Orion is shown all sixteen cards on every call: about 3,000 tokens,
fine. At forty or more:

- Orion is shown only the templates for the site's business type, plus the
  shared core, as the starters already group them.
- For a request on one page, a first, cheap step picks the few likely
  templates; only their full cards go to the main step.

Both keep Orion fast, cheap and accurate as the library grows.

## First things to do, in order

1. Done 2026-10-30. **Organise the cards:** job, page kinds, a mood for every look, "use
   when" and "don't use when" on all sixteen, sent to Ask Orion and the
   import organizer; and fix what the review already found (the collection
   showcase was not tagged for the maker studio, though Joyce's and Mary's
   home pages use it).
2. **The screenshot check** (rule 4), before any template looks different.
   Done 2026-10-30.
3. **Modernise the sixteen:** better looks and motion roles with the
   account's motion choice (`design-architecture.md`), each through the
   check. Motion done 2026-10-30 (3a): Site settings, Text and spacing card,
   Motion none, subtle (the default) or lively; roles on every template;
   the screenshot check unchanged, as motion is off in its pictures.
   Better designs next (3b), a few templates per branch with before and
   after pictures. First 3b piece done 2026-10-30: the Moving gallery
   (fm-marquee: rows drift to their end and back, speed by the motion
   choice, pause on pointing and with a pause button, still and swipeable
   for motion none and less motion) and the "reveal" look on Collections
   and the Showcase (name and price fade in over the photo when pointed
   at; on phones they show under it). Collections now has five looks, one
   past the "two to four" of rule 3; kept, as each suits a different site.
4. **Gallery and piece page looks.**
5. **Keep the brand, modernise the rest** in the import, with before and
   after screenshots.
6. **The sales preview.**
7. **The monthly report** (rule 5), once there are a few weeks of real use.

## Notes for the builder

- The card: `BuiltinLayout` in `app/cms/slot_layouts/template.py` gains
  `job`, `page_kinds`, `use_when` and `avoid_when`, and `Variant` a `mood`; `services/orion/templates_catalog.py` sends
  them to Orion; the editor may show "use when" under the template choice.
- Retiring: a `retired` flag (and `replaced_by`) on `BuiltinLayout`; the
  catalog and the editor's list skip retired ones; reading pages does not.
- The screenshot check: a script beside `screenshot_site.py` that renders
  the templates page for two test themes at two widths and diffs against
  saved images under `data/screenshots/templates/`; run before merging a
  template change, and its result linked in the pull request.
- The report: reads the Orion runtime log (`view_orion_log.py` already
  does), grouped by flow: `interpreter`, `import_organizer`,
  `section_builder`, and Help.
