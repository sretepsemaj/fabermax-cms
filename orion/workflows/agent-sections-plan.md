---
kind: reference
domain: none
status: current
---

# Agent-Built Sections Plan

Status: drafted 2026-10-28. Done: S1 and S1c (the menu), S2a-c (text and
spacing from the theme, fm-* components, style guide), S3 (slot sections:
engine, editing, three built-in layouts), S4a and S4b (the section builder
agent, for operators, in the page editor and from a script; see
section-builder.md). Next: `templates-plan.md`, which puts hand-designed
templates by business type ahead of S4c, S5 and S6; then S4c (the reviewer
and the budget); S2d (the Site settings hub) whenever the settings page needs it.

## Goal

Customers never arrange blocks. They bring their photos and words, or ask
Orion to write the words, and say what they want in plain language: "my
necklace on a transparent background with the story on the right, the next
one flipped, no gap between them". A section builder agent turns that into
a section that fits the rest of their site. The customer approves it, and
can always change the words and photos by hand.

The offer in one line: **you bring the content, FaberMax designs it.**

Done means a customer can, without touching a layout setting:

- add a section by describing it and handing over images and copy,
- edit that section's words and photos from a plain form, with Orion off,
- ask Orion to change how a section looks, and see it before it is saved,
- save a section they like as a template and reuse it with other content,
- trust that every section, on every page, looks like the same site.

Not in this plan: the header and footer (later, with icons in menus), shop
features, and scripts written by agents. Movement and interaction come from
CSS first and vetted behaviors later; see Motion and interaction.

## Why this matters

- **Imports need it.** Moving Joyce's Squarespace site (2026-10-28) got all
  her content across, but a good site needs a redesign, and a redesign is
  limited by the building blocks it can use. Today those are a handful of
  fixed section types, each locked to one kind of page.
- **It is what block builders cannot do.** Squarespace and Wix give everyone
  the same blocks. An agent writing HTML can make a section that is
  personal to one business, with almost unlimited designs.
- **Agents are good at HTML and CSS,** far better than at filling in rigid
  forms of "hero left, hero right" options.

## Principles

1. **Content and layout are separate.** A section is a layout (HTML with
   named slots) plus content (what fills the slots). People edit content;
   agents edit layout. The edit form is generated from the slots.
2. **One design system per site.** Every section is built from the site's
   theme tokens, its shared components and its written style guide, so a
   theme change reaches every section and every page looks like one site.
3. **Agents propose, people approve.** Nothing an agent makes is saved
   without a preview and an approval, and every change can be undone.
4. **Safe by construction.** Agent HTML is cleaned like anything typed by a
   stranger: an allowlist of tags, attributes and CSS, no scripts, no event
   handlers, no outside files. Sections must work in the static export.
5. **Logic first, agents for judgment.** Code checks what can be checked
   (safety, slots, sizes, contrast, coverage); agents do design and words.
   This extends the principle in `migration-plan.md`.
6. **Each agent has a narrow contract** and sees only what its task needs:
   the style guide, the components and this section's content, never the
   whole site. Calls stay short, cheap and hard to confuse.
7. **The admin works with Orion off.** Words and photos are always
   editable by hand; only layout changes need an agent.

## What exists today (2026-10-28)

- Page templates (`home`, `content`, `contact`, `media`, `custom`), each
  with its own fixed section types: home has hero and image-link-text,
  content has four, contact has three. A gallery is a whole page type, not
  a section, so it cannot appear on a home or story page.
- The backend validates every page against its template's schema and
  publishes that schema "for the admin and Orion" (`PageTemplateRead.
  content_schema`). Agent proposals can be validated the same way.
- Theme tokens as CSS variables (`--site-color-*`, fonts, radius, widths),
  owned by Site Config; see `component-system-plan.md` for the layers.
- Shared public components exist only in part. The gallery and piece page
  styles in `styles/public.css` are hand-tuned for one look (Wendy's) and
  do not follow the theme's type scale.
- The menu is flat: pages with "show in menu", sorted by number. No parent
  and child, so "Jewelry ▸ Earrings" cannot be shown.
- Gallery pages already render a row of link buttons above the grid.
- Media items carry collection, category, price, materials, tags and sort
  order, and open their own page at `/<collection>/<category>/<slug>`.

## Concepts

### Section

A section has three parts:

- **layout**: HTML with slots, written by an agent (or a person who knows
  HTML), stored as text. Uses only the site's components and tokens.
- **content**: the value of each slot, edited by people.
- **settings**: small switches that are not content, such as spacing above
  and below, or "full width".

### Slots

A slot is a named place in the layout, with a kind that decides the field
in the edit form and what may go in it:

| Kind | Holds | Edit form |
|---|---|---|
| `text` | a short line, such as a heading | text field |
| `rich_text` | paragraphs, with bold, italic and links | text editor |
| `image` | one image from the site's media, with its description | image picker |
| `link` | a label and a page or address | link picker |
| `list` | repeated items, each with its own slots (cards, steps) | add, remove, reorder |
| `collection` | live media from a collection or category, with a limit and order | collection picker |

A `collection` slot is what lets a gallery, "three featured pieces" or "a
card per collection" sit inside any section, filled from the media library
when the page is built, so new pieces appear without editing the section.

Example layout, with slots marked:

```html
<section class="fm-section fm-split">
  <figure class="fm-image-frame" data-slot="photo" data-kind="image"></figure>
  <div class="fm-stack">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading" data-slot="title" data-kind="text"></h2>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>
```

### Section template

A layout that worked, saved for reuse: the layout, its slot definitions, a
name, tags for what it is for (product feature, story, team, contact), a
preview image, and whose it is (one site, or later a shared library).
Applying a template to new content is a plain copy; no agent call needed.

Today's built-in section types become the first templates. Existing pages
keep their current sections until they are converted.

### Design system

Three layers every section is built from, so all sections agree:

1. **Theme tokens**: colors, fonts, type scale, spacing, radius. Exists;
   gains a type scale and spacing steps where missing.
2. **Components**: named classes that are the site's one button, card,
   heading, eyebrow, prose block, image frame, grid and split layout
   (`fm-button`, `fm-card`, ...). Styled only from tokens. An agent never
   invents a button; it uses the site's. Change the component once and
   every section follows. Builds on `component-system-plan.md`.
3. **Style guide**: a short text per site that agents read first and keep
   up to date, with approval. For example: "Generous white space. Products
   on transparent backgrounds, alternating left and right. Headings in
   small caps. Warm, personal tone in the first person." It is how a new
   section on a content page reuses the look of the gallery and the home
   page without anyone saying so.

Templates show examples of the look; the style guide says what the look is.

## Agents

Orion is the front desk: the one the customer talks to. It calls
specialists, each at the level of intelligence its job needs.

| Agent | Model | Job |
|---|---|---|
| Orion | small | understands the request, picks the specialist, explains results |
| Section builder | strong | photos, copy and a request into a section layout with slots |
| Copywriter | medium | writes or tidies text in the site's voice |
| Style keeper | medium | drafts and updates the site's style guide from approved sections |
| Reviewer | code, plus medium | checks every result before the customer sees it |
| Migration architect | strong, once per import | restructures imported content into pages and sections (`migration-plan.md` M4) |

Each agent's contract (a workflow file in this folder) states what it
receives, the schema it must return, the tools it may use and its token
budget. The backend validates every return; an invalid one is retried once,
then reported, never saved.

### Section builder contract (outline)

- Receives: the request in the customer's words; the content (images with
  their descriptions, copy); the site's style guide; the component list;
  the token names; optionally the layout being changed or a template to
  start from.
- Returns: a layout (HTML with slots), the slot definitions, the content
  mapped to those slots, a one-line description, and suggested tags.
- May not: write content that was not given (no invented prices, names,
  facts), use raw colors or fonts, add scripts, link outside files.

## Checks before anything is shown

Code, always:

- HTML cleaned against the allowlist; anything removed is reported.
- CSS only from allowed properties, values only theme tokens (`var(--…)`)
  or allowed units; no raw colors, so a theme change reaches the section.
- Every slot in the layout is defined, every defined slot is used, every
  image slot has a description.
- Size limits on layout and CSS.
- Text and background token pairs pass a contrast check.
- The page still validates and builds in the static export.

Later, rendered checks: the section at phone and desktop widths, no
sideways scrolling, nothing overlapping.

The reviewer agent then judges what code cannot: does it match the style
guide and the request, is it clear to a stranger. Its verdict is advice
shown next to the preview, not a gate.

## Motion and interaction

No scripts in sections does not mean no movement. CSS and plain HTML cover
most of what makes a site feel alive, and agents write them well:

- hover effects and transitions (a photo that zooms, a card that lifts),
- animations (fade or slide in, a drifting background),
- scroll-driven animations, where the browser supports them; elsewhere the
  content simply shows without the effect,
- swipeable rows and carousels with CSS scroll snap,
- fold-outs and pop-overs with `<details>` and the `popover` attribute.

So the CSS allowlist includes `transition`, `animation`, `@keyframes`
(scoped to the section), `transform`, `opacity` and scroll snap, and the
checks require every animation to stop under `prefers-reduced-motion`,
which some visitors turn on to avoid motion sickness.

What truly needs JavaScript (a full-screen photo viewer, a contact form
that sends, a map) comes later as **vetted behaviors**: a small set of
scripts FaberMax ships and reviews, which a section switches on by name
(`data-behavior="lightbox"`). Agents choose behaviors; they never write
scripts. Each behavior must work in the static export and degrade to plain
content when scripts are off.

## Editing experience

- **Add a section**: "Add a section" → describe it, pick images, paste or
  ask for copy → preview → keep or "try again with…".
- **Change words or photos**: the form generated from the slots. No agent.
- **Change the look**: "Ask Orion to change this section" → preview with
  the old and new side by side → keep or undo.
- **Save as template**: from any section; named and tagged; offered when a
  similar request comes up later.
- **History**: every layout change is a version; undo goes back one.

## Measuring cost

The price of FaberMax depends on what agents cost per customer, so every
agent call is measured from the first one:

- Each call logs the site, the agent, the model, input and output tokens,
  the time taken, and the outcome: accepted, changed and accepted, rejected,
  retried, or failed checks. It extends the runtime log Orion already keeps
  per site (`ops/README.md`, Logs).
- A cost report per site and per agent: tokens and money per section, per
  accepted section, per import, per month. "Per accepted section" matters
  most: a cheap model that is rejected three times costs more than a strong
  one that is right the first time.
- Each site has a token budget; Orion says when a request would go over it
  instead of failing halfway.
- While signup is by invitation only, the invited customers are the
  measurement group. Their real numbers set the per-site budgets and the
  price in `migration-plan.md` (Pricing), instead of guesses.

## Milestones

Each ships on its own and is useful without the next.

### S1: Menu sub-items and collection hubs (S)

Pages (or menu entries) get an optional parent; the header shows a
dropdown on desktop and nested items on phones. A gallery page can show
several collections, with its link buttons marking the current one. For
Joyce: Jewelry ▸ Earrings, Necklaces, Bracelets, Tagua Line, and a Jewelry
page with All · Earrings · Necklaces · Bracelets · Tagua Line on top.

### S1c: The menu in one place (M)

S1 works, but arranging it took four ideas and six screens (a parent page,
its template, publishing it, then "Show under" on each page), for what a
customer thinks of as one: "put these under Jewelry". The menu becomes one
thing edited in one place, through a few operations that the admin and,
from S4, Orion both call:

| Operation | In one step |
|---|---|
| Group | puts chosen pages under a new menu item: creates its page (a gallery hub when they are all galleries), places it where the first one was |
| Ungroup | moves a group's pages back to the top, in place; the group page is kept or hidden |
| Move | up or down, into a group or out of one |
| Show or hide | takes a page out of the menu or back in, without deleting it |
| Rename | changes what the menu says, not the page title |

Rules: one level deep, Home never in the menu, order numbers tidied after
every change so nobody types them, an address that is taken is reused when
it can be the group or replaced by a free one. Each change is recorded so
"Undo" restores the whole menu as it was, including removing a group page
the change created.

The admin shows a Menu card at the top of the Pages screen: the menu as a
tree, with checkboxes, up and down buttons, "Group selected under..." and
"Undo"; pages not in the menu are listed below it. Sitting next to the
pages, it tells people they can arrange them however they like. The Header
settings link to it. "Show under" on each page stays, as the precise tool.

The import groups several product collections under one menu item with a
placeholder name and adds "name this menu group" to its review notes;
choosing a name like "Jewelry" is judgment, for the review or Orion.

Not yet: menu items that are not pages (links to other sites, icons), which
come with the header; more than one step of undo.

### S2: Design system components and style guide (M)

The `fm-*` component classes styled from tokens, a type scale in the theme,
the gallery and piece page moved onto them. The style guide stored per
site, editable by hand, with a first version written for FaberMax and
Joyce.

### S2d: The Site settings hub (S)

Site settings becomes a directory of cards, each opening its own page and
showing a one-line summary of its state: identity, colors, text and
spacing, menu, header, footer, domain, publish, style guide. Cards for
settings that live elsewhere link there. The text and spacing page shows
a live preview of each page type (gallery card, piece page, text section)
and "Reset to standard". Text stays one global scale with a few roles
(heading, body, menu fonts); a page that should differ sets that in its
own page settings, and anything more particular is Orion's job.

### S3: Slot sections, no agent yet (M)

A section type that holds layout, slots and content; the cleaner and the
checks; rendering in the admin preview and the static export; the edit form
generated from slots. Proven with two or three hand-written layouts.

### S4: Section builder and reviewer (L)

The agents and their contracts, the add and change flows with preview and
undo, a per-site token budget. First real use: redesigning Joyce's home
page from her collections.

- **S4a** (done): the builder agent, its contract and checks, a retry with
  the reason, every call measured; operators run it with
  `build_section.py`.
- **S4b** (done): "Build a section with Orion" and "Change with Orion" in
  the page editor, operators only. The result lands in the editor unsaved:
  save the page to keep it. A side-by-side preview before saving is left
  for when owners get it.
- **S4c**: the reviewer (style guide, request, invented words) and the
  per-site budget from the S4a numbers.

### S5: Section template library (M)

Save, name, tag and reuse templates; today's built-in sections converted;
the builder offers a matching template before writing a new layout.

### S6: Site-wide layouts for media (M)

One gallery layout and one piece page layout per site, built as sections
with `collection` slots, so "apply this layout to every piece" is one
change. Several photos per piece and item attributes (size, colors) land
here.

### Later

Header and footer as agent-built sections, icons in dropdown menus; vetted
behaviors (lightbox first, then a sending contact form); the migration
architect building imported sites from these sections; a shared template
library across sites.

## Risks

- **Every section looks like a different site.** The design system and the
  no-raw-colors check are the defence; if sections still drift, tighten the
  components before loosening anything else.
- **Unsafe or broken HTML reaches a site.** The cleaner runs on every save,
  not only on agent output, and the static build must pass before publish.
- **Strong-model cost.** Section building is occasional; measure tokens per
  section from the first runs and set the per-site budget from real numbers.
- **People cannot edit what the agent made.** Everything visible to
  visitors as words or images must be a slot; text written into the layout
  itself is refused by the checks.
- **Template sprawl.** Tags, per-site ownership and "last used" keep the
  library usable; pruning can wait until it is a real problem.
- **Accessibility.** Image descriptions are required, headings must follow
  in order, contrast is checked; the reviewer flags the rest.

## Open questions

- Slots in HTML attributes (`data-slot`) or a small template language?
  Attributes keep layouts plain HTML that any agent writes well.
- How much custom CSS per section, if any, beyond components and tokens?
- Does a person who knows HTML get a raw layout editor, behind a setting?
- Which model for the section builder, and its budget per section?
- Do built-in sections convert to templates in one pass, or page by page?
