---
kind: spec
domain: IMP
status: planned
appendix: none
---

# Moving a site into FaberMax

**Status:** Planned (saved-copy import, Picture First page fidelity and draw-before-save are built, with focused checks passing; the FAS docs tool cannot cite Python code yet).
Governing spec for the `IMP` domain
([registry](../../../../architecture.md#domain-code-registry)), covering the site importer in
`backend/app/services/site_import/` and its script `backend/app/utils/scripts/import_squarespace.py`.

Saved-copy imports are implemented: raw pages are reread without page/style HTTP requests,
assets are acquired before any site mutation, and the source run stays read-only. Picture First
page fidelity, exact stored-address redirects and not-moved reports are implemented without a
provider. The draw-before-save gate (IMP-PF-1) checks live and saved prospective imports before
mutation. Imported SEO, private admin review marks and drawing-time picture metadata are implemented;
the SEO clauses remain Planned because the FAS docs tool cannot cite Python code yet.

The planned destination is that a site moving to FaberMax comes across almost exactly as it was: every page, its words, its
pictures and its menu. The owner tidies up afterwards, in the admin. On a Picture First site,
every page is drawn in Picture First from the first import, and every page has words for search
engines. The first site moved this way is Mary Silverwood's, into a new site `marysilverwood`
beside the existing `mary-silverwood`, which stays untouched.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Saved copy](#saved-copy) | IMP-SAV-1 | 1 Planned (built, focused checks passing) |
| [Every page as it was](#every-page-as-it-was) | IMP-PAG-1, IMP-PAG-2, IMP-PAG-3, IMP-PAG-4, IMP-PAG-5, IMP-PAG-6 | 6 Planned (built, focused checks passing) |
| [Shops](#shops) | IMP-SHP-1, IMP-SHP-2, IMP-SHP-3, IMP-SHP-4, IMP-SHP-5 | 5 Planned (built, focused checks passing) |
| [The old site's look](#the-old-sites-look) | IMP-LOOK-1, IMP-LOOK-2, IMP-LOOK-3, IMP-LOOK-4, IMP-LOOK-5, IMP-LOOK-6 | 6 Planned (built, focused checks passing) |
| [Picture First from the start](#picture-first-from-the-start) | IMP-PF-1 | 1 Planned (built, focused checks passing) |
| [Search engines](#search-engines) | IMP-SEO-1, IMP-SEO-2 | 2 Planned |
| [A site already in FaberMax](#a-site-already-in-fabermax) | IMP-CPY-1 | 1 Planned (built, focused checks passing) |

## Saved copy

### IMP-SAV-1

**A site can be imported from the copy an earlier import saved.**
The importer MUST be able to import from the raw pages an earlier run saved
(`imports/sites/<site>/<run>/raw/`), without asking the old site for any page, exactly as if it
had read them from the old site. Each picture MUST come from the pictures saved beside the copy
(`pictures/`, listed in its `manifest.json` by the address each came from) when it is there, and
otherwise be downloaded from where the saved pages say it is; each linked document (such as a
press article's PDF) likewise comes from `documents/` and its `manifest.json`. If any picture or
document cannot be got, the import MUST stop before saving anything and name every one it could
not get.

*Why:* Mary's Squarespace site has expired; the copy saved on 3 November 2026 is the only one
left. Her 115 pictures were downloaded beside it on 12 December 2026, while Squarespace's picture
server still sent them; her 8 press articles, no longer on the expired site, were copied beside it
from an earlier import.

Status: Planned · Partial evidence: built by fab-fmcms-19, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/saved.py (SavedFetcher, saved_source_url); backend/app/utils/scripts/import_squarespace.py (parse_args, main, _saved_preflight, _old_colors)
Focused verification: `backend/tests/services/site_import/test_saved.py` (exact plans and raw bodies, source discovery, optional-page notes, local bytes/types, query/size/cache behavior, controlled fallback, unsafe/missing/unreadable files and malformed manifests); `backend/tests/utils/scripts/test_import_squarespace_saved.py` (CLI exclusivity, separate read-only workspaces, colors, real live/saved apply equivalence with generated file identities normalized, all-failure preflight preservation, outline reuse and live best-effort compatibility); `backend/tests/utils/scripts/test_import_squarespace.py` (existing live regressions and the refused removed options). All cited repository tests executed and passed with synthetic sources and temporary databases.

## Every page as it was

### IMP-PAG-1

**Every page of the old site becomes its own page.**
Every public page of the old site MUST become its own page, with the same name, the same words
in the same order, the same pictures, and the same place, label and order in the menu. Nothing
is merged, dropped or invented: a page with no words or pictures is imported empty, and a gallery
with no pictures is imported with its name and words and no pictures. Pages the old site served
twice become one page: Squarespace's home and its `/slideshow`, and any other page that shows
exactly the home page's words and pictures (Joyce's `/thanks`), whose address then leads to Home.
The owner removes or merges pages later, in the admin.

A gallery that was in the old menu stays under its collection, and the import lists its menu place as not moved.

*Why:* people moving their site want it to look like theirs on the first day; deciding what to
keep is their job, not the importer's. Mary's site has pages that look unused or finished, such
as an empty "Joyce Robins continued" and a sold-out White Sands gallery, and they come across too.

For Mary this gives: Home (the 8-picture slideshow), Portfolios, the galleries Landscapes of New
Mexico, Giclees, Specific Landscapes: Acoma and Churches, Desert Greens and White Sands National
Monument (sold out, no pictures), About, Mary Silverwood continued, Joyce Robins continued
(empty), Selected Press and Contact.

Status: Planned · Partial evidence: built by fab-fmcms-34, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/squarespace/picture_first.py; backend/app/services/site_import/squarespace/fidelity_html.py; backend/app/services/site_import/apply/picture_first.py; backend/app/services/site_import/apply/picture_first_content.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py; backend/tests/services/site_import/test_picture_first.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py (fab-fmcms-34: executed offline with disposable databases; genuine Home copies including /thanks, distinct empty/text pages, source-hub precedence, new collection menu placement, actual live/saved drawing and checked/saved fields). Follow-up R2-001: the shop test files also verify Home aliases and saved redirects across differing inline formatting and whitespace, while differing words, pictures and link destinations remain distinct. Retained fab-fmcms-27 evidence: backend/tests/utils/scripts/test_import_squarespace_picture_first.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py (real live/saved drawing and persistence, decided gallery menu-place reports with collection-derived parent/order, retained source words/photos, empty pages, documents and contact).

### IMP-PAG-2

**Pages move to Picture First addresses, and every old address still works.**
On a Picture First site, galleries MUST live at `/<collection>/<gallery>` and each picture at
`/<collection>/<gallery>/<picture>`, as Picture First needs (DES-MAP-1); the page that links to
every gallery (Mary's Portfolios) becomes the collection's page, keeping its name and its own
address as the collection's name. Every other page keeps its old address. Every old address that
changes, each picture's old address included, MUST get a redirect to its new page, saved with the
import.

*Why:* Picture First finds a gallery's pictures from its address; links and search results that
point at the old addresses must still land on the right page.

Status: Planned · Partial evidence: built by fab-fmcms-26, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/picture_first.py; backend/app/services/site_import/apply/specs.py; backend/app/services/site_import/apply/writer.py; backend/app/services/redirects/import_identity.py
Focused verification: backend/tests/services/site_import/test_picture_first.py; backend/tests/utils/scripts/test_import_squarespace_picture_first.py (source-led hub detection, unchanged source slugs, ordered structural children, rewritten links and persisted redirects to actual within-run media slugs, including slideshow).

### IMP-PAG-3

**What cannot move is kept as words and listed.**
A part of an old page that FaberMax cannot do yet, such as a Squarespace form, MUST NOT be
dropped silently: the words around it are kept in place, a contact form becomes an email link to
the contact address given with the import, and the import's report MUST list each such part by
page as "not moved". Only real content is listed: a picture that moved, a spacer, a divider
line and Squarespace's layout wrappers are not "not moved" and MUST NOT be listed.

*Why:* Mary's Contact page has a Squarespace form that sends to an email address the page does
not show; until FaberMax has forms, visitors still need a way to write. The first dry run of Mary's site listed 38 parts, of which only
the form was real content; a list that long hides the one entry that matters.

Status: Planned · Partial evidence: built by fab-fmcms-30, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/squarespace/fidelity_structure.py; backend/app/services/site_import/squarespace/fidelity_html.py; backend/app/services/site_import/apply/picture_first_content.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/test_fidelity_corrections.py; backend/tests/utils/scripts/test_import_squarespace_fidelity.py; backend/tests/services/site_import/test_picture_first.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_findings.py; backend/tests/utils/scripts/test_import_squarespace_picture_first.py (nested layout, placed-image, spacer and divider exclusions; genuine form/video/audio/embed/code/unknown omissions; item identity, alias deduplication, retained words and email replacement; synthetic live/saved preview/apply with the real checker and read-only saved source).

### IMP-PAG-4

**Every imported picture has a description.**
Each picture the import places on a page MUST have a description (alt text), because Picture
First needs one. The import keeps the old site's description when it has one; otherwise it writes
one from real words only, in this order: the picture's own title, then the heading next to it on
the page, then "<page name>, picture <n> — <site name>". The report MUST list every description the
import wrote, by page, as "description written, please check".

*Why:* Mary's Squarespace site had no descriptions on Home's 8 pictures, Contact's picture or
About's 2 photos, so Picture First refused those pages in the first dry run.

Status: Planned · Partial evidence: built by fab-fmcms-30, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/descriptions.py; backend/app/services/site_import/squarespace/fidelity_html.py; backend/app/services/site_import/apply/picture_first.py; backend/app/services/site_import/apply/picture_first_content.py; backend/app/services/site_import/apply/prepared.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/test_fidelity_corrections.py; backend/tests/utils/scripts/test_import_squarespace_fidelity.py (own-title, same-section following heading and preceding-heading priority, source-alt preservation, whole-word bounds, effective site identity, eight untitled Home photos without invented captions, contact and About photos, actual generated text in page/part advice records, checked/saved equality and read-only sources).

### IMP-PAG-5

**Long text moves whole.**
Words too long for one text section MUST be split into as many text sections as needed, in the
same order, breaking only between paragraphs, so every word is kept and the page reads the same.

*Why:* "Mary Silverwood continued" has about 9,000 characters of text and a text section holds at
most 5,000.

Status: Planned · Partial evidence: built by fab-fmcms-30, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/text_chunks.py; backend/app/services/site_import/apply/picture_first_content.py; backend/app/services/site_import/apply/prepared.py
Focused verification: backend/tests/services/site_import/test_fidelity_corrections.py; backend/tests/utils/scripts/test_import_squarespace_fidelity.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py (paragraph-preferred splitting, sentence/whole-word fallback for one oversized paragraph, retained safe anchors/entities, serialized markup limits, adjacent pictured-text spill without repeated title/photo, unchanged four-picture cap and unchanged real draw-before-save checker).

### IMP-PAG-6

**Imported words are plain words, with their links kept in place.**
The words the import puts on a page MUST be plain text, paragraphs separated by a blank line,
never web code. A link inside the old page's words MUST stay in its sentence, written as
`[words](address)` ([DES-LNK-1](../../../../frontend/src/site/designs.md#des-lnk-1)), with the
address rewritten to the new page when it pointed at the old site; a link Picture First cannot
draw keeps its words and is listed as not moved.

*Why:* the first import of Mary's site wrote her About page as web code, which Picture First
showed as writing, `<a href=...>` and all.

Status: Planned · Partial evidence: built by fab-fmcms-31, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/plain_text.py; backend/app/services/site_import/apply/picture_first_content.py; backend/app/services/site_import/apply/collection_header.py; backend/app/services/site_import/apply/picture_first.py; backend/app/services/site_import/apply/text_chunks.py; backend/app/services/site_import/apply/prepared.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/apply/test_plain_text.py; backend/tests/services/site_import/test_sentence_import.py; backend/tests/services/site_import/test_picture_first.py; backend/tests/services/site_import/test_fidelity_corrections.py; backend/tests/utils/scripts/test_import_squarespace_picture_first.py; backend/tests/utils/scripts/test_import_squarespace_fidelity.py; backend/tests/utils/scripts/test_import_squarespace.py (executed offline: plain paragraphs, decoded entities and whitespace, sentence links and rejection records, reserved page/item identities, acquired documents and surrounding words, gallery/collection introductions, paragraph-first token-safe splitting with unsplittable-token errors, adjacent picture spill and unchanged four-picture cap, actual live/saved drawing and persistence, unchanged Classic regressions). Lengths are rechecked after reserved-identity rewriting inside site_import, without changing redirects. Headingless pictures with no adjacent short prose use an empty body rather than fake HTML words; their overflowing paragraphs remain adjacent. No Home slots or page routes are added.

## Shops

### IMP-SHP-1

**A shop's products become pictures in galleries under one collection.**
On a Picture First site, every product of every Squarespace shop page MUST become a picture, sold
out or not, in the shop's order, with its photo, its title and its description as plain words
(IMP-PAG-6). Each shop page becomes a gallery of the collection named with the import (for Joyce,
`jewelry`), at `/<collection>/<gallery>`, and the collection gets its own page, named from the
collection ("Jewelry"), in the menu in place of the shop pages; the old site's photo galleries
join the same collection. A gallery's address and name drop what Squarespace added: a number
ending such as `-1`, and a shop banner such as " - CODE: Covid—19 to apply 30% discount at
checkout." No discount code is kept anywhere. Every old address, each product's included, MUST
lead to its new page (IMP-PAG-2).

*Why:* Joyce's site is a Squarespace shop: 188 pieces of jewelry in Earrings, Necklaces,
Bracelets and Tagua Line, and no page that links to every gallery the way Mary's Portfolios did.
GitHub Pages cannot sell, so each piece is shown like one of Mary's pictures. The operator
deletes sold-out pieces afterwards, in the admin, if they are not wanted.

For Joyce this gives `/jewelry` with Latest, Earrings, Necklaces, Bracelets and Tagua Line.

Status: Planned · Partial evidence: built by fab-fmcms-34, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/squarespace/picture_first.py; backend/app/services/site_import/squarespace/picture_first_shop.py; backend/app/services/site_import/apply/picture_first.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py (executed offline with disposable databases: four ordered shops, banner cleanup, numeric suffix, empty-shop provenance, source-hub precedence, required-collection refusal, structural parents and menu labels, every old product/gallery redirect, live/saved actual drawing and checked/saved semantics). Follow-up R2-002: the same focused tests verify banner suffixes split across inline markup, including banner-only nodes, retained following paragraphs and links, and actual live/saved prose and SEO without discount text; saved raw source stays unchanged.

### IMP-SHP-2

**A product's price and size go in their own boxes.**
A product's price MUST go in the picture's price box, and only when it is more than zero. A size
written at the end of a product's title, such as "Dyed Slices Tagua Nuts (Red/Black) - 3 inches",
MUST go in the size box ("3 inches") and leave the title without it ("Dyed Slices Tagua Nuts
(Red/Black)"); a title with no size at its end stays as it was. Nothing about stock, sold out or
checkout is kept.

*Why:* on Mary's site the operator moved size and price out of the words into their boxes by
hand, picture by picture; Joyce's titles all end with the length. Tagua Line pieces are listed at
$0, which means no price, not free.

Status: Planned · Partial evidence: built by fab-fmcms-34, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/squarespace/picture_first_shop.py; backend/app/services/site_import/apply/picture_first_shop.py; backend/app/services/site_import/apply/picture_first.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py (executed offline: positive, zero and absent prices including missing variants; sold-out pictures retain prices without tags; hyphen, en dash and em dash with integer/decimal inch sizes in mixed case; nontrailing and non-inch titles unchanged; real checked/saved media fields).

### IMP-SHP-3

**Every imported picture has a title.**
A picture or product with no title on the old site MUST get one written from real words:
"<gallery name>, picture <n>", numbered in the gallery's order. The report MUST list every title
the import wrote, by page, as "title written, please check".

*Why:* Picture First refuses a picture without a title. Joyce's Latest gallery has 9 pictures
with no title, and 3 of her products have none.

Status: Planned · Partial evidence: built by fab-fmcms-34, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/picture_first_shop.py; backend/app/services/site_import/apply/picture_first.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py (executed offline: nine untitled Welcome pictures and three untitled products, numbering among all pictures, independent Latest menu label, retained source alt and description priority, actual generated title advice saved and printed, real drawing and persisted titles).

### IMP-SHP-4

**A home page that only leads elsewhere becomes a front door.**
When the old home page is pictures that link elsewhere, with a few words naming each link, Home
MUST become doors (DES-HOM-2), one per link, in the old order: each door's picture is the first
picture of that link, its title the words that named the link (without words such as "please click
here", capitals as written turned into ordinary title case), and its button leads where the link
did. A link into the site leads to the page that replaced its target, the collection's page for a
gallery the shop joined ("See the jewelry"); a link to another website leads straight there
("Visit Mary Silverwood Estate"), with no page made for it. Any other picture of a link is listed as not
moved. The import MUST list the links it moved this way.

*Why:* Joyce's home page is a front door: "Joyce Robins Jewelry, please click here" over a
necklace, and "Mary Silverwood Estate, please click here" over two of Mary's pastels, linking to
Mary's site. The operator wants Home to be where a visitor chooses between the two.

For Joyce this gives two doors: the necklace to `/jewelry`, and "Clouds" to
`https://www.marysilverwood.com`; "From Taos" is listed as not moved, and there is no "Mary
Silverwood Estate" page.

Status: Planned · Partial evidence: built by fab-fmcms-39, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/picture_first_home.py; backend/app/services/site_import/apply/picture_first.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py; backend/tests/utils/scripts/test_import_squarespace_look.py (executed offline with disposable databases: combined/split names, ordered first-picture doors, direct outside targets with same-host HTTPS upgrade, ordinary-page versus joined-gallery rewriting, caption/extra-picture advice, source identity and real checked/saved media).

### IMP-SHP-5

**A shop's galleries open as a grid.**
Every gallery the import makes from a shop page, and every gallery that joins a shop's collection,
MUST open as the grid (DES-GAL-5); other galleries open as the fading gallery.

*Why:* a shop's pieces are looked at side by side; the operator wants Joyce's jewelry shown as a
grid, with each piece's details on its own page.

Status: Planned · Partial evidence: built by fab-fmcms-39, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/picture_first.py; backend/app/services/site_import/apply/visibility.py
Focused verification: backend/tests/services/site_import/test_picture_first_shop.py; backend/tests/utils/scripts/test_import_squarespace_shop.py; backend/tests/services/site_import/apply/test_visibility.py; backend/tests/utils/scripts/test_import_squarespace_look_compat.py (executed: empty/populated shop grids, joined galleries, unchanged hub and Mary-like fading galleries, actual checker, top-level-only configuration accounting and unchanged nested prose validation).

## The old site's look

### IMP-LOOK-1

**The import reads the old site's own look.**
The importer MUST read what the owner chose for their old site, from its pages and the style sheets
they load: the colours by role (page, words, headings, links and their hover, buttons, footer), the
fonts of the body, headings, site name and menu, the site name exactly as written or the logo
picture, and the header's layout (name left with the menu beside it, or centred with the menu
below) with the name's and menu's letter case and spacing. It reads only these choices; it MUST
NOT copy the old site builder's style sheets, template code or font files.

*Why:* the goal is a site that looks like the owner's on the first day. The owner's colours, fonts,
name and header choices are theirs; Squarespace's template code is not, and the site the owner
publishes to GitHub must be theirs to keep.

Status: Planned · Partial evidence: built by fab-fmcms-39, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/look_read.py; backend/app/services/site_import/look.py; backend/app/services/site_import/colors/read.py
Focused verification: backend/tests/utils/scripts/test_import_squarespace_look.py (executed with synthetic home/own CSS: independent role fonts, catalogue category substitution and reasons, inline styles, Squarespace variables, sole declared font fallback, missing/ambiguous values, exact visible title, logo detection and left/centred headers; no font acquisition).

### IMP-LOOK-2

**The import gives the new site that look, and says how close it came.**
On a Picture First site the import MUST set the site's own look (DES-LOOK-1): the seven-colour
palette made from the old colours, every colour kept readable as the colour editor requires; the
fonts, each one on FaberMax's list (DES-LOOK-2) or else the nearest one on it; and the header
settings (DES-LOOK-3). It MUST print and save a look report: each thing read, what was found, what
was set, and anything it could not match and why, such as a font not on the list.

*Why:* nobody can check a look from a list of pages; the report says what moved, so the operator
fixes the rest in the admin rather than guessing.

For Joyce this gives a white page, grey words, grey links that turn teal on hover, Montserrat
throughout (IMP-LOOK-6), and "joyce robins gallery" in lowercase on the left with no logo.

Status: Planned · Partial evidence: built by fab-fmcms-39, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/look.py; backend/app/services/site_import/apply/drawing.py; backend/app/services/site_import/apply/prepared.py; backend/app/utils/scripts/import_squarespace.py; backend/app/services/site_config/commands.py
Focused verification: backend/tests/utils/scripts/test_import_squarespace_look.py; backend/tests/utils/scripts/test_import_squarespace_shop.py; backend/tests/utils/scripts/test_import_squarespace_look_compat.py (executed live-fetcher/saved preview and apply through the unchanged real checker: proposed/saved identity, palette and fonts agree, reports name found/set approximations, no mutation before drawing, same-run media references and Classic/base compatibility).

### IMP-LOOK-3

**The look can be taken again without importing again.**
The importer MUST be able to take only the look of the old site, live or from an import's saved
copy, and set it on an existing site, changing nothing else: no page, picture, redirect, menu or
hand edit.

*Why:* a site whose owner has already edited it by hand (Mary's) cannot be imported again without
losing that work, but can still take its old look; and trying the look again after an importer fix
should not mean re-importing.

Status: Planned · Partial evidence: built by fab-fmcms-39, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/utils/scripts/import_squarespace.py; backend/app/services/site_import/look.py; backend/app/services/site_import/colors/read.py
Focused verification: backend/tests/utils/scripts/test_import_squarespace_look.py (executed offline on hand-edited populated sites: live/minimal-saved look-only preview/apply, raw page JSON and menu/SEO/media/other-tenant preservation, forbidden content subsystem calls, destructive-flag and Classic refusal, missing saved home/sheet atomic failure, unmatched logo and invalid proposed setting refusal).

### IMP-LOOK-4

**The site's name is the name the old site shows.**
The importer MUST take the site's name from the old site's own title in its header, exactly as
written, letter case included (Joyce's `joyce robins gallery`), and use the page's title, the
store's name or the address only when the header shows no title. It MUST NOT tidy, re-case or
shorten the name; the look report says where the name came from.

*Why:* Joyce's import proposed "Joyce Robins" where her site reads "joyce robins gallery"; the
name is the owner's choice and the first thing a visitor reads.

Status: Planned · Partial evidence: built by fab-fmcms-45, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/look_page.py; backend/app/services/site_import/look_read.py; backend/app/services/site_import/look.py
Focused verification: backend/tests/services/site_import/test_look_read.py; backend/tests/utils/scripts/test_import_squarespace_look.py (executed with synthetic semantic, id-based and bounded navigation headers: innermost title and explicit case recovery, exact lowercase proposal and application, page/store fallback and reported source). An id-based header with a separate tagline yielded only the named title, `Studio`.

### IMP-LOOK-5

**Only the old site's logo becomes the logo.**
The importer MUST take a picture as the logo only when the old site's header shows it in the
place of, or beside, the site's title; a picture in the page's body, a product, gallery or banner
picture is never the logo. When the header shows only words, the new site has no logo and the
report says so.

*Why:* Joyce's import took a necklace photo for her logo; she has no logo, only her name in words.

Status: Planned · Partial evidence: built by fab-fmcms-45, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/look_page.py; backend/app/services/site_import/look_read.py; backend/app/services/site_import/look.py
Focused verification: backend/tests/services/site_import/test_look_read.py; backend/tests/utils/scripts/test_import_squarespace_look.py (executed with synthetic product images before and after a words-only header: preview did not mutate settings, apply cleared both mistaken logo fields, real header images matched known site media or reported unmatched without acquisition). The reader tests also verify that a page-wide `#header` cannot supply an image from outside the bounded masthead.

### IMP-LOOK-6

**Fonts follow what the old site shows, with a free lookalike for a paid font.**
The importer MUST read each font from what the old site's pages actually show for that role
(body, headings, site name, menu), not from every font a style sheet happens to load. A font on
FaberMax's list (DES-LOOK-2) is used as it is; a font not on the list MUST be replaced with its
named free lookalike from a lookalike table kept with the importer (Proxima Nova becomes
Montserrat), and only when it has none, with the nearest font on the list by kind. The report
names each font read, the one set, and why.

*Why:* Joyce's site shows Proxima Nova, a paid Adobe font, everywhere; the import mapped it to a
plain system font and picked up an Ubuntu rule her menu does not show. Montserrat is the free
font closest to it.

Status: Planned · Partial evidence: built by fab-fmcms-45, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/look_css.py; backend/app/services/site_import/look_page.py; backend/app/services/site_import/look_read.py; backend/app/services/site_import/font_lookalikes.json; backend/app/services/site_import/look.py
Focused verification: backend/tests/services/site_import/test_look_read.py; backend/tests/utils/scripts/test_import_squarespace_look.py (executed scoped/inherited/inline family readings, ignored unused declarations, catalogue target checks, named and generic substitutions, and all four Proxima Nova to Montserrat reasons in printed/saved reports and applied settings). The reader tests also cover paragraphs and headings under page-wide navigation tweaks, and shorthand/longhand priority, including inline, variable-based and unreadable shorthands.

## Picture First from the start

### IMP-PF-1

**An import into a Picture First site is checked before anything is saved.**
When the site is a Picture First site, the importer MUST make only pages Picture First can draw,
and before saving anything it MUST draw every page and picture page in Picture First, on the
same rules visitors get. If a page could not be drawn, or any word or picture imported onto it
would not appear on it, the import MUST stop, save nothing, and name the page, the part and the
reason. Code that would show as writing, such as `<p>` or `<a href="...">` in a page's
visible words, counts as a word that does not appear.

*Why:* the first Mary import made parts Picture First ignores (Home's portrait story) or cannot
draw (the Contact page that fell back to Classic), and nobody saw it until the site was live.

It depends on Picture First drawing what Mary's pages hold: [DES-HOM-1](../../../../frontend/src/site/designs.md#des-hom-1)
(Home's own pictures), [DES-GAL-1](../../../../frontend/src/site/designs.md#des-gal-1)
(a gallery with no pictures) and [DES-ALL-1](../../../../frontend/src/site/designs.md#des-all-1)
(pictures and text in any order).

Status: Planned · Partial evidence: rebuilt by fab-fmcms-31, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/apply/drawing.py; backend/app/services/site_import/apply/prepared.py; backend/app/services/site_import/apply/visibility.py; backend/app/services/site_import/apply/plain_text.py; backend/app/services/site_import/apply/writer.py; backend/app/services/export/picture_first.py; backend/app/utils/scripts/import_squarespace.py
Focused verification: backend/tests/services/site_import/apply/test_plain_text.py; backend/tests/services/site_import/test_sentence_import.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py; backend/tests/services/site_import/apply/test_visibility.py; backend/tests/utils/scripts/test_import_squarespace.py (executed with synthetic inputs and disposable databases: visible escaped tags/attributes/entities and undrawn drawable tokens fail as Code shown as words with page/section/part identity; actual anchors contribute labels, not addresses; invalid/partial tokens remain literal; head/style/script and legitimate attributes are excluded, unknown imported values remain inspected. The real visitor/export checker, all-page pre-mutation gate, reserved/stored identities, acquisition cache, non-mutating preview, apply/fresh/replace refusal, exact rows/files preservation and Classic regressions remain intact).

## Search engines

### IMP-SEO-1

**Every page and picture gets words for search engines.**
The import MUST give every page a search-engine title and description, and the site a default
description, written from the page's own name and words and the site's name, never inventing
facts; a title or description the old site had MUST be kept when it reads as words (not an
address). No two pages may get the same title. Titles MUST stay within 60 characters and
descriptions within 160, cut at a whole word. Each picture's own page in Picture First MUST get a title and description built when it is drawn from the picture's title, gallery, medium and size and the site's name, such as "Approaching Taos (40), pastel by Mary Silverwood", so pictures added later get them too; a picture's own description, when it has one, stays its description.

*Why:* Mary's Squarespace site had almost none: no page description, one title that was an
address, and nothing on any of about 100 pictures.

Status: Planned · Partial evidence: built by fab-fmcms-28, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/seo_words.py; backend/app/services/site_import/squarespace/picture_first.py; backend/app/services/site_import/apply/seo.py; backend/app/services/site_import/apply/prepared.py; backend/app/services/site_import/apply/drawing.py; backend/app/services/site_import/apply/writer.py; frontend/src/site/public-head.ts; frontend/src/site/page-kinds/page-head.ts; frontend/src/admin/pages/public/pictureFirst.ts; frontend/src/admin/publish/pictureFirst.ts
Focused verification: backend/tests/services/site_import/apply/test_seo.py; backend/tests/utils/scripts/test_import_squarespace_seo.py; backend/tests/utils/scripts/test_import_squarespace_picture_first_gate.py; frontend/tests/site/public-head.test.ts; frontend/tests/admin/pages/public/pictureFirst-seo.test.mjs (synthetic live/saved imports, factual words and collisions, checked/saved SEO equality, preview/refused-write preservation, actual visitor/export agreement and head-only prior-document comparison; existing non-picture goldens retained).

### IMP-SEO-2

**The Pages list shows which pages' SEO has not been checked.**
Each page an import creates MUST be marked "SEO not checked yet", shown next to the page in the
admin's Pages list, until someone saves that page's search-engine settings in its editor. Pages
made by hand and pictures are never marked. The mark is shown only in the admin.

*Why:* the import's wording is a draft nobody reviewed during the import; the owner needs to see
at a glance which pages they have not read yet.

Status: Planned · Partial evidence: built by fab-fmcms-29, focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/models/cms_pages.py; backend/app/db/migrations/versions/20261213_0019_page_seo_review.py; backend/app/services/site_import/apply/writer.py; backend/app/services/cms_pages/commands.py; backend/app/services/cms_pages/queries.py; backend/app/schemas/cms_pages.py; backend/app/api/endpoints/admin/cms_pages.py; frontend/src/admin/pages/admin/api.ts; frontend/src/admin/pages/admin/types.ts; frontend/src/admin/pages/admin/components/create-page/PageListSection.astro; frontend/src/admin/pages/admin/components/edit-page/EditPage.astro; frontend/src/admin/pages/admin/components/edit-page/PageSeoSection.astro; frontend/src/admin/pages/admin/actions/update.ts
Focused verification: backend/tests/api/endpoints/admin/cms_pages/test_create.py; backend/tests/schemas/page_content/test_page_title.py; backend/tests/api/endpoints/admin/cms_pages/test_seo_review.py; backend/tests/api/endpoints/admin/cms_pages/test_read.py; backend/tests/api/endpoints/admin/cms_pages/test_update.py; backend/tests/api/endpoints/admin/cms_pages/test_update_content.py; backend/tests/db/migrations/test_picture_first_page_copies.py; backend/tests/db/test_seo_review_migration.py; backend/tests/utils/scripts/test_import_squarespace_seo.py; frontend/tests/admin/pages/admin/seo-review-editor.test.mjs; frontend/tests/admin/pages/admin/seo-review-editor.astro.txt; frontend/tests/admin/pages/admin/seo-list.test.mjs (executed with synthetic pages, fake network boundaries, temporary migrated databases and disposable builds: actual title/description changes or transient checked acknowledgement clear the mark; same-value full-form/content-only saves, trimming, empty/None equivalence and omitted/false acknowledgement preserve it; invalid and other-tenant saves preserve metadata and review state; manual pages remain unmarked; private admin detail/list and actual getAdminPage retain the flag without public/internal/export leakage; compiled real content/contact/Home/media editors show only an initially unticked marked-page checkbox and the actual action sends true only when checked; existing Pages labels, draft/drawing notices and revision 0018 downgrade/re-upgrade assertions pass with 0019 present). Follow-up S1-001: executed both create and page-title test files (72 passing), retaining full-field persistence and invalid-save equality assertions with the private detail-only false review flag; production create responses and public contract assertions remain unchanged.

## A site already in FaberMax

### IMP-CPY-1

**A site already in FaberMax can be made again as a new Picture First site.**
Given another site in FaberMax with `--copy-site <slug>`, the importer MUST read that site's
published pages, their words and pictures, its series and its menu, into the same plan a website
import gives, and build the new site through the Picture First path (IMP-PF-1 included). A
picture page with picture pages under it is the series hub, and each page under it is a series
of the source pictures in the page's collection whose category is the page's last address part,
in their own order, with their titles and descriptions. One to four picture tiles on the source
Home that each lead to a page MUST become Home's doors (DES-HOM-2), in order, with the tile's
picture, its words as the door's title, and its address; Home's other pictures and words are
reported as not moved. After the pages are saved, the new site MUST get the source site's colours,
fonts, header settings and a copy of its logo, saved through the same checks as the admin, and use
its own look. The source site MUST only be read: its pages, pictures, settings and files stay as
they were, and only its own picture files are copied.

*Why:* Wendy's site was built in FaberMax the old way and is served from its export on GitHub
Pages, which no website reader can read back; site `wendy-foster-creative` holds the originals,
and `wendyfostercreative` is made from it.

Status: Planned · Partial evidence: built directly (not by FAS), focused checks passing; the FAS docs tool cannot cite Python code yet.
Implemented in backend/app/services/site_import/cms_site/reader.py; backend/app/services/site_import/cms_site/look.py; backend/app/services/site_import/apply/picture_first_home.py; backend/app/utils/scripts/import_squarespace.py; backend/app/schemas/site_import.py
Focused verification: backend/tests/services/site_import/cms_site/test_copy_site.py (executed with a synthetic old-drawing site and disposable databases: plan shape, menu, series under the hub, own-picture-only fetcher, non-mutating preview, applied copy and an unchanged source)
