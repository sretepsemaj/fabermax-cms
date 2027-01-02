---
kind: spec
domain: DES
status: current
appendix: none
---

# Five-screen page designs

**Status:** Current. Governing spec for the `DES` domain
([registry](../../../architecture.md#domain-code-registry)), covering `frontend/src/site/`.

The Picture First page designs, moved from the FaberMax CMS builder, draw a site's public pages
for five screens: phone and tablet, each upright and sideways, and laptop. “As the builder did” describes the approved design;
Mary's current complete drawing is checked by DES-ORG-5. The public adapter consumes this package for
every site (DES-ONE-1); ordinary visitor recovery is governed by DES-ALL-1.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Screens](#screens) | DES-SCR-1 | 1 Current |
| [Package](#package) | DES-PKG-1 | 1 Current |
| [Templates](#templates) | DES-TPL-1, DES-TPL-2 | 2 Current |
| [Picture page](#picture-page) | DES-PCE-1, DES-PCE-2, DES-PCE-3 | 3 Current |
| [CMS data](#cms-data) | DES-CMS-1, DES-CMS-2, DES-CMS-3 | 3 Current |
| [Site settings](#site-settings) | DES-SET-1, DES-SET-2 | 1 Planned, 1 Superseded |
| [Pages from the CMS](#pages-from-the-cms) | DES-MAP-1, DES-MAP-2, DES-MAP-3, DES-TPL-3, DES-PAG-1 | 5 Current |
| [The switch](#the-switch) | DES-SWT-1, DES-SWT-2 | 2 Superseded |
| [Mary dialled in](#mary-dialled-in) | DES-MAP-4, DES-TPL-4, DES-TPL-5, DES-PAG-2, DES-SWT-3 | 4 Current, 1 Superseded |
| [Motion](#motion) | DES-MOT-1 | 1 Current |
| [One Picture First](#one-picture-first) | DES-OLD-1 | 1 Superseded |
| [Header](#header) | DES-HDR-1 | 1 Current |
| [About and Contact](#about-and-contact) | DES-SUB-1, DES-CNT-1, DES-CNT-2, DES-CNT-3, DES-SID-1 | 4 Current, 1 Superseded |
| [Contact section](#contact-section) | DES-CON-1, DES-CON-2, DES-CON-3 | 2 Current, 1 Planned |
| [Picture First everywhere](#picture-first-everywhere) | DES-ORD-1, DES-ALL-1, DES-ALL-2, DES-ALL-3, DES-ALL-4, DES-TPL-6 | 5 Current, 1 Planned |
| [Page title](#page-title) | DES-TTL-1 | 1 Current |
| [Moved sites](#moved-sites) | DES-HOM-1, DES-HOM-2, DES-HOM-4, DES-GAL-1, DES-GAL-2 | 5 Current |
| [Links in text](#links-in-text) | DES-LNK-1 | 1 Current |
| [All pictures](#all-pictures) | DES-GAL-3, DES-GAL-4, DES-GAL-5 | 3 Current |
| [Each site's own look](#each-sites-own-look) | DES-LOOK-1, DES-LOOK-2, DES-LOOK-3 | 3 Current |
| [Every setting honoured](#every-setting-honoured) | DES-SET-3, DES-SET-4 | 2 Current |
| [Parts](#parts) | DES-PRT-1, DES-PRT-2 | 2 Current |
| [Header, footer and menu](#header-footer-and-menu) | DES-HDR-2, DES-HDR-3, DES-FTR-1, DES-FTR-2, DES-FTR-3, DES-MNU-1, DES-MNU-2, DES-HOM-3, DES-KEEP-1 | 8 Current, 1 Superseded |
| [The admin](#the-admin) | DES-ADM-1, DES-ADM-2, DES-ADM-3, DES-ADM-4 | 4 Current |
| [Section cards](#section-cards) | DES-CRD-1, DES-CRD-2, DES-CRD-3, DES-CRD-4, DES-CRD-5, DES-CRD-6, DES-CRD-7 | 7 Current |
| [Picture First only](#picture-first-only) | DES-ONE-1, DES-ONE-2, DES-ONE-3, DES-ONE-4, DES-ONE-5, DES-ONE-6, DES-ONE-7 | 6 Current, 1 Planned |
| [Where things live](#where-things-live) | DES-ORG-1, DES-ORG-2, DES-ORG-3, DES-ORG-4, DES-ORG-5, DES-ORG-6 | 6 Current |
| [The FaberMax app's look](#the-fabermax-apps-look) | DES-APP-1, DES-APP-2, DES-APP-3 | 3 Current |

## Screens

### DES-SCR-1

**Every public page is right on all five screens.**
Every page a design draws MUST be checked in a real browser at the five screens in
`backend/app/cms/screens.py`, with motion on and reduced, with no sideways scroll.

*Why:* a site is seen on phones and tablets turned either way as often as on a laptop.

Status: Current · Implemented by: `frontend/src/site/page-kinds/not-found.ts` `renderNotFound`; `frontend/src/site/screens/screens.ts` `SCREENS`, `TESTED_SIZES`, `screenFor`, `screensCss`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory` (saved-order content); `frontend/src/site/screens/resolve-screen-media.ts` `resolveScreenMedia` · Verified by: `frontend/tests/site/page-kinds/cms-screens.test.ts` "DES-SCR-1 DES-CMS-1: Mary five renderers at every screen and motion, including below-fold content" (Chromium, ten screen/motion cases); `frontend/tests/site/page-kinds/home.test.ts` "DES-SCR-1 DES-TPL-1: actual documents at ten screen/motion cases and no JavaScript"; `frontend/tests/site/route-screens.test.ts` "DES-SCR-1 DES-MAP-2: mapped Mary About Press Contact at ten screen/motion cases" (Chromium, local images and below-fold text); `frontend/tests/site/page-kinds/piece-screens.test.ts` "DES-PCE-3 DES-SCR-1: Mary pictures at five screens, both motion settings and no JavaScript" (Chromium, 40 picture/screen/motion/JavaScript cases); `frontend/tests/site/page-kinds/flow-screens.test.ts` "DES-MOT-1 DES-SCR-1: fine-step gallery and complete Home cycle on five screens, reduced and no JavaScript" (executed and passed; local HTTP, four cms-live paintings, at most 5%-screen scroll steps, 100-ms Home samples, effective ancestor opacity, compact fallbacks); `frontend/tests/site/page-title-screens.test.ts` (DES-TTL-1 both galleries with clipped accessible headings and no empty title band); `frontend/tests/site/content-reading-screens.test.ts` additionally verifies title-off Contact and both interleaved content/contact templates across all ten screen/motion cases, with no overlap, no overflow and no-script reachability. `frontend/tests/site/home-gallery-screens.test.ts` "DES-HOM-1 DES-GAL-1 DES-SCR-1 DES-MOT-1: own pictures and empty galleries at ten screen/motion cases" verifies own slides, empty categories and name-only covers at the same five exact sizes with both motion settings. `frontend/tests/site/page-kinds/not-found-screens.test.mjs` verifies missing and failed addresses with Picture First chrome, visible words and Home link, no overflow and no script errors at all ten screen/motion cases.

## Package

### DES-PKG-1

**The designs run anywhere the CMS runs.**
The Picture First designs (screens, styles, motion and page renderers) MUST live in
`frontend/src/site/` and MUST draw a page without reading any file: styles are
carried in modules the code imports, so the same code works under plain Node, in tests and in the
built Astro server. Code in `frontend/src/site/` MUST import nothing at run time from outside
that folder; it MAY import CMS types with `import type`.

*Why:* the builder read its stylesheets from disk, which breaks once the CMS is built for live.

Status: Current · Implemented by: `frontend/src/site/page-kinds/not-found.ts` `renderNotFound` (embedded styles and no I/O); `frontend/src/site/style/index.ts` `pictureFirst`, `SkinSite`; `frontend/src/site/parts/header/index.ts` `sharedHeader`; `frontend/src/site/parts/footer/index.ts` `sharedFooter`; `frontend/src/site/parts/menu/index.ts` `topLevelLinks`; `frontend/src/site/parts/look/index.ts` `ownLookCss`; `frontend/src/site/read/library.ts` `Piece`, `LibraryImage`, `LibraryDocument`, `Library`; `frontend/src/site/screens/stylesheet-check.ts` `checkStylesheet`, `checkStylesheets` · Verified by: `frontend/tests/site/package.test.ts` "DES-PKG-1: embedded styles and runtime imports remain inside site/"; Astro check (zero errors) DES-ALL-3 package evidence: `frontend/src/site/draws.ts` `pictureFirstDraws` imports the shared JSON as a portable module. `frontend/tests/site/package.test.ts` checks the specific JSON-module exception while retaining the no-filesystem/no-outside-runtime-import checks; `frontend/tests/site/draws.test.ts` checks exact mirror parity.

## Templates

### DES-TPL-1

**The pages look as the builder drew them.**
Home, the gallery index, a gallery category, the story page and the contact page MUST keep the
builder's render function names and parameters, and for the same input MUST produce the same HTML
as the builder did except where a Current drawing clause expressly changes that output. These exceptions include DES-HOM-1's explicitly selected own-picture mode and
DES-GAL-1's empty categories and name-only index entries, and where DES-TPL-2 says otherwise, for the gallery and Home motion
that DES-MOT-1 changes, for the header logo and page-title sizes that DES-HDR-1 changes,
for the sharedHeader ancestor-current marking of DES-SUB-1, for the story and contact changes
of DES-SUB-1, DES-CNT-1 and DES-CNT-2, and for the short-screen header and scene styles of
DES-SID-1 (including embedded shared base and Home stylesheet changes), and for DES-CON-2's
ordered optional contact sections and their styles. DES-ORD-1 permits interleaved picture/text
order; natural-order pages retain complete base bytes, including styles and scripts.
DES-TTL-1 additionally permits conditional
hidden-heading presentation only when show_page_header is false; missing and true preserve
all base document bytes, including styles and scripts, except for the independent own-picture
and empty-gallery cases above. Featured Home, fully pictured indices and nonempty categories
retain their complete pre-fab-fmcms-20 bytes for that change. Later changes to chrome, galleries, motion and stories are governed by their own clauses; removing the previous renderer changes none of Mary's complete documents (DES-ONE-3).
CMS contact-template pages now use the same
story drawing as content pages, preserving the saved order and page identity; the CMS contact
template and choices remain. The public renderContentContact API remains supported, but is no
longer the CMS route implementation.

*Why:* the operator approved these pages at five screens in the builder; moving them must not
change them.

Status: Current · Implemented by: `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaIndex`, `renderMediaCategory`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact` (legacy API retained; story supports DES-ORD-1 order) · Verified by: `frontend/tests/site/read/picture-order.test.ts` (natural and interleaved order on both templates); `frontend/tests/site/page-kinds/content.test.ts` "DES-TPL-1: story escaping, document lookup, three/four pictures and nested validation", "DES-TPL-1: contact validates nested fields and preserves escaped static details"; `frontend/tests/site/content-reading.test.ts` (story markup and current links); `frontend/tests/site/read/contact-sections.test.ts` (contact routing and order); `frontend/tests/site/mary-fingerprint.test.mjs` (complete pages, pictures and shaped export).

### DES-TPL-2

**Every picture appears, with only the details it has.**
A picture's medium, size and price MUST each be shown only when set, in that order, exactly as
written; a picture with none of them MUST still appear in its gallery category.

*Why:* in the CMS every gallery picture is a piece, but not every piece has its details filled in.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/index.ts` `renderMediaCategory`; `frontend/src/site/read/library.ts` `Piece` · Verified by: `frontend/tests/site/page-kinds/partial-details.test.ts` "DES-TPL-2: every category piece appears with only its nonblank details in order"; `frontend/tests/site/page-title.test.ts` verifies title-off leaves gallery artwork markup and metadata unchanged. `frontend/tests/site/home-gallery.test.ts` checks that empty categories draw no invented pictures.

## Picture page

### DES-PCE-1

**Each picture has its own page with its details as the artist wrote them.**
A picture page MUST show the whole picture, its title, and then its size, medium, price and
description, in that order, each only when set and exactly as written; a picture with none of them
still has its page.

*Why:* on Squarespace each picture carried the artist's own lines (size, medium, price), and
visitors decide from them.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/index.ts` `renderMediaPiece`, `MediaPieceContent`, `mediaPieceTemplate` · Verified by: `frontend/tests/site/page-kinds/media-piece.test.ts` "DES-PCE-1 DES-PCE-2: declaration, Mary details, escaping and validation"

### DES-PCE-2

**A visitor can move through the gallery from picture to picture.**
A picture page MUST link to the previous and next picture of the same gallery, in the gallery's
order, leaving out the link that does not exist at either end, and MUST link back to its gallery.
Neither a picture page nor a picture shown in a gallery may offer a way to ask about that
picture (no "Ask about this piece"), on any site.

*Why:* visitors browse picture to picture; the operator does not want a question on every
painting, and the Contact page in the menu is the way to get in touch.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/index.ts` `renderMediaPiece`, `renderMediaCategory`, `pieceNeighbours` (enquiries removed and exact obsolete CSS filtered locally); `frontend/src/site/route.ts` `renderSitePage` (no contact-path computation or ask callbacks) · Spans: `frontend/src/admin/pages/public`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/page-kinds/media-piece.test.ts` (details, escaping, ignored callbacks and unchanged neighbours); `frontend/tests/site/gallery-all.test.ts` (synthetic first/middle/last navigation, all details, prefixes, absence of enquiries on galleries and pictures); `frontend/tests/site/mary-fingerprint.test.mjs` (complete Mary gallery and picture documents); `frontend/tests/site/gallery-all-screens.test.ts`, `frontend/tests/site/page-kinds/piece-screens.test.ts`, `frontend/tests/site/page-kinds/flow-screens.test.ts` (Chromium navigation, whole pictures and retained gallery motion). The ignored optional `askUrl` compatibility slots retain the following `currentPath` and `options` positions.

### DES-PCE-3

**The whole picture is in view on every screen.**
On all five screens, upright and sideways pictures alike, the whole picture MUST be visible
without scrolling or cropping when the page opens; on sideways screens the words sit beside the
picture, on upright screens below it.

*Why:* a painting cut off at the edge of a phone or laptop screen misrepresents it.

Status: Current · Implemented by: `frontend/src/site/style/Piece.css.ts`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaPiece` · Verified by: `frontend/tests/site/page-kinds/piece-screens.test.ts` "DES-PCE-3 DES-SCR-1: Mary pictures at five screens, both motion settings and no JavaScript" (Chromium, 40 picture/screen/motion/JavaScript cases)

## CMS data

### DES-CMS-1

**The designs draw from the CMS's own data.**
A translator MUST turn a site's settings, its pages and its public pictures, as the CMS front end
loads them, into the site and gallery picture library the designs draw from. Only gallery pictures with a
collection, category and slug take part, in the CMS's order; their medium is the materials joined
with ", ", and size and price are kept exactly as written. The menu is the published top-level
pages shown in the menu, in menu order. A picture that cannot be drawn (no width or height) is left
out and reported by name, never silently. Explicit own Home photos (DES-HOM-1) are resolved
separately by file path with required section alt and dimensions; they do not broaden gallery
eligibility or become pieces.

*Why:* the operator keeps editing in the CMS admin; the designs must show what is saved there.

Status: Current · Implemented by: `frontend/src/site/read/cms.ts` `fromCms`; `frontend/src/site/parts/menu/index.ts` `topLevelLinks` · Verified by: `frontend/tests/site/read/cms.test.ts` "DES-CMS-1: Mary exact details, public order, labels and immutable input", "DES-CMS-1: eligibility precedes ordered dimension diagnostics", "DES-CMS-1: optional details and tagline preserve only intended whitespace", "DES-CMS-1: navigation filtering, ties, missing orders and labels"; `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos" proves own photos do not broaden the gallery library.

### DES-CMS-2

**Home without its own pictures shows the pictures marked Featured.**
Home without its own pictures (DES-HOM-1) MUST show the pictures marked Featured, in the CMS's order, at most six; with fewer than
three, it MUST add the first other pictures in order until there are three.

*Why:* the Featured checkbox is how the operator chooses Home's pictures.

Status: Current · Implemented by: `frontend/src/site/read/cms.ts` `featuredPieces` · Verified by: `frontend/tests/site/read/cms.test.ts` "DES-CMS-2: zero, two, three, seven Featured, filtering and small libraries"; `frontend/tests/site/home-gallery.test.ts` "DES-TPL-1 DES-CMS-2: an empty strip leaves Featured Home intact" proves absent/empty own strips retain the full Featured output.

### DES-CMS-3

**A picture's description comes from the CMS too.**
The translator MUST carry each picture's description, when not blank, exactly as written; the
gallery category page does not show it.

*Why:* some pictures carry a line the others do not, such as "Limited Edition of 65, Unframed".

Status: Current · Implemented by: `frontend/src/site/read/cms.ts` `fromCms`; `frontend/src/site/read/library.ts` `Piece` · Verified by: `frontend/tests/site/read/cms-description.test.ts` "DES-CMS-3: description preserved exactly or omitted, with unchanged category HTML"

## Site settings

### DES-SET-1

Status: Superseded by [DES-ONE-1](#des-one-1) — there is no longer a choice of design: every site is drawn by Picture First.

### DES-SET-2

**A site can have a tagline.**
Every site MAY have a tagline of at most 120 characters, saved, edited and exported the same way;
the Picture First designs draw it under the site name, and nothing when it is empty.

*Why:* Picture First shows a short line such as "Pastels of New Mexico" that the CMS had nowhere to
keep.

Status: Planned

## Pages from the CMS

### DES-MAP-1

**Each public page of a Picture First site has its Picture First page.**
For a site path, the designs MUST pick the page from the CMS's own pages and pictures: the home
page becomes Home, which shows its own pictures from the first nonempty gallery_strip Photos
list, or the Featured pictures, and one link. The link still comes from the first top-level
section value with a label and site-path href, then the existing gallery fallback; item links
never select it. Other Home sections are not drawn. A gallery page with gallery pages under it
becomes the gallery index, with those published pages in menu order and each cover the first
picture of its gallery, retaining empty galleries by name without a cover; any other gallery page
becomes its gallery; a gallery picture's path becomes its picture page, linking back to its
gallery; a content page becomes a story page; a contact page
uses the same story drawing with its ordered optional contact sections (DES-CON-2), retaining the
CMS contact template. A missing public address gets the Picture First not-found page. A page
the designs cannot draw faithfully is reported and gets its kept copy, or the Picture First
not-found page when no copy is available (DES-ALL-1), never drawn with parts missing.
The pure renderer retains the internal kind: classic failure result. No consumer may treat
it as a successful drawing. Preview draws the selected saved or validated unsaved revision.
For ordinary visitors the internal page projection supplies published pages and a content-free
marker for an unpublished requested address, so it takes precedence over a colliding picture.
The browser-facing public page list still omits unpublished pages.
Visitor snapshot exports instead use DES-ALL-4's shared drawing boundary: every required
published address must draw, without recovery from a kept copy.

*Why:* every public address needs a faithful drawing of its own content.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage` (portable routing results); frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse, visitor recovery); frontend/src/admin/pages/public/api.ts (getCmsPages); frontend/src/admin/pages/public/pictureFirstPages.ts (pictureFirstPages); backend/app/api/endpoints/internal/picture_first_copies.py (get_pages, copy_site) · Spans: `frontend/src/admin/pages/public`, `backend/app/api`, `backend/app/models`, `backend/app/schemas`, `backend/app/services/cms_pages` · Verified by: backend/tests/api/endpoints/internal/test_picture_first_pages.py (real public filtering and content-free tenant-scoped reservation); `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs` (actual page loader, unpublished picture collision with stale copy); `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` (absence precedence, MappingError and exception recovery, exempt exports); `frontend/tests/site/read/picture-order.test.ts`; `frontend/tests/site/route.test.ts` "DES-MAP-1: Mary routing, Featured selection, menu covers and collection-aware pieces"; "DES-MAP-1 DES-MAP-2: explicit fallbacks and Home small libraries"; `frontend/tests/site/read/contact-sections.test.ts` (ordered contacts on both CMS page templates; unrelated validation retained); `frontend/tests/site/page-title.test.ts` verifies the saved title choice on content/contact and both gallery routes, with Home and pictures unchanged. `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos" and "DES-GAL-1 DES-TTL-1: empty introductions, ordered name-only covers, all-empty and invalid references" verify the new branches, unchanged link precedence, publishing/menu order and immutable inputs. Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies that `renderSitePage` retains its kinds and exact compatibility reason strings while carrying the original structured `MappingError`; page-wide failures have no invented section. `frontend/tests/admin/pages/public/pictureFirst-reasons.test.mjs` verifies that the actual visitor adapter retains this metadata without changing kept-response bytes or headers. DES-ALL-3 compatibility evidence: `frontend/src/site/route.ts` `renderSitePage` now consumes the shared legacy Home layout table, never the write projection. `frontend/tests/site/mary-fingerprint.test.mjs` checks complete visitor documents including SEO, order and link precedence.

### DES-MAP-2

**A page shows what the CMS holds, nothing invented and nothing dropped.**
Story and contact pages MUST be made from the page's own sections in order: a section with a
photo becomes a picture section, a text section becomes text, a list of links becomes links, and
contact_visit sections from both content and contact pages become ordered contact sections, with
all fields optional (DES-CON-1). They may repeat before, between or after supported sections;
contact sections themselves impose no position, count or required-field restrictions. Text is kept exactly as written, paragraphs
split at blank lines. Pictures beside text are only the photos the page itself holds. The unrelated
four-picture limit remains, enforced by the admin and backend under DES-ORD-1; pictures and
text may occur in any order. Contact-section photos do not count as story pictures. Invalid
fields, unsupported content and unsafe references still fail explicitly. Picture scenes
(numbered parts, each with a picture and text) become story picture sections; a list of
questions and answers becomes a questions section; and a call to action (title, text and up
to two links) becomes a links section, each in its saved place.

*Why:* the operator chose to follow the CMS: what is edited in the admin is what visitors see.

Status: Current · Implemented by: `frontend/src/site/read/sections.ts` `mapSections` (picture scenes, questions, calls to action and all saved picture/text orders; validation retained) · Verified by: `frontend/tests/site/mary-live.test.ts`; `frontend/tests/site/mary-live-screens.test.ts` (retained scene/question/CTA evidence from DES-MAP-4); `frontend/tests/site/read/picture-order.test.ts` (both photo branches and shared counts); `frontend/tests/site/route.test.ts` "DES-MAP-2 DES-MAP-3: Mary saved sections, exact paragraphs, local photos and no mutation"; "DES-MAP-2 DES-PAG-1: saved sections, escaping, SEO precedence and prefixed context"; `frontend/tests/site/read/contact-sections.test.ts` (moved Mary, order, repetition, empty values, nested security and immutable input). Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies explicit codes and saved CMS positions/IDs through nested scene, contact, link and text validation, without parsing messages or changing failure decisions. Scene overflow names its CMS section, not a fictitious fifth section; `picture-order.test.ts` checks the four-picture limit and saved order. DES-ALL-3 compatibility evidence: `frontend/src/site/read/sections.ts` `mapSections` reads the shared legacy type/layout and field tables without changing its validators, MappingError metadata or mapping order. `frontend/tests/site/mary-fingerprint.test.mjs` checks the complete Mary drawing; the existing failure, contact, order and site tests retain their original assertions.

### DES-MAP-3

**Section photos are drawn like gallery pictures, but never shown as pieces.**
A photo a page section uses MUST be found among the site's public pictures by its file path and
drawn at its own size and alt text (a contact section's explicit alt takes precedence over the
media record's alt); it never becomes a gallery piece or picture page. Section use alone does
not select it for Home: only an explicit Home Photos selection (DES-HOM-1) can do that, with
its own required alt text rather than the story-photo fallback.

*Why:* About and Contact show the artist's portrait and the contact photo, which are not for sale.

Status: Current · Implemented by: `frontend/src/site/read/page-photos.ts` `pagePhotos` (unchanged resolver used in every saved position) · Verified by: `frontend/tests/site/read/picture-order.test.ts` (repeated image references and excluded contact photos); `frontend/tests/site/route.test.ts` "DES-MAP-2 DES-MAP-3: Mary saved sections, exact paragraphs, local photos and no mutation"; "DES-MAP-1 DES-MAP-2: explicit fallbacks and Home small libraries"; `frontend/tests/site/read/contact-sections.test.ts` (contact photo alt and image callback); `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos" verifies only explicit own selections can use ordinary public media on Home, without piece pages. Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies missing-photo failures through the original isolated photo resolver, with the saved section context and unchanged technical message. `frontend/tests/site/route.test.ts` retains dimensions, alt priority and copied-library assertions; no photo eligibility or successful drawing changed.

### DES-TPL-3

**Story and contact pages fit any amount of content.**
A story or contact page MUST accept zero to four picture sections and any text in any order,
drawn through the same story renderer. The admin and backend MUST keep the four-picture limit
(DES-ORD-1). Contact sections remain optional, repeatable and ordered among supported pictures
and text, and their photos do not count against that limit. With three or four picture sections and no contact text, the HTML
stays exactly the builder's except the styles and reading changes authorized by DES-TPL-1,
including DES-TTL-1's false-only title presentation; missing and true retain base bytes.
The public renderContentContact renderer still accepts its legacy details and trailing text.

*Why:* About has one portrait and many text blocks; Press has no pictures at all.

Status: Current · Implemented by: `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact`; `frontend/src/site/page-kinds/content/text.ts` `bodyHtml`, `renderTextSections` (grouped in saved order without changing natural-order bytes) · Verified by: `frontend/tests/site/read/picture-order.test.ts`; `frontend/tests/site/page-kinds/content-flexible.test.ts` "DES-TPL-3: zero through four pictures, fifth rejected, exact paragraph parts"; "DES-TPL-3: contact trailing text kinds, ordering, links and nested validation"; `frontend/tests/site/read/contact-sections.test.ts` (ordered optional/repeated contacts and pictures; malformed order entries remain rejected); `frontend/tests/site/page-title.test.ts` verifies title-off leaves all section markup unchanged and true and absent draw identically.

### DES-PAG-1

**Every Picture First page carries what the site needs around it.**
Given the page's language, description, canonical address and share details, and a function that
turns a site path into its address, a page MUST put them in its head and send every site link and
picture through that function; given none, it MUST stay exactly as drawn today.

*Why:* search engines, sharing and sites served under a path prefix need these on every page.

Status: Current · Implemented by: `frontend/src/site/page-kinds/page-head.ts` `PageHead`, `PageOptions`, `pageContext` (unchanged head surrounding ordered stories) · Verified by: `frontend/tests/site/read/picture-order.test.ts` (full documents include page identity); `frontend/tests/site/page-kinds/page-head.test.ts` "DES-PAG-1: Home optional head/href and omitted context equality"; "DES-PAG-1: MediaIndex optional head/href and omitted context equality"; "DES-PAG-1: MediaCategory optional head/href and omitted context equality"; "DES-PAG-1: MediaPiece optional head/href and omitted context equality"; "DES-PAG-1: ContentStory optional head/href and omitted context equality"; "DES-PAG-1: ContentContact optional head/href and omitted context equality"; `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos" and "DES-GAL-1 DES-TTL-1: empty introductions, ordered name-only covers, all-empty and invalid references" cover own-image processing, escaping and prefixed name-only links.

## The switch

### DES-SWT-1

Status: Superseded by [DES-ONE-1](#des-one-1) — every site and every visitor, demo visitors included, now gets Picture First.

### DES-SWT-2

Status: Superseded by [DES-ONE-1](#des-one-1) — no site stays on Classic; the operator decided to remove it.

## Mary dialled in

### DES-MAP-4

Status: Superseded by [DES-ALL-1](#des-all-1) — visitor failures use a kept drawing or the not-found page.

### DES-TPL-4

**A story picture section may have no heading.**
A picture section whose part has no heading MUST be drawn with its picture and text and no
heading; with a heading it stays exactly as today.

*Why:* three of the four parts of her About story have no heading, and none may be invented.

Status: Current · Implemented by: `frontend/src/site/page-kinds/content/index.ts` `StorySection`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory` (optional headings retained in ordered groups) · Verified by: `frontend/tests/site/read/picture-order.test.ts`; `frontend/tests/site/page-kinds/mary-details.test.ts` (executed and passed); independent acceptance exact HTML comparisons (executed and passed); `frontend/tests/site/read/contact-sections.test.ts` verifies the unchanged picture behavior while contacts interleave without becoming picture scenes. `frontend/tests/site/page-title.test.ts` verifies the DES-TTL-1 page heading does not alter section headings.

### DES-TPL-5

**Galleries are named by their titles.**
Where a page names a gallery picture's gallery (Featured Home, a gallery page), it MUST show the gallery page's
title, such as "Specific Landscapes: Acoma and Churches", not its web name
("desert-landscapes"); a gallery picture with no gallery page keeps today's text.
Own Home photos have only their explicitly supplied title and independent label (DES-HOM-1),
never inherited gallery or media titles.

*Why:* the web name is for addresses, not for visitors.

Status: Current · Implemented by: `frontend/src/site/read/library.ts` `LibraryImage`; `frontend/src/site/read/cms.ts` `fromCms`; `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaCategory` · Verified by: `frontend/tests/site/page-kinds/mary-details.test.ts`; `frontend/tests/site/read/cms.test.ts` (executed and passed); `frontend/tests/site/page-title.test.ts` verifies title-off preserves gallery labels and artwork titles. `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos" proves own labels and titles are independent of gallery eligibility.

### DES-PAG-2

**No empty search details.**
A page with no description MUST leave the description, share description and card description
tags out instead of printing them empty.

*Why:* empty description tags tell search engines the page has nothing to say.

Status: Current · Implemented by: `frontend/src/site/page-kinds/page-head.ts` `pageContext` · Verified by: `frontend/tests/site/page-kinds/mary-details.test.ts` (executed and passed across all six renderers)

### DES-SWT-3

**Site members can get to the admin from a Picture First page.**
A logged-in member of the site MUST see a small bar on Picture First pages with a link to edit
that page (or to the admin when there is no page to edit); visitors and the visitor export MUST
never get it. The bar and the room it keeps free come after the page, so the page still starts at
the top of the screen.

*Why:* the operator needs to reach the editor while looking at the site.

Status: Current · Implemented by: `frontend/src/site/admin-bar.ts` `renderAdminBar`; frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse, fresh/kept/not-found responses; bar never persisted) · Spans: `frontend/src/admin/pages/public` · Verified by: `frontend/tests/admin/pages/public/pictureFirst-admin-bar.test.ts` (pure escaping and actual adapter integration); `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` (fresh/copy member insertion, persisted HTML excludes the bar; preview/export exclusions); `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs` (unpublished-address member 404 has the generic admin link, with no draft identity or stale copy). Additive diagnostic evidence: `frontend/tests/admin/pages/public/pictureFirst-reasons.test.mjs` verifies structured recovery logging through the actual adapter. The existing `pictureFirst-admin-bar.test.ts`, `pictureFirst-copies.test.mjs` and `pictureFirst-regressions.test.mjs` were rerun unchanged in their member-bar and exemption assertions; diagnostic metadata neither inserts nor persists extra visitor content. DES-ALL-4 evidence: `frontend/tests/admin/publish/picture-first.test.mjs` verifies actual snapshot responses with siteMember set never insert an admin bar or access copies; backend/tests/services/export/test_picture_first_export.py checks every built page for absence of the bar. The export-only helper is `frontend/src/admin/publish/pictureFirst.ts` `drawPictureFirstExport`; additional Spans: `frontend/src/admin/publish`, `backend/app/services/export`. The existing member-bar and ordinary visitor regressions passed unchanged. The rejected-footer regression in `frontend/tests/admin/publish/picture-first.test.mjs` also verifies export failure with siteMember set and no copy access.

## Motion

### DES-MOT-1

**Paintings flow from one to the next with no empty screen.**
On a gallery page, as one painting fades out the next MUST fade in at the same place, and the Home
slideshow MUST cross-fade from one painting to the next; at no moment while moving between
paintings may the picture area be empty, on any of the five screens. Each painting is still shown
fully for a good stretch, and its words never overlap the next painting's words. With reduced
motion there are no fades, and paintings follow one another with no empty screen between them.
Own Home's one to twelve slides use an isolated clock and two loaded layers; reduced motion
advances only through the accessible Next picture button. Its first picture and Home link
remain usable without JavaScript. Featured Home keeps its six-picture clock and complete
serialized script unchanged. Empty categories have no motion stage or script.

*Why:* the operator saw a long white gap after each painting and wants them to flow straight into
one another.

Status: Current · Implemented by: `frontend/src/site/motion/handover.ts` `galleryFrame`, `homeFrame`, `gallerySample`, `homeSample`; `frontend/src/site/motion/curve.ts` `FLOW_CURVE`; `frontend/src/site/motion/scroll.ts` `galleryScrollScript`; `frontend/src/site/motion/clock.ts` `clockScript`; `frontend/src/site/motion/own-clock.ts` `ownHomeSample`, `ownClockScript`; `frontend/src/site/page-kinds/home/own.ts` `renderOwnHome`;  `frontend/src/site/style/Gallery.css.ts`; `frontend/src/site/style/Home.css.ts`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaCategory`; `frontend/src/site/page-kinds/home/index.ts` `renderHome` · Verified by: `frontend/tests/site/motion/handover.test.ts` (dense complementary ramps, maximum opacity at least 0.5, full plateaus, exclusive words, boundaries/wraparound, single/reduced and invalid inputs); `frontend/tests/site/page-kinds/flow-screens.test.ts` "DES-MOT-1 DES-SCR-1: fine-step gallery and complete Home cycle on five screens, reduced and no JavaScript"; `frontend/tests/site/motion/scroll.test.ts` (bounded event-driven gallery, coalescing and resize); `frontend/tests/site/motion/clock.test.ts` (delayed image loading, deterministic wall-clock samples, live preferences and malformed data); `frontend/tests/site/mary-fingerprint.test.mjs` (complete documents including motion scripts). All named evidence executed and passed. `frontend/tests/site/page-title.test.ts` verifies DES-TTL-1 leaves gallery scenes and motion script bytes unchanged; `frontend/tests/site/page-title-screens.test.ts` exercises both motion settings with title-off. `frontend/tests/site/home-gallery-screens.test.ts` "DES-HOM-1 DES-GAL-1 DES-SCR-1 DES-MOT-1: own pictures and empty galleries at ten screen/motion cases" samples the full eight-slide cycle every 200ms, requires visible loaded images through every handover, checks all reduced-motion slides by Next picture, and verifies a usable no-script first frame.

## One Picture First

### DES-OLD-1

Status: Superseded by [DES-ONE-3](#des-one-3) — Classic itself is removed, not only its old picture-first look.

## Header

### DES-HDR-1

**The site's logo heads every page, and no page title outgrows it.**
When a site has a logo (Branding), every Picture First header, Home included, MUST show the logo
in place of the written name, at one height per screen, linked to Home, with the logo's alt text
or else the site name; the logo MUST be served like the site's other pictures. The site is always light, on every
device, even one set to dark mode. Without a logo the header shows the written name as before. On every
screen a page title MUST NOT be larger than the logo. The footer shows the written name unless the
site's footer settings turn the name off.
Where the page links do not fit in the header (an upright phone), Menu MUST open the list of
pages below the header, without script.

*Why:* the operator wants Mary's own logo on every page, the page titles were larger than her
name, and her site should look the same on a phone in dark mode as on a laptop.

Status: Current · Implemented by: `frontend/src/site/parts/header/index.ts` `headerBrand`, `sharedHeader`, `homeHeader`; `frontend/src/site/parts/header/styles.ts` `shortHeader`, `shortHomeHeader`; `frontend/src/site/parts/header/settings.ts` `applyHeaderStyles`; `frontend/src/site/parts/footer/index.ts` `footerDisplay`, `sharedFooter` · Verified by: `frontend/tests/site/parts/header-menu.test.mjs` (compact measured header with name or logo); `frontend/tests/site/style/header.test.ts` "DES-HDR-1: the logo replaces the name in every header, served like other pictures", "DES-HDR-1: without a logo the header still shows the written name", "DES-HDR-1: the footer hides the written name when its settings say so", "DES-HDR-1: page titles are never larger than the logo on any screen"; `frontend/tests/site/content-reading-screens.test.ts` "DES-CNT-1 DES-CNT-2 DES-SID-1 DES-HDR-1: split content at five screens, both motion settings and without JavaScript" (including logo and written-name headers at 844x390). The title-versus-logo unit test now interprets compound max-height conditions and independently checks tall sideways headers remain unchanged. All named tests executed and passed. CMS contact pages now share story drawing; the moved-contact browser matrix in `frontend/tests/site/content-reading-screens.test.ts` retains the title/logo and short-header checks. Its title-off Contact and DES-ORD-1 interleaved content/contact cases preserve those checks, including clipped accessible headings without an empty title band. `frontend/tests/site/mary-fingerprint.test.mjs` checks the complete documents.

## About and Contact

### DES-SUB-1

**A page with pages under it is headed by a row of links to them.**
When a published story or contact page has published pages under it in the menu (Mary's About
has Background and study and Selected press), that page and each page under it MUST be headed by
one row of links in the display face: the parent first, then each page under it in menu order,
with the page being viewed marked as current. The row takes the place of the visible page title,
so no page shows its name twice; the title stays for screen readers. On a page under another, the parent's link in the header and in Menu MUST be
marked as current. Pages under another do not appear in the header or Menu themselves unless
their parent's dropdown switch is on (DES-MNU-2). A page
with nothing under it shows no row.

*Why:* the operator split Mary's About into About, Background and study, and Selected press;
visitors need to move between them, the stopgap "Read the press" link at the end of About goes
once this row exists (a data step the operator runs), and "About" above "ABOUT" read as the
same word twice.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/parts/menu/index.ts` `ContentNavigation`, `renderContentNavigation`, `relatedPages`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact`; `frontend/src/site/parts/header/index.ts` `sharedHeader`; `frontend/src/site/parts/menu/styles.ts` `contentMenu`, `contentMenuLinks`; `frontend/src/site/style/Content.css.ts` `contentStyles` (unchanged navigation around ordered groups); `frontend/src/site/parts/menu/header-menu.ts` `headerMenu`, `renderMenu` · Verified by: `frontend/tests/site/parts/header-menu.test.mjs` (identical related row on/off and current parent for a child at another path); `frontend/tests/site/read/picture-order.test.ts` (complete original/split About and Selected press); `frontend/tests/site/content-reading.test.ts` (parent/child ordering/current state, row-headed hidden title, menu/publication filtering, ID ties, childless/Contact omission, unchanged top-level navigation, escaping and href context); independent acceptance navigation checks. Executed and passed. Tests clone and split cms-live.json; fixtures and live data, including stopgap CTAs, are unchanged. CMS contact navigation is now drawn by renderContentStory; renderContentContact retains the public renderer contract. `frontend/tests/site/read/contact-sections.test.ts` verifies page identity is not replaced by contact headings. `frontend/tests/site/page-title.test.ts` "DES-TTL-1 DES-SUB-1: related navigation and populated introductions survive title-off" verifies that the optional title setting retains the related row and existing true/absent title hiding. Additive diagnostic evidence: `frontend/tests/site/content-reading.test.ts` and `frontend/tests/site/read/picture-order.test.ts` were rerun after the routing failure extension. `frontend/tests/site/mary-fingerprint.test.mjs` checks the complete Mary documents; the existing content-reading and picture-order tests retain parent/child navigation, labels, current state and saved order. The new write projection is not applied by renderSitePage.

### DES-CNT-1

**About and Contact never scroll through an empty screen.**
On Mary's About and Contact pages, at every tested screen size, with and without reduced motion,
every scroll position from top to bottom (sampled at most a tenth of a screen apart) MUST show
some of the page's own words or pictures, other than the header and footer, at least half
visible. Each picture scene MUST take no more than one and a half screens of scrolling. Pictures
on About and Contact MUST NOT fade in or out while scrolling; they stay fully shown. Without
script, every picture and all words still show.

*Why:* the operator found About and Contact "discombobulated": each picture scene took about two
screens of scrolling, which on a sideways phone meant swiping through blank screens. Later the
operator asked for the pictures on these two pages to stop fading in and out.

Status: Current · Implemented by: `frontend/src/site/style/Content.css.ts` `contentStyles`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact` (public API); `frontend/src/site/page-kinds/content/text.ts` `renderTextSections` (ordered CMS contacts and interleaved picture/text groups) · Verified by: `frontend/tests/site/content-reading-screens.test.ts` "DES-CNT-1 DES-CNT-2 DES-SID-1 DES-HDR-1: split content at five screens, both motion settings and without JavaScript" (executed and passed: local HTTP images, every endpoint and <=10%-viewport steps, bounded animation frames, real text/image intersections and ancestor opacity, scene heights <=1.5 viewports, no overflow, no-script reachability); `frontend/tests/site/motion/scroll.test.ts` (content pictures fully opaque, content words keep the opacity floor; unchanged driver values). Independent acceptance repeated phone-turned/laptop motion and no-script checks and passed. Tracks use 125svh minimum, 100svh on short sideways screens; arbitrary longer imported prose grows naturally without a height cap or clipping. Ordered CMS contact sections use normal-flow, fully opaque photos in renderTextSections; renderContentContact remains the public legacy renderer, not the CMS route. The same browser test now moves Mary's contact after text and checks every photo has effective opacity 1. It also repeats dense-scroll and no-script checks for title-off Contact, with an accessible clipped first h1 and no empty title band. Both DES-ORD-1 interleaved templates now pass the same dense-scroll, opaque-picture and no-script checks.

### DES-CNT-2

**Text on About, Contact and Selected press reads as set out, not as a wall.**
On story and contact pages, every text-section heading, list question (Mary's CV headings such as
"Solo exhibitions") and link-list title MUST be set in the display face at least 1.3 times the
body text size, with clear space above it. Each paragraph of a list answer MUST be its own item, with no more than one line of body text
between one item and the next.
A paragraph that begins with a year or a year range ("2011", "2012 - 2023") MUST show that year in
its own column, the years aligned under one another, with the rest of the line beside it. Text
lines MUST NOT run wider than 40rem. Link lists (Selected press, "See the work") MUST show as
links without bullets, each at least 44px tall and visibly a link; the links and their targets
are unchanged. A text-section heading that is the same as the page title, ignoring case, MUST NOT
be shown a second time.

*Why:* the CV and press lists were many screens of same-size text in which the headings barely
stood out, and "See the work" looked like a plain bullet list.

Status: Current · Implemented by: `frontend/src/site/page-kinds/content/text.ts` `bodyHtml`, `renderTextSections`; `frontend/src/site/style/Content.css.ts` `contentStyles`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory` (ordered text groups use unchanged reading CSS) · Verified by: `frontend/tests/site/content-reading.test.ts` (single/ranged year columns, exact escaped prose including separators, separate paragraphs, validated repeated-heading suppression, ordered press hrefs/labels); `frontend/tests/site/content-reading-screens.test.ts` (display headings >=1.3 body size, spacing, CV entries at most one body line apart, aligned fixed-width year columns, <=40rem prose, unbulleted underlined >=44px link rows at five screens and both motion settings); `frontend/tests/site/page-kinds/content.test.ts`; `frontend/tests/site/page-kinds/content-flexible.test.ts`; `frontend/tests/site/read/contact-sections.test.ts`. The moved-contact browser matrix also checks contact headings, prose and all links, including title-off Contact; legacy public-renderer assertions remain. Both DES-ORD-1 interleaved templates pass the same typography checks, plus visual word-order/no-overlap assertions. All named tests executed and passed.

### DES-CNT-3

Status: Superseded by [DES-CRD-3](#des-crd-3) — the choice moved to each story section

### DES-SID-1

**A sideways phone gets a header and scenes sized for a short screen.**
On a sideways screen no taller than 500px (the tested phone turned, 844 by 390), the header MUST
take no more than 18% of the screen height, with the logo, or else the written name, sized to
fit; its page links MUST be at least 13px text with at least 44px to tap. DES-HDR-1 still holds:
no page title larger than the logo. In each picture scene the picture and its words MUST both fit
fully on the screen at once, with body text no smaller than 15px. Taller sideways screens (tablet
turned, laptop) keep their header.

*Why:* on Mary's site turned sideways, the header took about a quarter of the 390px screen, the
page links were tiny, and pictures and words were squeezed into what was left.

Status: Current · Implemented by: `frontend/src/site/parts/header/styles.ts` `shortHeader`, `shortHomeHeader`; `frontend/src/site/style/Content.css.ts` `contentStyles`; `frontend/src/site/screens/resolve-screen-media.ts` `resolveScreenMedia` (unchanged short-screen CSS also serves interleaved stories) · Verified by: `frontend/tests/site/content-reading-screens.test.ts` (844x390 headers <=70.2px with logo and written name, >=13px/44px page links, >=15px body, each image and its words fully inside the viewport together); `frontend/tests/site/style/header.test.ts` (compound short rule does not change tall sideways logo/title sizing); `frontend/tests/site/screens/resolve-screen-media.test.ts`; `frontend/tests/site/screens/stylesheet-check.test.ts`; independent acceptance short-screen checks. The browser test now additionally checks ordered contact link targets, photo/details arrangement and fully opaque photos, retaining About and Selected press regressions, and repeats these checks for title-off Contact and both DES-ORD-1 interleaved templates. All named tests executed and passed.

## Contact section

### DES-CON-1

**A content page can hold a contact section, with every field optional.**
A content page MAY hold a contact section, anywhere among its other sections. Its fields are a
heading, text, a picture with its alt text, a name, a phone number, an email address, an address,
opening hours (or words such as "by appointment"), any number of social links (each a label and
a link), and a button (a label and a link). Every field,
the heading included, MAY be left empty, and a section with every field empty MUST save like any
other, with no warning. The backend MUST check each field's kind on every save (an email address
is an email address, a link is a safe link) and MUST refuse fields it does not know. The admin
MUST offer a form with each of these fields, and the section is saved with the page's other
sections, with no new database columns.

*Why:* Mary's Contact page lost its intended drawing when the operator moved one of its blocks; the
operator wants one simple contact section that can hold everything a contact page needs and sit
wherever it is put.

Status: Current · Implemented by: backend/app/cms/slot_layouts/templates/next_step/contact_visit.py (CONTACT_VISIT, optional slots and generated-form metadata); backend/app/schemas/page_content/slot_section.py (SlotSection.compile_layout, strict contact-only unknown-field and mailto/tel validation); backend/app/cms/slot_layouts/values.py (check_values, unchanged shared nested kind and safe-link validation); `frontend/src/site/read/sections.ts` `mapSections` (optional contacts retained in every saved position) · Spans: `backend/app/cms/slot_layouts`, `backend/app/schemas/page_content` · Verified by: backend/tests/schemas/page_content/test_contact_visit.py (temporary-database create/update/read, optional slot kinds and admin metadata, malformed/unknown/unsafe rejection, saved values and variant round trips with synthetic stored section content); `frontend/tests/site/read/contact-sections.test.ts` (empty, populated and malformed nested values); `frontend/tests/site/read/picture-order.test.ts` (contact photos excluded from shared counts). Executed and passed; no new columns or contact form code. Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies saved section context on nested contact link failures, including absent IDs without fabrication. `frontend/tests/site/read/contact-sections.test.ts` retains every optional-field, unknown-field and security check. No backend validation, persistence or editor field requirement changed. DES-ALL-3 editor evidence: `frontend/tests/admin/pages/admin/draws-editor.test.mjs` exercises recursively filtered controls, and backend/tests/services/cms_pages/test_draw_policy.py checks optional empty contacts and nested link/photo refusals at the raw write boundary. Existing schema/security tests remain in force; mapSections consumes only the compatibility table and the contact-sections tests retain all optional drawing behavior.

### DES-CON-2

**The contact section draws what is filled in, wherever it is, on all five screens.**
On a Picture First site, a contact section MUST be drawn on all five screens (DES-SCR-1) in its
place among the page's other sections, whatever comes before or after it, showing only the fields
that are filled in; an empty section MUST draw nothing. The phone number MUST open a call when
tapped and the email address MUST open mail. Social links and the button MUST be links at least
44px tall. The picture MUST carry its alt text and MUST NOT fade while scrolling (DES-CNT-1). The
page keeps its own title, description and address for search engines.

*Why:* the five-screen look is the reason Picture First exists; a contact section that only works
in one position or with every field filled in is what broke Mary's Contact page.

Status: Current · Implemented by: `frontend/src/site/read/sections.ts` `mapSections`; `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/content/index.ts` `ContactSection`; `frontend/src/site/page-kinds/content/text.ts` `renderTextSections`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/style/Content.css.ts` `contentStyles` (unchanged contact presentation inside ordered story groups) · Verified by: `frontend/tests/site/read/picture-order.test.ts`; `frontend/tests/site/read/contact-sections.test.ts` (moved Mary, content/contact pages, ordered/repeated/empty/phone-only/full contacts, photo alt, escaping, nested security, callbacks and unchanged page metadata); `frontend/tests/site/content-reading-screens.test.ts` (real Chromium, all five exact sizes, both motion settings, <=10% scroll samples, no overflow, opaque photos, readable headings/prose/links, 44px contact links, wide/upright arrangement, short header and scene fit, no-script reachability, About and Selected press regressions). Executed and passed; Astro check reports zero errors and Astro build completes. `frontend/tests/site/page-title.test.ts` verifies DES-TTL-1 preserves section markup, contact headings and page metadata; the content-reading browser test additionally covers title-off Contact at all ten screen/motion cases. Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies nested contact reasons through the unchanged mapper and routing decisions; `frontend/tests/site/read/contact-sections.test.ts` and `frontend/tests/site/page-title.test.ts` retain ordered optional contacts, callback behavior, page identity and title compatibility. DES-ALL-3 compatibility evidence: `frontend/tests/site/mary-fingerprint.test.mjs` checks the complete Mary Contact document; existing contact-sections, picture-order and page-title tests retain ordered optional contacts, page identity and title behavior. Only the section/router policy tables were extracted, not contact drawing dependencies.

### DES-CON-3

**The map loads only when asked for.**
A contact section MAY choose whether to show a map of the address.
When a contact section has an address and its map is turned on, it MUST show a small map
picture of the address with an "Open in Maps" link; a live map MUST load only after the visitor
taps it, so the page makes no request to a map service before then. With no address, no map is
shown.

*Why:* the operator wants a map, and a live map on every visit would slow the page on phones.

Status: Planned

## Picture First everywhere

### DES-ORD-1

**Pictures and text may come in any order.**
A content or contact page of a Picture First site MAY hold its picture sections and its text
sections in any order: text before, between or after the pictures, drawn in that order on all
five screens (DES-SCR-1). It MAY hold at most four picture sections; the admin MUST NOT let a
fifth be added, and the backend MUST refuse to save one with a message saying so, so a page never
fails to draw because of either. A picture section MAY stand on its own, with no heading and
no words; a picture section with a heading MUST still have words.

*Why:* a moved site keeps its pages as they were, and changing the order must not prevent drawing.
Four pictures is plenty for a content page, but the limit must be kept where the
page is edited, not discovered by visitors.

A picture section is each part mapped to story.sections, including every picture_scenes part
and every feature_split section with a photo. Contact photos
count zero. Existing over-limit pages remain editable when the saved count does not increase;
new excess is refused before mutation with the plain message "A page can have at most four
picture sections; this page has N." This limit applies to story pages on every site, regardless of stored design.
The editor reuses the single feature-level site configuration load, disables picture choices and
scene additions at capacity, and guards whole-page changes including photo and layout edits.
Natural-order output remains byte-identical; order is supplied only when text precedes a picture.

Status: Current · Implemented by: backend/app/services/cms_pages/_picture_sections.py (count_picture_sections); backend/app/services/cms_pages/_picture_limit.py (check_picture_limit_db); backend/app/services/cms_pages/commands.py (build_page_row_db, create_admin_page_db, update_admin_page_db); `frontend/src/site/read/sections.ts` `mapSections`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; frontend/src/admin/pages/sections/core/pictureSections.ts (countPictureSections, pictureChoice); frontend/src/admin/pages/sections/admin/editor/pictureLimit.ts (refreshPictureLimit, pictureIncreaseAllowed); frontend/src/admin/pages/sections/admin/editor/init.ts (sync and guarded additions); frontend/src/admin/pages/sections/admin/editor/picker.ts; frontend/src/admin/pages/sections/admin/editor/slot.ts; frontend/src/admin/pages/sections/admin/PageSectionsEditor.astro; frontend/src/admin/pages/admin/components/edit-page/EditPage.astro (existing single settings load); frontend/src/admin/pages/admin/components/edit-page/PageContentSection.astro (existing eligibility handoff) · Spans: `frontend/src/admin/pages`, `backend/app/services/cms_pages` · Verified by: `frontend/tests/site/read/picture-order.test.ts` (both templates and mapper branches, shared examples, four/five limits and natural order); `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts` (actual compiled EditPage in Chromium, filtered choices, scene capacity, guards, removal/undo, contact-photo exclusion and legacy editing); `frontend/tests/site/content-reading-screens.test.ts` (both interleaved templates in the exact five-size/two-motion matrix, local images, dense-scroll visibility, no overlap/overflow, opacity and no-script reachability); backend/tests/services/cms_pages/test_picture_sections.py (shared examples, temporary-database API and service boundaries, atomic refusal, effective updates, repair exception and tenant isolation). Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies fifth-picture and scene-overflow metadata without relaxing the four-picture guard. `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts` was rerun with an offline public-data backend for the new Picture First-only diagnostics; its real controls, guarded edits, undo and legacy saved-value assertions remain intact. `frontend/tests/site/mary-fingerprint.test.mjs` checks the complete visitor and export bytes. DES-ALL-3 integration evidence: `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts` checks capacity, guarded operations, undo and the absence of Show all regardless of the stored design. backend/tests/services/cms_pages/test_picture_sections.py seeds legacy Home/media, retaining its original counting and template-change assertions. The new recursive controls run through the same whole-page picture guard.

### DES-ALL-1

**Visitors get the last good Picture First drawing.**
Every published page and picture page MUST be drawn in Picture First. Each time a page is drawn successfully, a copy of it MUST be kept in the
database, one per site and address, so it survives deploys and is in the nightly backup. When a
page cannot be drawn, visitors MUST get its kept copy; a page with no kept copy is not found.

*Why:* moving one block on Mary's Contact page once changed its look. A drawing failure must not change the design.

This item covers ordinary public visitors, including site members; it excludes demo gates,
admin previews, prerender/export builds and the admin from visitor copy access. Demo and
Preview requests draw with Picture First; on failure they return not-found without using a
copy. The portable failure result does not authorize another drawing. Snapshot exports
instead fail closed under DES-ALL-4: every required published address must draw, never use a
copy; genuinely missing addresses get Picture First 404.
Successful visitor HTML is stored before member-bar insertion, asynchronously with bounded
network waits. Copies live in the existing database/backup, not a filesystem or process cache.
Identical hashes cause no rewrite; the process cache only deduplicates successful saves.
Writes are serialized per site/address, coalescing waiting draws to the latest HTML, so
reverse network completion cannot leave an older copy behind a successful-hash cache entry.
The internal page-list projection returns published pages plus only a boolean indicating an
unpublished requested address. The server adapter turns that boolean into a content-free
unpublished marker; no unpublished ID, title, navigation, timestamps or content is returned.
Public page-list semantics remain unchanged. This boundary uses the same host/path
guards as copies and is not accessed by demo, preview or export callers.
Known unpublished/deleted/missing addresses never resurrect a stale copy; inability to load
pages/media is a failure, not proof of deletion. Copy responses are 200 HTML with
X-Picture-First-Copy set to drawn_at. A missing/unreadable copy gets the portable Picture First
404; if its drawing fails too, a minimal plain HTML 404 is the last resort. The internal host-scoped HTTP boundary is outside /api and accepts no browser/admin
credentials; unknown/unserved hosts are rejected before permissive public host resolution.

Status: Current · Implemented by: backend/app/models/picture_first_page_copy.py (PictureFirstPageCopy); backend/app/models/__init__.py (model registration); backend/app/db/migrations/versions/20261212_0018_picture_first_page_copies.py (upgrade, downgrade; SQLite copy-only delete trigger preserves cascade on existing connections); backend/app/services/picture_first_copies.py (save_copy, read_copy); backend/app/schemas/picture_first_copies.py (CopyPath, CopyWrite, CopyRead, PictureFirstPagesRead, check_site_path, check_html); backend/app/api/endpoints/internal/picture_first_copies.py (copy_site, put_copy, get_copy, get_pages); backend/app/main.py (app.include_router); frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/pages/public/pictureFirstCopies.ts (pictureFirstCopies, serialized writes); frontend/src/admin/pages/public/api.ts (getCmsPages, ordinary SSR projection selection); frontend/src/admin/pages/public/pictureFirstPages.ts (pictureFirstPages, bounded host-only page projection); `frontend/src/site/page-kinds/not-found.ts` `renderNotFound`; frontend/src/pages/index.astro, frontend/src/pages/[...path].astro, frontend/src/pages/[collection]/[category]/index.astro and frontend/src/pages/[collection]/[category]/[slug].astro (terminal Picture First routes) · Spans: `backend/app`, `backend/app/models`, `backend/app/db/migrations`, `backend/app/services`, `backend/app/schemas`, `backend/app/api`, `frontend/src/admin/pages/public`, `frontend/src/admin/pages/core`, `frontend/src/admin/media/public`, `frontend/src/admin/footer/public`, `frontend/src/admin/site-settings/core`, `frontend/src/lib`, `frontend/src/pages` · Verified by: backend/tests/db/migrations/test_picture_first_page_copies.py (disposable upgrade/downgrade/re-upgrade); backend/tests/models/test_picture_first_page_copy.py (unique key and cascade); backend/tests/services/test_picture_first_copies.py (digest, non-rewrite audit, replacement, restarted session, concurrent upserts and tenant isolation); backend/tests/api/endpoints/internal/test_picture_first_copies.py (both endpoints, registered/forwarded hosts, strict refusals and no /api routes); backend/tests/api/endpoints/internal/test_picture_first_pages.py (real public-list omission, redacted unpublished precedence, tenant isolation and internal guards); `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs` (actual page API loader, colliding picture/stale-copy refusal, exemptions and adversarial save ordering); `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` (fake backend, nonblocking saves and retry, failure recovery, known absence and exclusions); `frontend/tests/admin/pages/public/pictureFirst.test.ts` (four terminal routes and fail-closed context matrix); `frontend/tests/site/page-kinds/not-found-screens.test.mjs` (real Chromium, five exact screens and both motion settings); `frontend/tests/site/page-kinds/not-found.test.ts` (escaping, prefixes, logo/footer settings and immutable/empty inputs); `frontend/tests/site/package.test.ts` (portable imports); Astro check and build. Additive diagnostic evidence: `frontend/tests/admin/pages/public/pictureFirst-reasons.test.mjs` proves a single sanitized structured failure line and byte-identical kept HTML/status/date header through the real mapper and public adapter, with no diagnostic writes. `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` and `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs` retain all absence precedence, member bar, save ordering/deduplication, retry/timeout and exempt-consumer assertions; their stubbed classic result now includes the original error, matching the additive portable contract. No public diagnostic fetch was added. DES-ALL-4 evidence: `frontend/tests/admin/publish/picture-first.test.mjs` verifies real snapshot drawing/failure/absence and no CMS/copy/admin access; `frontend/tests/admin/pages/public/pictureFirst.test.ts` and `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` now require structured export failures while retaining preview/demo and all ordinary-live assertions. The shared export helper is `frontend/src/admin/publish/pictureFirst.ts` `drawPictureFirstExport`; additional Spans: `frontend/src/admin/publish`. The rejected-footer regression in `frontend/tests/admin/publish/picture-first.test.mjs` compares complete live and preview documents with successful default-footer loads: their behavior is unchanged, while visitor exports throw.

### DES-ALL-2

**When a page cannot be drawn, everyone who needs to know is told.**
When a page of a Picture First site cannot be drawn, the log MUST name the site, the page, the
section and the reason. The page's editor in the admin MUST show the same reason in plain words
and the date of the copy visitors are getting (or that they get "not found"), and the admin's
Pages list MUST mark the page until it draws again.

*Why:* a generic failure log does not tell the owner which edit will fix the page.

`MappingError` adds optional pagePath, sectionPosition (the one-based CMS section), saved sectionId and reasonCode. Nested validators keep their technical messages and validation decisions; `renderSitePage` preserves the classic compatibility result and reason while returning the original error. Unknown/programming failures remain separate and receive generic owner wording. The portable formatter uses a supplied admin label, never a technical layout key or saved ID. The public adapter carries metadata into its existing sanitized one-line recovery log, without new requests, copy writes or visitor-output changes.

All published pages receive server-side admin diagnostics. EditPage reuses its existing settings load, supplied slot-layout labels and saved page, loading full public pages/media/footer rather than picker records or thumbnails. A failed draw shows escaped technical details and only the date from an existing copy read through the server-origin, host-forwarded copy boundary; kept HTML is never inserted. Failed copy lookup has no invented date. Drafts are not diagnosed. The Pages screen gates once on settings, reuses its full pages prop, shares rendering dependencies and label loading per request, and draws each published page once; marks are recomputed on the next load. Historical design settings do not affect diagnostics. No diagnostic status is persisted and no diagnostic endpoint or backend persistence is introduced.
DES-ALL-4 reuses the same owner formatter and structured MappingError fields in export issues,
with known local admin labels and no label/network requests; unknown failures have only the
generic owner sentence and their technical message.

Status: Current · Implemented by: `frontend/src/site/read/page-photos.ts` `MappingError`, `pagePhotos`; `frontend/src/site/failure.ts` `ownerFailureMessage`; `frontend/src/site/read/sections.ts` `mapSections`, `sectionsOf`, `mappedLink`; `frontend/src/site/read/home-photos.ts` `homePhotos`; `frontend/src/site/route.ts` `renderSitePage`, `SitePageResult`; frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/pages/public/pictureFirstCopies.ts (copyFailure); frontend/src/admin/pages/admin/ssr/drawing.ts (editorDrawingNotice, pageDrawingFailures, drawingSnapshot); frontend/src/admin/pages/admin/components/edit-page/EditPage.astro; frontend/src/admin/pages/admin/components/create-page/CreatePage.astro; frontend/src/admin/pages/admin/components/create-page/PageListSection.astro · Spans: `frontend/src/admin/pages/public`, `frontend/src/admin/pages/admin` · Verified by: `frontend/tests/site/failure.test.ts` (every formatter code, unknown errors, legacy constructor/messages, structured cloned-Mary failures, nested context, Home/page-level failures and unexpected callback propagation); `frontend/tests/admin/pages/public/pictureFirst-reasons.test.mjs` (real mapper/adapter, cleaned structured fields, single-line logging, unchanged kept response and no writes); `frontend/tests/admin/pages/admin/drawing-notices.test.mjs` (real compiled EditPage/CreatePage/PageListSection in Chromium with fake backend, kept timestamp/no-copy/failed-copy/editor repair, public media rather than thumbnails, generic backend errors, escaped keyboard-accessible details, published-page diagnostics and draft exclusions, list repair, shared loading, exact draw counts, preserved forms/row links/notices/menu, no browser diagnostic I/O or kept HTML/script insertion); `frontend/tests/admin/pages/admin/page-title-editor.test.ts`; `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts`; existing named public copy/recovery and portable compatibility tests. Astro check and frontend build verify the feature boundary. DES-ALL-3 integration evidence: the same EditPage settings result now also gates drawing-aware content controls. `frontend/tests/admin/pages/admin/drawing-notices.test.mjs` retains the notice, load-count and repair assertions; `frontend/tests/site/failure.test.ts` retains original error messages and metadata after extracting compatibility tables. No diagnostic request, notice wording or visitor recovery changed. DES-ALL-4 implementation/evidence: `frontend/src/admin/publish/pictureFirst.ts` `PictureFirstExportError` carries the same metadata and formatter into the checker and build marker; `frontend/tests/admin/publish/picture-first.test.mjs` checks two named Mary failures and exact checker/response issue parity; backend/tests/services/export/test_picture_first_export.py checks validation and ExportRun conversion before log truncation. Additional Spans: `frontend/src/admin/publish`, `backend/app/services/export`. The existing failure.test.ts and pictureFirst-reasons.test.mjs regressions were rerun unchanged. The rejected-footer regression in `frontend/tests/admin/publish/picture-first.test.mjs` verifies the exact generic owner sentence, technicalMessage and build marker without invented section metadata.

### DES-ALL-3

**The admin offers only what Picture First draws.**
On every site, the admin MUST offer, for each kind of page, only the sections and
fields Picture First draws on that page, and the backend MUST refuse any other on save. Home
offers only what Home draws: its own pictures or the Featured ones, and its one link.

*Why:* Mary's Home editor shows a portrait story and a "Get in touch" box that Picture First never
draws, so edits there silently change nothing; preventing such content keeps DES-ALL-1's kept
copies for true accidents.

The shared draws.json describes both unchanged rendering compatibility and strict new-write capabilities. The renderer consumes only the compatibility tables: no projection runs over public input. Home's old collection/portrait sections and first-top-level-link precedence still draw exactly as before. New Home content offers one effective Photos strip (photo, title and label) and one site-path action; Featured needs no section. Content/contact keep supported typed sections and recursively drawn scene/question/contact/link fields, with text-only conditional refusals. Media offers heading, intro, header links, opening view and the title toggle.

The editor reuses the existing settings load, removes Picture First's Show all/custom/older-group escape hatches, filters layout switches and recursive list/image/link controls, and writes editable values back over the saved section, retaining unoffered fields. Unsupported sections remain read-only opaque items with Remove and Undo, not converted or silently discarded. Stored legacy sections retain their serialized values. Transport identity, settings, schema, compiler metadata and image/link addressing remain schema-owned; tolerated default objects and compatibility-only aliases are explicit in the shared description.

The tenant-aware service checks raw submitted values before compilation can strip them, and checks effective/default/template-change content before mutation. Normal schema, security, layout-ownership and picture-limit checks still apply. Stored violations are grandfathered by exact occurrence, identity, type/layout, field and value, not a blanket exemption or count budget. Reordering/removal and edits to drawn parts remain possible; existing populated Home choice occurrences are retained across reorders, including editing Mary's saved CTA action, without allowing another shadowed action or photo source. Whenever submitted Home choices exceed the normal single-choice capacity, every populated occurrence, including the first, must match a saved identity/type/layout/field occurrence; prepending a new choice cannot displace the effective one into a grandfathered shadow. Undrawn values are not automatically repaired in storage. New or reset section pages start empty rather than receiving undrawn starter sections.

Status: Current · Implemented by: `frontend/src/site/draws.ts` `pictureFirstDraws`, `sectionDraws`, `projectDrawn`, `projectSection`, `projectMedia`; `frontend/src/site/read/sections.ts` `mapSections`; `frontend/src/site/route.ts` `renderSitePage`; frontend/src/admin/pages/admin/components/edit-page/EditPage.astro and PageContentSection.astro (single flag handoff); frontend/src/admin/pages/sections/admin/PageSectionsEditor.astro and editor/init.ts, cards.ts, picker.ts, slot.ts, slotLink.ts, read.ts, drawPolicy.ts (recursive controls, opaque legacy items, serialization and Home capacity); frontend/src/admin/pages/templates/media/admin/templateEditor.astro, pageHeaderEditor.astro and json/readImageJson.ts (media projection); backend/app/cms/picture_first_draws.py (DRAWS, byte-mirrored package resource); backend/app/services/cms_pages/_draw_policy.py (check_draw_policy_db, default_draw_content_db, _home_choices, _new_home_choices); backend/app/services/cms_pages/commands.py (build_page_row_db, create_admin_page_db, update_admin_page_db) · Spans: `frontend/src/admin/pages`, `backend/app/cms`, `backend/app/services/cms_pages` · Verified by: `frontend/tests/site/draws.test.ts` (exact JSON parity, projection/compatibility separation, immutable input on every successful Mary page/picture); `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (real offline Astro/Chromium editors and actual action payloads for all templates, filtered pickers, operator restrictions, recursive controls, allowed edits and legacy removal/undo); backend/tests/services/cms_pages/test_draw_policy.py (direct build/create/update and temporary-database HTTP writes, raw nested refusals, defaults, atomicity, grandfathering, template and tenant isolation and security; test_home_prepend_cannot_reserve_new_choices checks repeated CTA/strip prepends through direct services and HTTP with atomic refusal, and test_saved_home_choices_reorder_remove_but_not_exchange retains reordering/removal/editing while rejecting identity exchanges); `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts`; `frontend/tests/admin/pages/admin/page-title-editor.test.ts`; `frontend/tests/admin/pages/admin/drawing-notices.test.mjs`; `frontend/tests/site/package.test.ts`; existing complete-document compatibility and mapping tests; Astro check and frontend build. `frontend/tests/site/mary-fingerprint.test.mjs` checks complete Mary output.

### DES-ALL-4

**Every export is entirely Picture First.**
The visitor export of every site MUST draw every page and picture page in Picture First,
as on the live site, and work as plain files without the CMS. If any page cannot be drawn, the
export MUST stop, deliver nothing, and name each page and the reason (DES-ALL-2); it never falls
back to a different drawing or a kept copy.

*Why:* the export is how a customer takes their site with them if they leave FaberMax; what they
take must be the site they had, complete and current.

The Node CLI checks each unique published page and eligible picture before Astro, using the
same normalized snapshot, renderer, head, footer and base-path context as the export response.
A broken picture is still required even when translation omits it; CMS page reservations win
collisions. Drafts and non-picture assets are not required drawing routes. Malformed snapshots,
checker protocol errors and timeouts fail closed. Every drawing issue names the raw site path,
uses the DES-ALL-2 owner sentence, and preserves technicalMessage and available sectionPosition,
sectionId and reasonCode. No section metadata or label is invented.
The visitor-export response also rejects failed footer loads instead of drawing with default
footer settings; ordinary-live and preview footer recovery is unchanged.

Astro's safety net throws a single-line PICTURE_FIRST_EXPORT_ISSUE JSON marker. The builder
validates it before truncating logs, records structured ExportRun errors and removes this run's
partial dist/repo/source staging on failure. Successful exports stage an actual Picture First
404 route, preserving the built 404.html through repository shaping and retaining explicit old
address redirects. The same checker, grid enumeration and 404 staging apply to local demos
and snapshots carrying any historical design value. Media discovery/copy and publish targets are unchanged.

Status: Current · Implemented by: `frontend/src/site/failure.ts` `ownerFailureMessage`; frontend/src/admin/publish/pictureFirst.ts (drawPictureFirstExport, requiredPictureFirstPaths, PictureFirstExportError, exportNotFound); frontend/src/admin/publish/checkPictureFirst.mjs (bounded CLI); frontend/src/admin/publish/data.ts and routes.ts (existing normalized snapshot and route enumeration); frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); backend/app/services/export/picture_first.py (check_picture_first, validate_picture_first_issue, issues_from_build_output); backend/app/services/export/builder.py (build_static_astro_export, create_static_build_placeholder_db, prepare_static_export_src, staged 404 route); backend/app/services/export/repo.py (shape_static_export_repo) · Spans: `frontend/src/admin/publish`, `frontend/src/admin/pages/public`, `frontend/src/pages`, `backend/app/services/export` · Verified by: `frontend/tests/admin/publish/picture-first.test.mjs` (actual CLI, every named failure, bad picture dimensions, draft/collision exclusions, strict legacy and demo snapshots, shared response errors and missing-address 404 without CMS/copies/admin); backend/tests/services/export/test_picture_first_export.py (real checker-to-ExportRun, two failures before Astro/shaping, structured build errors, malformed protocol/process failures, cleanup, real Astro /folio build, final 404 and media, complete legacy and local-demo publish-ready document comparisons); `frontend/tests/admin/publish/static-browser.test.mjs` (invoked by the real backend build test: static-only Chromium pages, links/images/canonical metadata and five-screen/two-motion 404); `frontend/tests/admin/pages/public/pictureFirst.test.ts`, `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs`, `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs`, `frontend/tests/admin/pages/public/pictureFirst-reasons.test.mjs`, `frontend/tests/admin/pages/public/pictureFirst-admin-bar.test.ts` (retained live/preview/demo behavior); `frontend/tests/site/page-kinds/not-found-screens.test.mjs` and package.test.ts (unchanged portable behavior); Astro check (0 errors). Inputs are deep clones of immutable Mary cms-live.json with local fixture images; no existing drawing goldens were recaptured.

### DES-TPL-6

**Pages use three templates: home, media and content.**
Every page MUST use the home, media or content template. Each existing contact page MUST become a
content page whose contact block, contact details and other sections become one contact section
(DES-CON-1) and its other sections, in the same order, losing nothing; Mary's Contact page
included. The admin MUST no longer offer the contact template.

*Why:* the operator wants content pages to do the heavy lifting for every site, and one fewer
template means one fewer set of special rules to break.

When built, the same run updates the rules this changes, so none goes stale:
[DES-MAP-1](#des-map-1) drops "a contact page becomes the contact page"; [DES-MAP-2](#des-map-2) covers content pages only, its contact
details moving into [DES-CON-1](#des-con-1); [DES-TPL-1](#des-tpl-1), [DES-TPL-3](#des-tpl-3),
[DES-SUB-1](#des-sub-1) and [DES-CNT-2](#des-cnt-2) say "content page" instead of "story or
contact page".

Status: Planned

## Page title

### DES-TTL-1

**Each page chooses whether its title shows on the page.**
Every content, contact and gallery page of a Picture First site MUST have a "Show the title on
the page" setting, on unless turned off, saved with the page and set in the admin page editor; the
admin MUST offer it regardless of the stored design. Home (which shows no title) and each picture's
own page (which has no page of its own in the editor) are not covered. When it is off, the page's title MUST NOT be shown on the page on any of the
five screens, and the page's own sections start right under the site header; the title MUST stay
in the menu, the browser tab and the search-engine title, and MUST stay on the page as its main
heading for screen readers, hidden from sight as DES-SUB-1 hides it. The page's title stays
required, regardless of the site's stored design.

*Why:* on Mary's Contact page the big "Contact" title repeats what the visitor just tapped; the
operator wants to choose this page by page, since another site may want the title shown.

The setting uses the existing JSON key show_page_header. Content/contact accept only booleans,
with a missing key defaulted on save and on both admin/public reads without validating or
rewriting legacy content. Gallery storage and the existing header visibility field are retained.
The same labelled control is available for all stored design values. Section editor
sync and action normalization preserve supplied booleans without adding the field to Home.
False-only CSS clips the first h1 and removes an otherwise empty title band; populated
introductions and meaningful related navigation remain, including empty galleries (DES-GAL-1).
True/absent documents are byte-identical to the base, including styles and scripts, except for
DES-HOM-1's own-picture mode and DES-GAL-1's empty-gallery presentation. The title choice changes neither addresses nor storage schema.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/content/index.ts` `ContentStoryContent`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/media/index.ts` `MediaIndexContent`, `MediaCategoryContent`, `renderMediaIndex`, `renderMediaCategory`; `frontend/src/site/page-kinds/title.ts` `hiddenTitleStyles`; backend/app/schemas/page_content/content.py (ContentPageContent); backend/app/schemas/page_content/contact.py (ContactPageContent); backend/app/services/cms_pages/_serializers.py (serialize_page_row); backend/app/services/cms_pages/_templates.py (prepare_template_content, prepare_update_fields); frontend/src/admin/pages/admin/components/edit-page/EditPage.astro; frontend/src/admin/pages/admin/components/edit-page/PageContentSection.astro; frontend/src/admin/pages/templates/media/admin/pageHeaderEditor.astro; frontend/src/admin/pages/sections/admin/PageSectionsEditor.astro; frontend/src/admin/pages/sections/admin/editor/init.ts (sync preserves title flags through picture-limit guards); frontend/src/admin/pages/sections/core/normalize.ts (normalizePageSectionsContent); frontend/src/admin/pages/sections/core/types.ts (PageSectionsContent) · Spans: `backend/app/schemas/page_content`, `backend/app/services/cms_pages`, `frontend/src/admin/pages` · Verified by: `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts` (guarded operations preserve the false title flag); backend/tests/schemas/page_content/test_page_title.py (temporary-database defaults, strict rejection, false create/update/admin/public reads, unrelated settings, direct legacy rows and non-mutating legacy reads); `frontend/tests/admin/pages/admin/page-title-editor.test.ts` "DES-TTL-1: real editor events and action normalization preserve the title choice" (real full editor build with the existing settings loader and new Picture First-only public diagnostic I/O faked offline, current, historical, missing and unknown design values, content/contact/media/Home, absent/on/off, section edit/move/add/remove/undo and actual action payload); `frontend/tests/site/page-title.test.ts` (Mary Contact, exact true/absent equality, preserved metadata/menu/sections, related navigation, introductions, both galleries and excluded Home/pictures); `frontend/tests/site/page-title-screens.test.ts` (both galleries, five screens and both motion settings, accessible clipped first heading, no title band or sideways overflow); `frontend/tests/site/content-reading-screens.test.ts` (title-off Contact at all ten screen/motion cases, retaining About, moved contact, typography, short-header, opacity, dense-scroll and no-script assertions); `frontend/tests/site/mary-fingerprint.test.mjs` (complete Mary drawing). Executed offline with bounded browser/process timeouts and required Chromium; fixtures cloned with structuredClone, never edited. `frontend/tests/site/home-gallery.test.ts` "DES-GAL-1 DES-TTL-1: empty introductions, ordered name-only covers, all-empty and invalid references" retains the hidden main heading and populated intro on empty galleries. Additive diagnostic evidence: `frontend/tests/admin/pages/admin/drawing-notices.test.mjs` verifies the notice above the unchanged form, including successful and repaired editors regardless of stored design. The existing `page-title-editor.test.ts` and `picture-limit-editor.test.ts` now fake legitimate Picture First-only public-data/copy reads and were rerun with all title and editing assertions retained. DES-ALL-3 integration evidence: `frontend/tests/admin/pages/admin/page-title-editor.test.ts` and `frontend/tests/admin/pages/admin/picture-limit-editor.test.ts` retain title state through real forms, actions, guarded edits and undo. Gallery media has a single title and header editor; undrawn values pass through saves.

## Moved sites

### DES-HOM-1

**Home can show its own pictures.**
Home MAY hold its own pictures, in order, up to twelve, instead of the pictures marked Featured;
Picture First MUST draw them on all five screens (DES-SCR-1) as it draws the Featured pictures
today, with a picture that has no title shown without one. Each picture MUST carry alt text.
A Home without its own pictures shows the Featured pictures as before (DES-CMS-2).

*Why:* Mary's Squarespace home is a slideshow of 8 pictures, most without titles, that are not
in any gallery; Home today shows at most six gallery pictures, each with a title.

The first slot_section.gallery_strip with a nonempty Photos list supplies all slides in saved
order, without sorting, concatenation or deduplication. Each entry requires an explicit nonblank
photo path and alt, matched public media and positive integer dimensions. Invalid entries or
more than twelve produce a section/picture MappingError through the portable kind: classic
compatibility result, not a Featured fallback. Ordinary visitors recover with a kept copy or
the Picture First not-found page under DES-ALL-1. Preview failures get not-found, not a copy;
all snapshot exports fail closed without substitute documents under DES-ALL-4. Empty strips do not select own-picture mode. Only populated item title
and label are passed, independently: absent fields draw no element or reserved space. No media
title, gallery, caption, per-item link or site-name substitution is made. Photos remain outside
the gallery library and have no individual piece pages. Image/href callbacks and immutable
inputs remain supported; ordinary Home section compatibility is otherwise unchanged.

Status: Current · Implemented by: frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse, visitor recovery); `frontend/src/site/read/home-photos.ts` `homePhotos`; `frontend/src/site/page-kinds/home/own.ts` `OwnHomeSlide`, `renderOwnHome`; `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/motion/own-clock.ts` `ownHomeSample`, `ownClockScript`; `frontend/src/site/route.ts` `renderSitePage` · Spans: `frontend/src/admin/pages/public` · Verified by: `frontend/tests/admin/pages/public/pictureFirst-copies.test.mjs` (portable failure result becomes copy/404 for ordinary visitors); `frontend/tests/admin/pages/public/pictureFirst-regressions.test.mjs` (shared adapter address-boundary and serialized persistence regressions; portable Home mapping unchanged); `frontend/tests/site/home-gallery.test.ts` "DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos", "DES-HOM-1: selected broken photos fail explicitly rather than falling back to Featured"; `frontend/tests/site/home-gallery-screens.test.ts` "DES-HOM-1 DES-GAL-1 DES-SCR-1 DES-MOT-1: own pictures and empty galleries at ten screen/motion cases" (real Chromium, local immutable images, ordered slides, correct alt/dimensions, no blank headings or picture handovers, reduced Next control and no-script first frame). Additive diagnostic evidence: `frontend/tests/site/failure.test.ts` verifies Home section positions/IDs and explicit overflow, missing-photo and no-picture reasons, without prescribing a four-story-picture limit for Home. `frontend/tests/site/home-gallery.test.ts` retains first-strip selection, the twelve-photo limit and complete Featured compatibility documents. Public adapter recovery regressions and structured logging tests were rerun without changing visitor behavior. DES-ALL-3 compatibility evidence: `frontend/tests/site/mary-fingerprint.test.mjs` checks complete Mary Home bytes; existing home-gallery tests retain first-nonempty-strip/link precedence, Featured behavior and all photo limits. The shared description separates Home's new-write slots from its legacy layouts; no public input is pruned. DES-ALL-4 implementation/evidence: `frontend/src/admin/publish/pictureFirst.ts` `drawPictureFirstExport` uses the same Home renderer and context in the CLI and public export branch. `frontend/tests/admin/publish/picture-first.test.mjs` checks immutable Mary CLI drawing; backend/tests/services/export/test_picture_first_export.py and `frontend/tests/admin/publish/static-browser.test.mjs` verify the real offline Home artifact. Additional Spans: `frontend/src/admin/publish`, `backend/app/services/export`. Ordinary-live copy/recovery and preview/demo regressions were rerun; portable Home drawing is unchanged. The shared adapter's rejected-footer regression in `frontend/tests/admin/publish/picture-first.test.mjs` additionally verifies export load failure without altering live/preview default-footer handling.

### DES-HOM-2

**Home can be a front door: pictures side by side, each with its own button.**
Home MAY hold doors instead of its own pictures (DES-HOM-1) or the Featured pictures, from one to
four. Each door is a picture with alt text, a title, the words on its button and where the button
leads: a page of the site or another website's https address. Picture First MUST draw every door
at once, with no motion: side by side, all the same height, on a tablet, a sideways phone and a
laptop, and one above the other on an upright phone (DES-SCR-1). The first door MUST be on top when
they are stacked and on the left when they are side by side, the rest following in order. Each
picture is shown whole, never cropped, and the picture and its title lead where its button does.
The header and footer stay as on every Home. The admin's Home editor MUST let the owner add,
remove, reorder and edit doors: picture, title, button words and link. A Home without doors is
drawn exactly as today.

*Why:* Joyce's home page lets a visitor choose between her jewelry and Mary Silverwood's
paintings, and the operator wants that choice managed from Home; a slideshow with one button
cannot offer two ways in.

For Joyce this gives the necklace, "Joyce Robins Jewelry", with "See the jewelry" leading to
`/jewelry`, on top or on the left; and the pastel "Clouds", "Mary Silverwood Estate", with "Visit
Mary Silverwood Estate" leading to `https://www.marysilverwood.com`.

Status: Current · Implemented by: `frontend/src/site/page-kinds/home/doors.ts` `homeDoors`, `renderDoorways`; `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/draws.ts` `sectionDraws`, `projectSection`; backend/app/cms/slot_layouts/templates/showcase/doorways.py (DOORWAYS); backend/app/schemas/page_content/slot_section.py (check_doors); backend/app/services/cms_pages/_draw_policy.py (check_draw_policy_db); frontend/src/admin/pages/sections/admin/editor/slot.ts and drawPolicy.ts (recursive controls and capacity); frontend/src/admin/publish/pictureFirst.ts (drawPictureFirstExport) · Spans: `backend/app/cms`, `backend/app/schemas/page_content`, `backend/app/services/cms_pages`, `frontend/src/admin/pages`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/doorways-grid.test.mjs` (strict public data and empty selection, one/three doors without JavaScript, two/four doors and gallery grids at all five exact screens with both motion and JavaScript settings, default/own look with loaded local Ubuntu, whole pictures, order, equal heights, links and overflow, actual prefixed export drawing); `frontend/tests/admin/pages/admin/doorways-grid-editor.test.mjs` (real compiled Home editor and picture chooser, two/four doors, every field, reorder/remove, action and saved reload); backend/tests/services/cms_pages/test_doorways_grid.py (HTTP and direct service saves, atomic refusals, bounds, nested unknown fields, unsafe destinations, duplicate sections and tenant ownership).

### DES-HOM-4

**Home can be words only.**
A Home that holds a words section MAY be made only of words, with no pictures; Picture First MUST
then draw it as it draws a story page (DES-ALL-1): its words and call-to-action sections in their
saved order, with the site's header and footer, and its title shown or hidden by the same page
setting a story page has. The backend MUST save such a Home under the story page rules, so its
buttons may lead to an email address or another website, and it cannot also hold doors (DES-HOM-2)
or its own pictures (DES-HOM-1). A Home without a words section is drawn and checked exactly as
before.

*Why:* FaberMax's own site, the default site at cms.fabermax.com, is words only: what FaberMax is,
how it works and its pricing, with an email button to ask for an invite. A picture Home has no
place for its words, so its Home answered 404 once every site was drawn by Picture First.

Status: Current · Implemented by: `frontend/src/site/route.ts` `wordsOnlyHome`, `renderSitePage`; backend/app/services/cms_pages/_draw_policy.py (words_only_home, check_draw_policy_db); backend/app/schemas/page_content/home.py (HomePageContent.show_page_header); backend/app/utils/scripts/apply_site_content.py (slot section buttons, show_page_header); ops/sites/fabermax.json · Spans: `backend/app/services/cms_pages`, `backend/app/schemas/page_content`, `backend/app/utils/scripts`, `ops/sites` · Verified by: `frontend/tests/site/home-words.test.ts` (every page of ops/sites/fabermax.json drawn with every heading, paragraph, button and address; hidden and shown title; a Home without a words section is still a picture Home; no doors beside words); backend/tests/services/cms_pages/test_words_only_home.py (story sections, email button and hidden title saved; strip and doors refused beside words; picture Home rules unchanged); backend/tests/utils/scripts/test_apply_site_content.py (the live file saves for real, with the invite address filled in); backend/tests/services/cms_pages/test_draw_policy.py (a story picture still cannot become Home); `frontend/tests/site/mary-fingerprint.test.mjs` (Mary's Home unchanged).

### DES-GAL-1

**A gallery with no pictures still has its page.**
A gallery page with no pictures MUST be drawn on all five screens with its title and its words,
such as "White Sands National Monument Series is SOLD OUT", and no pictures. On its collection's
page it MUST be listed by name, with no cover picture.

*Why:* Mary's sold-out White Sands gallery has no pictures left; Picture First today cannot draw
an empty gallery, and the operator wants every page moved as it was.

The saved page_header.intro is retained without invented text. show_page_header=false keeps
an accessible hidden h1 under DES-TTL-1. Empty categories have no viewport-sized stage or
motion script. An empty child's image is optional, its name-only link has no placeholder,
is at least 44px tall and remains visible without hover/focus; the pictured-cover name fading
script does not target it. All-empty indices work. Invalid populated references remain invalid.
Fully pictured indices and nonempty categories retain complete base HTML bytes.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/media/index.ts` `MediaIndexCategory`, `renderMediaIndex`, `renderMediaCategory` · Verified by: `frontend/tests/site/home-gallery.test.ts` "DES-GAL-1 DES-TTL-1: empty introductions, ordered name-only covers, all-empty and invalid references"; `frontend/tests/site/home-gallery-screens.test.ts` "DES-HOM-1 DES-GAL-1 DES-SCR-1 DES-MOT-1: own pictures and empty galleries at ten screen/motion cases" (White Sands title and introduction, ordered visible 44px name-only links, all-empty indices, no blank stage, overflow or script errors).

### DES-GAL-2

**A collection page shows its own words and links.**
A collection page (Mary's Portfolios) MUST draw its introduction under its title, as a gallery
page does, and any links saved with it below that, on all five screens, before its gallery covers;
with neither, it MUST stay exactly as drawn today. The admin's editor for that page MUST offer the
introduction and the links.

*Why:* Mary's Portfolios page has words beside its gallery links, such as "Landscapes
Architectural Series is sold out", and a link to Ventana Fine Art's collection of her work; the
first dry run of her import found Picture First would drop them.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/header.ts` `headerIntro`, `headerLinks`, `MediaHeaderLink`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaIndex`, `renderMediaCategory`, `MediaIndexContent`, `MediaCategoryContent`; `frontend/src/site/route.ts` `renderSitePage`; frontend/src/admin/pages/templates/media/admin/pageHeaderEditor.astro; frontend/src/admin/pages/templates/media/admin/headerLinks.astro; frontend/src/admin/pages/templates/media/admin/templateEditor.ts; frontend/src/admin/pages/templates/media/admin/json/readImageJson.ts; frontend/src/admin/pages/templates/media/schema/content.ts; backend/app/schemas/page_content/media.py; backend/app/services/site_import/apply/collection_header.py · Spans: `frontend/src/admin/pages`, `frontend/src/admin/publish`, `backend/app/schemas/page_content`, `backend/app/cms`, `backend/app/services/cms_pages`, `backend/app/services/site_import` · Verified by: `frontend/tests/site/collection-header.test.ts` "DES-GAL-2: optional header bytes, safety, callbacks, normalization and CMS routing", "DES-GAL-2: collection words and links precede covers on five screens with hidden title" (synthetic Chromium checks, all five sizes and both motion settings, escaped intro/labels, rejected unsafe destinations, ordinary document-path callbacks and unchanged external URLs); `frontend/tests/admin/pages/admin/page-title-editor.test.ts` "DES-TTL-1: real editor events and action normalization preserve the title choice" (form add/edit/remove links and intro, existing action, retained heading/title visibility/SEO across historical designs); backend/tests/schemas/page_content/test_collection_links.py (strict backend destinations and required labels, actual page-service persistence and unchanged default storage shapes); backend/tests/utils/scripts/test_import_squarespace_fidelity.py (synthetic live/saved hub captions, escaped external URLs, stored documents, unchanged real checker and checked/saved equality); `frontend/tests/site/home-gallery.test.ts`; `frontend/tests/site/mary-fingerprint.test.mjs` (complete Mary drawing). All named checks executed and passed; no real source or database was used.

## Links in text

### DES-LNK-1

**Text can hold links inside its sentences.**
Wherever Picture First draws words as paragraphs, a link written as `[words](address)` MUST be
drawn as those words, linked, inside the sentence, on all five screens, for visitors and in the
export alike. The address MUST be a page of the site, an `http` or `https` address, an email
(`mailto:`) or a phone number (`tel:`); anything else, or a bracket that is not a whole link, is
drawn as the words exactly as written. Nothing else in the text becomes markup. The admin's text
boxes MUST say how to write a link.

*Why:* Mary's About page links "( full bio )", Selected Press, Joyce Robins and Ventana Fine Art,
the gallery that holds her work, inside its sentences; Picture First could only show the words.

Status: Current · Implemented by: `frontend/src/site/page-kinds/content/text.ts` `inlineHtml`, `inlineAddress`, `bodyHtml`, `renderTextSections`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact`; `frontend/src/site/page-kinds/media/header.ts` `headerIntro`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaCategory`; `frontend/src/site/page-kinds/page-head.ts` `pageContext`; frontend/src/admin/pages/sections/admin/editor/paragraphHelp.ts (paragraphHelpHtml, helpTypedParagraphs); frontend/src/admin/pages/sections/admin/editor/slot.ts and cards.ts; frontend/src/admin/pages/templates/media/admin/pageHeaderEditor.astro; backend/app/services/site_import/apply/plain_text.py · Spans: `frontend/src/admin/pages`, `backend/app/services/site_import` · Verified by: `frontend/tests/site/sentence-links.test.ts` (strict whole tokens, literal unsafe/partial syntax, escaped labels/attributes, year rows and unchanged paragraph separators; all paragraph paths in Chromium at 390x844, 844x390, 820x1180, 1180x820 and 1440x900, both motion preferences); `frontend/tests/admin/pages/public/sentence-links.test.mjs` (actual visitor response and real export checker with one prefix transformation); `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (compiled Picture First controls, nested and newly added paragraph help, media introductions, typed fields and preserved values through the form action); `frontend/tests/site/page-kinds/content.test.ts`, `frontend/tests/site/mary-fingerprint.test.mjs`, `frontend/tests/site/home-gallery.test.ts`, `frontend/tests/site/read/picture-order.test.ts`, `frontend/tests/site/collection-header.test.ts` (complete Mary documents and no-link behavior). All named focused checks executed and passed; Astro check reported zero errors and warnings. Paragraph drawing uses the existing link styles and document context; no stylesheet or motion script changed.

## All pictures

### DES-GAL-3

**Each gallery has an "all pictures" page: a still grid of every picture.**
Every gallery page MUST have an "all pictures" page at its own address plus `/all` (Mary's Giclees:
`/portfolios/giclees/all`), in the admin preview and on the published site, with no JavaScript
needed. It MUST show every picture of that gallery, in the gallery's order, each whole and never
cropped, with its title in small text under it, and nothing fading or moving. Across the screen
there MUST be 1 picture on an upright phone, 2 on a sideways phone, 2 on an upright tablet, 3 on a
sideways tablet and 4 on a laptop, on both motion settings. Clicking a picture MUST open that
picture's own page (DES-PCE-1), so the browser's Back returns to the grid. The page MUST have its
own title, such as "Giclees — all pictures | Mary Silverwood", and a description; it MUST NOT be
added to the menu. A picture MUST NOT take the address `all` within a gallery, so no picture page
and "all pictures" page ever share an address. A gallery with no pictures has no such page.

*Why:* the fading gallery is the site's look, but a visitor looking for one painting among a
hundred wants to see them all at once and pick; Mary's galleries hold up to 70 pictures.

The raw public-library eligibility is shared with the grid address resolver before dimensions
are checked: a broken picture fails drawing instead of disappearing. Only published two-part
leaf galleries with pictures acquire grids. Visitor responses, admin previews, the strict
export checker and the staged three-part Astro route use this same address rule. Grid-only
styles distinguish the sideways tablet from the laptop without changing shared screen rules.
Images use the existing original-image callback (the gallery library has no srcset variants),
with intrinsic dimensions, whole aspect ratios and native lazy loading after the first image.

The shared backend reservation applies only when allocating a gallery slug. Existing `all`
rows remain unchanged on reads and unrelated saves; changed slug inputs use the next free
suffix. In a published gallery the grid wins a legacy `all` collision: that picture remains
in the grid, with its existing address, but has no independently routed picture page there.
There is no migration, redirect, derivative service or menu entry.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/all.ts` `renderMediaAll`, `mediaAllStyles`; `frontend/src/site/read/gallery.ts` `galleryForAll`, `galleryAllPaths`, `galleryPictures`; `frontend/src/site/read/cms.ts` `galleryPicture`; `frontend/src/site/route.ts` `renderSitePage`; frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/publish/pictureFirst.ts (requiredPictureFirstPaths); frontend/src/admin/publish/data.ts (getExportMediaDetailRoutes); backend/app/services/media/_paths.py (ensure_unique_slug_db, RESERVED_GALLERY_SLUGS); backend/app/services/site_import/apply/prepared.py (prepare_import) · Spans: `frontend/src/admin/pages/public`, `frontend/src/admin/publish`, `backend/app/services/media`, `backend/app/services/site_import` · Verified by: `frontend/tests/site/gallery-all.test.ts` (eligibility, legacy collision, order, isolation, metadata and explicit broken-picture failures); `frontend/tests/site/gallery-all-screens.test.ts` (five exact screens, both motion preferences, JavaScript on/off, whole images, titles, links and browser Back); `frontend/tests/admin/pages/public/gallery-all.test.mjs` (actual visitor/preview, draft/absence precedence and failure recovery); `frontend/tests/admin/publish/gallery-all.test.mjs` (actual enumeration, duplicate legacy address, real CLI, prefixes and design-independent local-demo grids); backend/tests/services/media/test_gallery_all.py (uploads, renames, legacy unrelated saves, namespaces, tenant isolation, deleted/excluded rows and read-only import batch reservations); backend/tests/services/export/test_picture_first_export.py::test_real_picture_first_export_final_not_found_and_offline_browser (real production stager/build and prefix-correct grid artifacts without CMS access). All named checks executed and passed; Astro check reported zero errors and warnings. Existing public copy/recovery, export, CMS, routing, package, page-title, picture-order regressions also passed.

### DES-GAL-4

**A small four-squares symbol in the nav bar switches between the gallery and its grid.**
A gallery page with pictures MUST show, in the nav bar after the last menu link, a small symbol
of four open squares (two by two, outline only, no fill) and no word, linking to its "all
pictures" page (DES-GAL-3). The "all pictures" page MUST show, in the same place, one open square
linking back to the gallery page. The symbols MUST be drawn in the same colour and line weight as
the nav bar's writing, in light and dark mode, and react to hover and keyboard focus as the nav
links do. On a screen where the menu links fold into Menu (DES-HDR-1), the symbol MUST stay
visible beside Menu, not inside it. No other page shows a symbol. Each symbol MUST carry a name
for screen readers and a hover tooltip ("View all pictures", "Back to the gallery"), be easy to
tap on a phone, and leave the gallery's pictures, words and motion exactly as drawn today.

*Why:* the operator wants the way to the grid to be small and quiet, part of the navigation
rather than a black mark or a word competing with the paintings.

Status: Current · Implemented by: `frontend/src/site/parts/header/index.ts` `sharedHeader` (optional third argument, last anchor outside Menu; omission preserves complete header bytes); `frontend/src/site/parts/header/view-switch.ts` `renderViewSwitch`, `viewSwitchStyles` (named/titled outline SVG anchors, em-sized drawing and navigation-local 44px targets without a content row); `frontend/src/site/page-kinds/media/index.ts` `renderMediaCategory`; `frontend/src/site/page-kinds/media/all.ts` `renderMediaAll` · Spans: `frontend/src/admin/pages/public`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/gallery-all.test.ts` (absent/present header argument, escaping, last-position anchors, eligibility, gallery and picture navigation and independent motion scripts); `frontend/tests/site/gallery-all-screens.test.ts` (Chromium at five exact sizes, both motion and colour preferences, JavaScript on/off: forty combinations with open phone Menu, outline shapes, nav colour, text scale, targets, hover/focus, no overlaps/overflow, title-off and retained grid order/whole-image/Back checks); `frontend/tests/site/home-gallery.test.ts`, `frontend/tests/site/mary-fingerprint.test.mjs` (complete gallery/grid/picture bytes); `frontend/tests/site/read/picture-order.test.ts`, `frontend/tests/site/page-title.test.ts`, `frontend/tests/site/style/header.test.ts` (unchanged unrelated documents and title/header behavior). All named tests executed and passed.

### DES-GAL-5

**A gallery can open as its grid.**
Each gallery page MUST have an "Opens as" setting, the fading gallery (as today) or the grid,
chosen in the admin's editor for that gallery. A gallery that opens as the grid MUST show, at its
own address, its title and words as today and then the grid exactly as its "all pictures" page
draws it (DES-GAL-3): every picture whole, in order, its title under it, 1, 2, 2, 3 and 4 across on
the five screens, nothing moving and no JavaScript needed. It has no four-squares symbol (DES-GAL-4)
and no fading view. Clicking a picture opens its own page with its details (DES-PCE-1), whose "Back
to the gallery" returns to the grid; its `/all` address still works and shows the same grid. A
gallery that never chose opens as the fading gallery, drawn exactly as today.

*Why:* Joyce's jewelry is many small pieces looked at side by side, like a shop; a visitor scans
the grid and opens a piece for its size, price and description. Mary's paintings stay one at a
time.

Status: Current · Implemented by: `frontend/src/site/page-kinds/media/all.ts` `renderGalleryGrid`, `renderMediaTiles`, `renderMediaAll`; `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/draws.ts` `projectMedia`; frontend/src/admin/pages/templates/media/admin/pageHeaderEditor.astro and json/readImageJson.ts (labelled Opens as choice); frontend/src/admin/pages/templates/media/schema/content.ts (normalizeImageTemplateContent); backend/app/schemas/page_content/media.py (MediaPageContent); frontend/src/admin/publish/pictureFirst.ts (drawPictureFirstExport) · Spans: `backend/app/cms`, `backend/app/schemas/page_content`, `backend/app/services/cms_pages`, `frontend/src/admin/pages`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/doorways-grid.test.mjs` (one tile implementation at gallery and /all, exact column counts at all five screens with both motion/JavaScript settings and default/own look, whole ordered loaded pictures, picture Back, local fonts and prefixed export byte equality, title-off introductions and related links, safe empty galleries and gallery/all/picture routing through Vite); `frontend/tests/admin/pages/admin/doorways-grid-editor.test.mjs` (compiled choice, real update action, grid/gallery saved reload, title/SEO, missing default and historical settings); backend/tests/services/cms_pages/test_doorways_grid.py (HTTP choices/defaults, strict invalid values and atomic saves). Missing opens_as remains absent in serialized defaults; collection-index routing and picture Back addresses are unchanged. No existing drawing golden was refreshed.

## Each site's own look

### DES-LOOK-1

**A site can wear its own look instead of Picture First's.**
Every site MUST have a "Look" setting within Picture First: Picture First's own (as today) or the site's
own, saved with the site's settings, chosen in the admin site page, and included in the public
site settings and the visitor export. A site that never chose has Picture First's own look, and
every page of it MUST stay exactly as it is today. With the site's own look, every page on all
five screens (DES-SCR-1) MUST take its colours from the seven-colour palette in the admin: the page from Background,
words from Text, quieter words such as sizes and captions from Soft text, lines and panels from
Surface, links, the menu's current page and hover from Accent, and dark bands from Dark. The site's
colours show whatever the visitor's device is set to, dark mode included, because the owner chose
them. Nothing else changes: layout, pictures, motion and every address stay as Picture First draws
them.

*Why:* a site moved from Squarespace should look like its owner's site on the first day, not like
Mary's; Picture First drew every site in one set of colours.

Status: Current · Implemented by: `frontend/src/site/parts/look/index.ts` `applyOwnLook`, `usesOwnLook`; `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/not-found.ts` `renderNotFound` · Spans: `backend/app/schemas`, `backend/app/services/site_config`, `frontend/src/admin/site-settings`, `frontend/src/admin/pages/public`, `frontend/src/admin/publish`, `backend/app/services/export`, `frontend/public/fonts` · Verified by: `frontend/tests/site/parts/own-look.test.mjs` (absent/default and own looks, shared styles and motion scripts, safe colours); `frontend/tests/site/parts/own-look-screens.test.mjs` (eight documents including not-found, five exact screens, both layouts, motion, colour preferences and JavaScript on/off); backend/tests/services/site_config/test_look.py (defaults, atomic invalid writes, PUT/PATCH preservation, public and visitor snapshots). These named tests executed and passed; no existing drawing golden was changed. Additional executed integration: `frontend/tests/admin/site-settings/own-look-admin.test.mjs` (compiled controls, actual save-action payloads, live/preview header loading) and backend/tests/services/export/test_own_look_export.py (real production checker/build, offline prefixed colours/header and original assets).

### DES-LOOK-2

**With its own look, a site uses its own fonts.**
When the site's Look setting selects its own palette and lettering, headings MUST use the site's heading font, other words its body font, the
site name its brand font and the menu its menu font, each falling back to the body font when not
set. Fonts come only from FaberMax's supported catalogue, including Ubuntu, each free to publish; their files MUST be served from the site itself, live and in the
export, never fetched from a font service, so the published site keeps working on its own. A font
not on the list MUST NOT be saved, and the admin offers only fonts on the list.

*Why:* Joyce's site is set in Ubuntu; a site that moves should keep its lettering, and a site that
is published to the owner's GitHub must not depend on someone else's server for it.

Status: Current · Implemented by: `frontend/src/site/fonts.ts` `lookFonts`, `lookFont`; `frontend/src/site/parts/look/fonts.ts` `fontResolver`; `frontend/src/site/parts/look/index.ts` `ownLookCss` · Spans: `backend/app/services/site_config`, `frontend/src/admin/site-settings`, `frontend/src/admin/publish`, `backend/app/services/export`, `frontend/public/fonts` · Verified by: `frontend/tests/site/parts/own-look.test.mjs` (catalogue/resource byte parity, individual licences, original filenames and WOFF2 or TrueType signatures, strict safe resolution and prefixed URLs); `frontend/tests/site/parts/own-look-screens.test.mjs` (real local font loading with no outside requests); backend/tests/services/site_config/test_look.py (changed-choice-only validation, unchanged historical values, every catalogue key/label/stack and importlib.resources packaging). These named tests executed and passed. Acquired original latin/latin-ext WOFF2 faces retain upstream Unicode ranges; six individual OFL files and Ubuntu's UFL.txt were verified against google/fonts commit 99c71a05dd6b9e1224bd42d3ecef52ad91f72f65. Rubik Storm uses regular weight synthesis; Ubuntu uses its available 400/500/700 faces. No licence or font bytes were modified. Additional executed integration: `frontend/tests/admin/site-settings/own-look-admin.test.mjs` (catalogue-only role controls and actual action payloads) and backend/tests/services/export/test_own_look_export.py (production-owned staging, every original font/licence byte and real offline font loading).

### DES-LOOK-3

**With its own look, the header follows the site's header settings.**
With the site's own look, the header MUST show the site name exactly as written, never changing its
capitals, and follow the site's header settings: the name on the left with the menu beside it, or
the name centred with the menu below it; the name's size, weight and letter spacing; and the menu's
letter case and spacing. It MUST still fold the menu on small screens (DES-HDR-1) and keep the
grid symbol (DES-GAL-4).

*Why:* Joyce's site shows "joyce robins gallery" in lowercase on the left; that is her choice, and
the header is the first thing a returning visitor recognises.

Status: Current · Implemented by: `frontend/src/site/parts/look/index.ts` `applyOwnLook`; `frontend/src/site/parts/header/lettering.ts` `centeredHeader`, `LookHeader`, `ownHeaderCss`; `frontend/src/site/parts/header/index.ts` `homeHeader`; `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/not-found.ts` `renderNotFound` · Spans: `frontend/src/admin/site-settings`, `frontend/src/admin/header`, `frontend/src/admin/pages/public`, `frontend/src/admin/publish`, `backend/app/services/export`, `frontend/public/fonts` · Verified by: `frontend/tests/site/parts/own-look-screens.test.mjs` (both layouts, written case, name size/weight, local menu/brand fonts, no overlap/overflow, native phone Menu and outside named 44px switches, including Home and not-found); `frontend/tests/site/parts/own-look.test.mjs` (original stylesheet and serialized motion bytes retained). These named tests executed and passed. The package README documents the preset mappings and stored control values. Live/preview use loaded header_nav and export drawing uses the snapshot header_nav; portable modules perform no API or filesystem I/O. Additional executed integration: `frontend/tests/admin/site-settings/own-look-admin.test.mjs` (real header save-action payload and live/preview loading) and backend/tests/services/export/test_own_look_export.py (snapshot header in real offline built pages).

## Every setting honoured

### DES-SET-3

**The settings inventory describes what owners can change.**
The site's presentation controls MUST correspond to these settings. Conditional effects are part of the contract: a saved font does not change the built-in look, and a logo size does not affect a header without a logo.

| Admin screen | Settings (as stored) | Picture First drawing |
|---|---|---|
| Site, identity | `identity.site_name`, `tagline`, `logo_media_key`, `logo_alt_text`, `look` | Written name or logo, Home tagline, and built-in or site's own Look. |
| Site, palette | `theme.colors.palette` | The seven-colour palette can be chosen, mixed or seeded. Own Look uses background, surface, text, soft_text, accent and dark; brand is part of the palette, not a separate ink. |
| Site, fonts | `theme.fonts.primary`, `heading`, `brand`, `nav` | Body, headings, name and menu in the site's own Look. |
| Site, search | `seo_defaults.title`, `description` | Default page metadata. |
| Header | `layout_preset`, `sticky`, `header_height`, `content_width`, `text_direction` | Arrangement, scroll behavior, dimensions and direction; links fold into Menu when space is short. |
| Header | `show_site_name_with_logo`, `brand_gap`, `brand_max_logo_height`, `brand_font_size`, `brand_font_weight`, `brand_letter_spacing` | Logo and written name arrangement and lettering. |
| Header | `nav_font_size`, `nav_font_weight`, `nav_text_transform`, `nav_letter_spacing`, `link_spacing`, `show_bottom_border`, `border_thickness` | Menu lettering, spacing and header rule. |
| Header | `extra_link_label`, `extra_link_href` | One extra link after the menu's pages (DES-HDR-3). |
| Footer | `enabled`, `layout_preset`, `content_width`, `text_direction`, `show_top_border`, `border_thickness` | Visibility, arrangement, width, direction and rule, including Home (DES-FTR-3). |
| Footer | `show_site_name`, `show_logo`, `brand_layout`, `logo_max_height` | Identity in the full footer. |
| Footer | `show_page_links`, `show_custom_links`, `link_layout`, `content.custom_links`, `show_social_links`, `content.social_links` | Page, custom and social destinations; link arrangement. |
| Footer | `show_tagline`, `content.tagline`, `show_copyright`, `content.copyright` | Full footer's own copy, independent of the Home header. |
| Page settings | `title`, `path`, `published`, `seo_title`, `seo_description`, `seo_checked` | Name, address, publication and search metadata; SEO review is an editorial acknowledgement. |
| Page settings | `show_in_nav`, `nav_label`, `nav_order`, `nav_parent_id`, `show_children_as_dropdown` | Menu membership, words, order and hierarchy, including Home and per-parent dropdowns. |
| Page content | `show_page_header`, `page_header`, `opens_as` | Visible title; gallery heading, introduction, labelled links and gallery/grid opening. |
| Page content | `sections` | Order, kind, layout and drawn fields from draws.json; includes repeatable photos, doors, links and story content. |
| Story | `picture_size`, `picture_side`, `words_align`, `words_size`, `words_color` | Independent per-story choices; Same as site clears only that override. Recent custom inks are saved for reuse. |
| Picture details | `file`, `media_role`, `title`, `alt_text`, `description`, `price`, `size`, `materials`, `collection`, `category`, `status`, `is_featured`, `sort_order` | Picture and accessible description, details, placement, visibility, Home selection and ordering. The public slug is derived, not a control. |

*Why:* owners need to know what an edit will change before saving it.

Status: Current · Implemented by: `frontend/src/site/parts/look/index.ts` (own-look presentation); frontend/src/admin/site-settings/admin/components/SitePage.astro; frontend/src/admin/pages/sections/admin/editor/slot.ts; frontend/src/admin/media/images/admin/components/fields/WhereItGoes.astro · Spans: `frontend/src/admin` · Verified by: `frontend/tests/admin/site-settings/settings-stage-table.test.mjs` and `frontend/tests/admin/site-settings/settings-stage-notes.test.mjs` (save boundaries and compiled controls).

### DES-SET-4

**The admin never promises what the site's design does not do.**
Undrawn presentation controls MUST be absent. Help MUST describe the drawing in DES-SET-3, including when the site's own Look is required. Tests MUST audit editable form fields and their save payloads against the table and reject a new undocumented control. A section's saved source, compiled slots, variants, old gallery values and other pass-through history are not editable controls. Record IDs, schema versions, canonical design, palette provenance and generated addresses are transport, not offered settings.

*Why:* carrying history through a save is different from inviting an owner to edit it.

Status: Current · Implemented by: `frontend/src/site/draws.ts` `sectionDraws` (existing offered-section capability gate); frontend/src/admin/site-settings/admin/ssr.ts (loadAdminSiteConfig); frontend/src/admin/site-settings/admin/components/SitePage.astro (site controls); frontend/src/admin/pages/admin/components/edit-page/EditPage.astro (Home title help and the shared page editor); frontend/src/admin/media/images/admin/components/fields/WhereItGoes.astro (gallery placement); frontend/src/admin/header/admin/components/HeaderNavLayoutSection.astro and frontend/src/admin/footer/admin/components/FooterPage.astro (design-specific chrome help) · Spans: `frontend/src/admin/site-settings`, `frontend/src/admin/pages/admin`, `frontend/src/admin/media`, `frontend/src/admin/header`, `frontend/src/admin/footer`, `frontend/src/pages/admin` · Verified by: `frontend/tests/admin/site-settings/settings-stage-table.test.mjs` (real site, header and footer parser results and captured page PATCH payloads checked against DES-SET-3); `frontend/tests/admin/site-settings/settings-stage-notes.test.mjs` (compiled admin callers, both looks and historical designs); `frontend/tests/admin/site-settings/own-look-admin.test.mjs` (retained saves).

## Parts

### DES-PRT-1

**Each part of a page is drawn by its own module.**
Picture First MUST draw the header, the footer, the menu and the site's look each in its own folder:
`frontend/src/site/parts/header/`, `parts/footer/`, `parts/menu/` and
`parts/look/`, each with a README. Each part MUST read only its own settings (the header part the
header settings and the site name and logo, the footer part the footer settings, the menu part the
pages' menu settings, the look part the theme), taking their types from the matching admin feature
(`frontend/src/admin/header/core`, `footer/core`, `pages/core`, `site-settings/core`) with
`import type` only (DES-PKG-1). No other file may read those settings. Adding an option to a part
MUST need changes only in that part's folder, its admin feature and their tests.

*Why:* header code belongs in the header and footer code in the footer; the
header and footer had become two small functions in one skin file, the look a third file restyling
everything, and the menu a fourth, so a footer setting had nowhere to land.

Status: Current · Implemented by: `frontend/src/site/parts/header/index.ts` `headerBrand`, `sharedHeader`, `homeHeader`; `frontend/src/site/parts/header/lettering.ts` `ownHeaderCss`; `frontend/src/site/parts/footer/index.ts` `footerDisplay`, `sharedFooter`, `homeFooter`; `frontend/src/site/parts/menu/index.ts` `topLevelLinks`, `relatedPages`, `galleryChildren`, `homeFallback`, `renderContentNavigation`; `frontend/src/site/parts/menu/header-menu.ts` `headerMenu`, `renderMenu`; `frontend/src/site/parts/look/index.ts` `usesOwnLook`, `applyOwnLook` · Verified by: `frontend/tests/site/parts/parts-ownership.test.mjs` "DES-PRT-1: settings reads stay in their owning production part" (syntax-tree checks and negative examples, including live and export readers).

### DES-PRT-2

**Page types put the parts together.**
Each page type (Home, galleries and their grids, picture pages, content and contact pages, and the
missing-page page) MUST draw its page by putting together the header, its own body and the footer
from the parts, and MUST NOT draw a header, footer or menu of its own. A page type MAY ask a part
for a variant it names, such as Home's compact footer (DES-FTR-2).

*Why:* one header and one footer for every page means a setting changes every page at once.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/page-kinds/home/own.ts` `renderOwnHome`; `frontend/src/site/page-kinds/home/doors.ts` `renderDoorways`; `frontend/src/site/page-kinds/media/index.ts` `renderMediaIndex`, `renderMediaCategory`, `renderMediaPiece`; `frontend/src/site/page-kinds/media/all.ts` `renderGalleryGrid`, `renderMediaAll`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; `frontend/src/site/page-kinds/content/contact.ts` `renderContentContact`; `frontend/src/site/page-kinds/not-found.ts` `renderNotFound` · Verified by: `frontend/tests/site/parts/parts-documents.test.mjs` "DES-PRT-2: site and export compose shared chrome on all page kinds"; `frontend/tests/site/parts/parts-ownership.test.mjs` "DES-PRT-2: templates compose chrome and old entry points reference the part functions".

## Header, footer and menu

### DES-HDR-2

**The header follows every header setting.**
On every site's pages the Picture First header MUST follow every header setting in DES-SET-3 on all five screens
(DES-SCR-1): the selected arrangement of logo, name and menu; staying at the top while scrolling when sticky; its height, width and writing direction; the
name beside the logo when chosen, the gap between them and the logo's height; the name's and the
menu's size, weight, letter spacing and letter case; the space between menu links; and the line
under it with its thickness. Whatever the layout, the menu MUST still fold behind Menu where it does
not fit (DES-HDR-1) and the grid symbol stays (DES-GAL-4). These apply whether or not the site has
its own look.

*Why:* the operator changed the header in the admin and the site did not change.

Status: Current · Implemented by: `frontend/src/site/parts/header/index.ts` `measuredHeader`, `sharedHeader`, `homeHeader`; `frontend/src/site/parts/header/settings.ts` `applyHeaderStyles`; frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/publish/pictureFirst.ts (drawPictureFirstExport) · Spans: `frontend/src/admin/header`, `frontend/src/admin/pages/public`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/parts/header-menu.test.mjs` (five screens, motion, both script preferences, short-screen height override, native menus and grid switch); `frontend/tests/admin/pages/public/pictureFirst.test.ts` (real adapter, guards and snapshot path); `frontend/tests/site/parts/parts-documents.test.mjs` (every page family and export).

### DES-HDR-3

**The header can end with one link of the site's own.**
A site's header settings MAY hold one extra link: a label of at most 40 characters and an address
that is a site path (such as `/login`) or a full `https://`, `http://` or `mailto:` address. When
both are set, every header that shows the menu MUST show it after the menu's pages, drawn and
folded like a menu link (DES-HDR-1, DES-MNU-1), in published sites too. The footer's page links MUST
list it once, after the pages. The admin's Header screen MUST
let the owner set and clear it, and saving the header MUST keep it. A site without one MUST draw
exactly as before.

*Why:* FaberMax's own site needs a Log in link in its header; the login is an app page, not a site
page, so the menu of pages can never show it.

Status: Current · Implemented by: `frontend/src/site/parts/menu/header-menu.ts` `headerExtraLink`; `frontend/src/site/read/cms.ts` `fromCms`; backend/app/schemas/header_nav.py (HeaderNavReplace.extra_link_is_whole); backend/app/services/header_nav/commands.py (replace_header_nav); backend/app/db/migrations/versions/20261231_0022_header_extra_link.py; frontend/src/admin/header/admin/components/HeaderNavNavigationSection.astro; frontend/src/admin/header/admin/forms/headerNavForm.ts; backend/app/utils/scripts/apply_site_content.py (header and footer); ops/sites/fabermax.json · Spans: `frontend/src/admin/header`, `backend/app/schemas`, `backend/app/services/header_nav`, `backend/app/db`, `backend/app/utils/scripts`, `ops/sites` · Verified by: `frontend/tests/site/header-extra-link.test.ts` (Log in after the pages in both header menus and in the footer on every FaberMax page; no whole link draws exactly as before); backend/tests/api/endpoints/admin/test_header_extra_link.py (saved trimmed, cleared, incomplete and unsafe links refused without change); backend/tests/utils/scripts/test_apply_site_content.py (the live file sets the own look, login palette and both links; choices merge onto saved settings); `frontend/tests/site/mary-fingerprint.test.mjs` (Mary unchanged).

### DES-FTR-1

**The footer follows every footer setting.**
The Picture First footer MUST follow every footer setting in DES-SET-3 on all five screens, including on Home
(DES-FTR-3): shown or not; its selected layout, width and writing direction; the logo, the name or both, side by
side or stacked, at the chosen logo height; the menu's pages, the custom links (opening in the same
or a new tab) and the social links, laid out in a row, columns or a stack; the footer's own tagline;
the copyright, generated as "© year site name", written by the owner, or hidden; and the line above
it with its thickness.

*Why:* the operator set the footer to centred and nothing changed; Picture First drew only the
name, the menu and the tagline.

Status: Current · Implemented by: `frontend/src/site/parts/footer/index.ts` `sharedFooter`, `footerStyles`; `frontend/src/site/parts/footer/configured-styles.ts` `configuredStyles`; frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/publish/pictureFirst.ts (drawPictureFirstExport) · Spans: `frontend/src/admin/footer`, `frontend/src/admin/pages/public`, `frontend/src/admin/publish`, `backend/app/schemas` · Verified by: `frontend/tests/site/parts/footer.test.mjs` (non-Home layouts, owner copy, geometry, switches, URLs and snapshot exports); `frontend/tests/admin/publish/picture-first.test.mjs` (export failure policy and live/preview fallback).

### DES-FTR-2

Status: Superseded by [DES-FTR-3](#des-ftr-3) — the operator wants the same footer on every page, Home included.

### DES-FTR-3

**Home has the same footer as every other page.**
Home MUST draw the footer exactly as DES-FTR-1 draws it on every other page, from the same
settings and on all five screens: the same name or logo, links, tagline, copyright, layout,
colours and lettering. A Home that has always ended with a quiet row of links MUST now end with
that full footer.

*Why:* on Joyce's site the operator saw "Joyce Robins Gallery" in every footer but Home's, and
wants one footer across the whole site.

Status: Current · Implemented by: `frontend/src/site/parts/footer/index.ts` `sharedFooter`, `homeRowSpace`; `frontend/src/site/parts/footer/styles.ts` `rowSpace`; `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/page-kinds/home/own.ts` `renderOwnHome`; `frontend/src/site/page-kinds/home/doors.ts` `renderDoorways` · Verified by: `frontend/tests/site/parts/home-footer.test.mjs` (all three Home kinds, visitor/export agreement, shared footer settings and five-screen picture geometry); `frontend/tests/site/parts/footer.test.mjs` (footer settings, geometry, targets and prefixed exports).

### DES-MNU-1

**Home is in the menu only when the owner puts it there.**
Home MUST NOT appear in the menu unless its "Show in navigation" setting is on; the admin's Home
page MUST offer that setting, off by default, saying that the site name or logo always links to
Home. The site name, the logo, or both, whichever the header shows, MUST link to Home on every
page. The import MUST NOT put Home in the menu.

*Why:* the import put Home in Joyce's menu because her old menu had it, the admin hid the setting
and said Home is never in the menu, and Picture First showed it anyway; a menu entry for Home is
usually redundant but some owners want it.

Status: Current · Implemented by: `frontend/src/site/parts/menu/header-menu.ts` `headerMenu`; `frontend/src/site/parts/header/index.ts` `measuredHeader`; frontend/src/admin/pages/admin/actions/update.ts (POST); frontend/src/admin/pages/admin/components/edit-page/PageSettingsSection.astro; backend/app/services/site_import/apply/picture_first.py (build_picture_first_spec); backend/app/services/menu/levels.py (read_levels, in_menu) · Spans: `frontend/src/pages/admin`, `frontend/src/admin/pages/admin`, `frontend/src/admin/header`, `backend/app/services/menu`, `backend/app/services/cms_pages`, `backend/app/services/site_import/apply` · Verified by: `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (compiled editor and real action); `backend/tests/api/endpoints/admin/menu/test_read.py` (saved Home choices excluded from admin levels and hidden pages); `backend/tests/services/site_import/test_header_menu.py` (saved-source imports with a root link or alias); `frontend/tests/site/parts/header-menu.test.mjs`.

### DES-MNU-2

**Pages shown under another page can drop down from it.**
Every page that has pages set to show under it ("Show under") MUST have a setting "Show the pages
under it as a dropdown", on by default for new pages, offered in the admin's settings for that
page. When it is on, those pages MUST appear in a dropdown under that page in the header menu, in
menu order, on every Picture First page; the parent stays a link to its own page. The dropdown
MUST open on hover and on focus or a tap, work with the keyboard, and work without JavaScript;
where the menu is folded behind Menu (DES-HDR-1), the pages are listed indented under their parent.
When it is off, only the parent is in the header and in Menu, and the pages under it are reached
from it (a gallery hub lists its galleries; a story page heads them with its row of links,
DES-SUB-1). The admin's help for "Show under" and for the switch MUST describe this.

*Why:* child pages can otherwise be hard to find; the operator
wants dropdowns available everywhere but chosen per page, for example Mary's galleries under
Pastels and her About pages.

Status: Current · Implemented by: `frontend/src/site/parts/menu/header-menu.ts` `headerMenu`, `renderMenu`; `frontend/src/site/parts/menu/styles.ts` `menuStyles`; backend/app/models/cms_pages.py (CmsPage.show_children_as_dropdown); backend/app/services/cms_pages/commands.py (build_page_row_db, update_admin_page_db); backend/app/services/cms_pages/_serializers.py (serialize_page_row); frontend/src/admin/pages/admin/components/edit-page/PageSettingsSection.astro; frontend/src/admin/pages/admin/actions/update.ts (POST) · Spans: `backend/app/models`, `backend/app/db/migrations`, `backend/app/schemas`, `backend/app/services/cms_pages`, `backend/app/services/export`, `frontend/src/admin/pages`, `frontend/src/pages/admin`, `frontend/src/admin/publish` · Verified by: `frontend/tests/site/parts/header-menu.test.mjs` (parent switches, native menus, order, absence and promotion); `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (compiled controls and real PATCH payload); `backend/tests/api/endpoints/admin/cms_pages/test_dropdown.py` (strict writes, reload and snapshot); `backend/tests/db/test_page_dropdown_migration.py` (backfill, downgrade and re-upgrade).

### DES-HOM-3

**A door's words are centred under its picture.**
On a Home with doors (DES-HOM-2), each door's title and button MUST be centred under its picture, on
every screen. The title MUST be in the site's text colour, like other headings, not the link
colour; the button MUST stand out in the link colour as other buttons do. The picture, the title and
the button still all lead to the door's link.

*Why:* the door titles were left-aligned and, being links, took the accent colour, which looked like
a mistake on Joyce's site.

Status: Current · Implemented by: `frontend/src/site/page-kinds/home/doors.ts` `renderDoorways` · Verified by: `frontend/tests/site/doorways-grid.test.mjs` (title and button centres, colours and destinations, with both looks on all five screens).

### DES-KEEP-1

**Honouring settings never changes a live site.**
Every Picture First site published on its own domain (Mary Silverwood's) MUST draw exactly as
before when adding support for a stored setting. Where using that setting would change
its pages, the change MUST include a one-time step, run by the operator, that sets that setting to
the value that draws the site as it is, and MUST list each such setting and value; the step changes
nothing else. For the menu this includes turning off the dropdown switch (DES-MNU-2) on each of
its pages that has pages under it. A test MUST compare the site's pages, drawn from a copy of its
settings before and after the step, byte for byte, using the site's own pages, menu included (for
Mary, her copy in the tests' fixtures), against the pages as drawn before the change.

*Why:* Mary's live site was published from Picture First while it ignored most settings; her stored
header, footer and menu settings were never seen, and honouring them must not change her site until
the operator chooses to.

Status: Current · Implemented by: `frontend/src/site/parts/footer/index.ts` `sharedFooter`, `homeFooter`; `frontend/src/site/parts/header/settings.ts` `usesMeasuredHeader`; `frontend/src/site/parts/header/index.ts` `sharedHeader`, `homeHeader`; `frontend/src/site/parts/menu/header-menu.ts` `headerMenu`; backend/app/utils/scripts/keep_picture_first_look.py (preserve, main); frontend/src/admin/header/core/layoutPresets.ts (HEADER_NAV_LAYOUT_PRESETS) · Spans: `backend/app/utils/scripts`, `backend/app/models`, `backend/app/schemas`, `frontend/src/admin/header`, `frontend/src/admin/publish` · Verified by: `backend/tests/utils/scripts/test_keep_picture_first_look.py` (all parents including hidden/draft children, dry run, refusal, idempotence and isolation); `frontend/tests/site/keep-documents.test.mjs` (Mary's original and split menus reloaded after the operator command; saved dropdown and footer fields, live/export equality to the simple chrome settings across Home modes, grid and logo variations; partial footer options).

## The admin

### DES-ADM-1

**The admin is FaberMax's own, the same for every site.**
The admin's screens MUST draw only themselves, in FaberMax's own colours and fonts (the FaberMax
site's look, DES-APP-2), the same on every site: no site header, no site footer, and none of the
edited site's colours, fonts or other look settings. The settings screens stay as they are; what
the owner changes is seen on the site itself. Login and signup wear the FaberMax site's header and
footer without admin tools (DES-APP-1). Preview isolates the site's complete drawing inside the admin frame.

*Why:* the admin once wrapped its screens in the visitor's header and footer and
painted itself in the site's colours, so the operator saw one footer in the admin and another on
the site and could not tell which was real. FaberMax is a system people move their sites into and
own; its admin should look like one system for everyone, separate from the site being built.

Status: Current · Implemented by: [frontend/src/layouts/BaseLayout.astro](../layouts/BaseLayout.astro) (FaberMax's variables and fonts, never the edited site's); frontend/src/layouts/AdminFrame.astro and admin/Mark.astro (minimal frame and shared mark); [frontend/src/layouts/admin/ssr.ts](../layouts/admin/ssr.ts) (omit site chrome loads); `frontend/src/site/route.ts` (public side of the boundary: draw the site's own settings) · Spans: `frontend/src/layouts`, `frontend/src/admin` · Verified by: `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (compiled screens, unmasked Chromium Media pixels, real settings, isolated Preview and site-only public/export chrome).

### DES-ADM-2

**Every admin screen has View site next to its heading.**
Every authenticated editing screen MUST show a "View site" link next to its heading, in the same place on every
screen, opening the site in a new tab. On a screen that edits one page it MUST open that page, or
its preview while the page is not published; elsewhere it opens Home. It MUST NOT appear on the
site, in Preview or in exports.

*Why:* with the admin no longer drawing the site, the owner needs one click from wherever they are
to see what they just changed on the real site; until now View site was on the admin's front page
only.

Status: Current · Implemented by: [frontend/src/components/admin/layout/PageHeader.astro](../components/admin/layout/PageHeader.astro) (shared translated action); [frontend/src/admin/pages/admin/pageEditView.ts](../admin/pages/admin/pageEditView.ts) (destination from the saved page); [loadPreview.ts](../admin/pages/admin/loadPreview.ts) (authenticated GET and POST); `frontend/src/site/admin-bar.ts` (separate visitor actions, no admin heading link) · Spans: `frontend/src/components/admin`, `frontend/src/pages/admin`, `frontend/src/admin` · Verified by: `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (one translated link per editing screen, saved Home, published and draft destinations, authorized and denied Preview reads, invalid IDs and framed POST output).

### DES-ADM-3

**A FaberMax mark tops every admin screen.**
Every admin screen MUST begin with a bar showing the word "FaberMax" as the mark (or the FaberMax
site's logo, DES-APP-2), linking to the admin's front page, in the admin's own look (DES-ADM-1),
the same on every site. Login and signup show the FaberMax site's own header instead (DES-APP-1). The site's name
MUST NOT appear in that bar; it appears once, as the heading of the admin's front page. The mark
MUST NOT appear inside the previewed document, on the public site or in exports.

*Why:* the plain bar that replaced the site header showed the site's name, so the front page read
"joyce robins gallery" twice; the operator wants people to know they are working in FaberMax.

Status: Current · Implemented by: [frontend/src/layouts/BaseLayout.astro](../layouts/BaseLayout.astro) (translated text-only mark in the fixed admin shell); `frontend/src/site/admin-bar.ts` (public side of the boundary: visitor edit actions without the admin mark) · Spans: `frontend/src/layouts` · Verified by: `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (site-name heading once, single mark, fixed look and View site); `frontend/tests/admin/pages/admin/profile-pages.test.mjs` (translation present, absent and unavailable; complete public, pre-login, Preview and export documents).

### DES-ADM-4

**Site Profile lists the same pages as Pages.**
The Site Profile screen MUST list every page of the site that the admin's Pages screen lists, Home
and pages under others included, with the same titles, order and nesting, each linking to its
editor in Pages. It MUST NOT rename a page with a starter page's label or leave out a page because
it is not in the menu. Starter page suggestions for the chosen kind of business MUST appear only
while the site has no pages; choosing or changing the kind of business MUST NOT add, remove or
rename existing pages.

*Why:* starter pages are for starting a new site; once a site has pages, made by hand, from a
starter or by an import, Pages is the one place for them. Joyce's imported site has 10 pages and
Site Profile showed 8, without Home.

Status: Current · Implemented by: [frontend/src/admin/pages/admin/allPageRows.ts](../admin/pages/admin/allPageRows.ts) (allPageRows); frontend/src/admin/pages/admin/components/create-page/PageListSection.astro (shared row presentation); frontend/src/admin/site-profile/admin/ProfileScreen.astro and frontend/src/admin/site-profile/admin/components/SiteProfilePage.astro (actual, empty and unavailable states); frontend/src/admin/site-profile/admin/controllers/displayController.ts (suggestionRenderer); frontend/src/admin/site-profile/admin/actions/save.ts (profile-only PUT); `frontend/src/site/route.ts` (the page drawing used by pageDrawingFailures for the shared list’s published-page indicators) · Spans: `frontend/src/admin/pages/admin`, `frontend/src/admin/site-profile/admin`, `frontend/src/pages/admin` · Verified by: `frontend/tests/admin/pages/admin/profile-pages.test.mjs` (complete ordered, nested editor links, draft and hidden galleries, staged and manual redraws, localized empty-site suggestions and profile-only saves); `frontend/tests/admin/pages/admin/seo-list.test.mjs` and `frontend/tests/admin/pages/admin/drawing-notices.test.mjs` (unchanged Pages indicators).

## Section cards

The admin's "Story: photo and words" section card is the first card set out this way; once the
operator is happy with it, every other section card follows the same order (DES-CRD-1). Each card
gains Look choices of its own over time, every one starting at "Same as site" (DES-CRD-2), so one
site can differ from another without either changing until its owner chooses.

Where each of the ten section cards stands (update this list whenever a card changes):

- Story: photo and words: set out, with Look (DES-CRD-1 to DES-CRD-5).
- Doors: set out, with Look: Doors position (DES-CRD-6, DES-CRD-7).
- Text, Call to action, Gallery strip, Scroll collection, Contact and visit, Link list, FAQ,
  Picture scenes: not yet set out.

### DES-CRD-1

**The story card reads top to bottom in one fixed order.**
The admin card for a "Story: photo and words" section MUST show, in this order: a top bar with the
section's number and kind ("2. Story: photo and words") and Move up, Move down and Delete; then
Picture; then Words (small label, heading, text); then Button (what it says, where it goes); then
Look (DES-CRD-2 to DES-CRD-4). Each part MUST have its name as a heading. The picture MUST be shown
large enough to see what it is, with Choose, Change and Remove next to it. A part the site's design
does not draw MUST be left out without changing the order of the rest. The card MUST NOT show
section IDs, template keys or other technical names.

*Why:* each kind of card was built on its own, with words first and the picture lower down,
buttons in different places and a "Section ID" no owner needs. The operator wants a card a person
can use without help: learn one, know them all.

Status: Current · Implemented by: `frontend/src/site/draws.ts` (sectionDraws supplies the capability filter); [storyCard.ts](../admin/pages/sections/admin/editor/storyCard.ts) (arrangeStoryBar, storyPart); [slot.ts](../admin/pages/sections/admin/editor/slot.ts) (slotEditorHtml, buildSlotEditors, readValues); [fields.ts](../admin/pages/sections/admin/editor/fields.ts) (imagePickerHtml); [slotLink.ts](../admin/pages/sections/admin/editor/slotLink.ts) (linkFieldHtml) · Spans: `frontend/src/admin/pages` · Verified by: `frontend/tests/admin/pages/admin/story-card.test.mjs` (compiled card, preview, omitted parts, picker, same-edit saves, reload and surrounding card order); `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (capability filtering, historical settings, legacy Home and per-story choices).

### DES-CRD-2

**Every look choice on the story card starts as "Same as site".**
Every choice under Look on the story card MUST offer "Same as site" first and MUST show it until
the owner picks something else; picking it again MUST put the section back to the site's look. A
choice MUST be saved with the section only when it is not "Same as site", MUST be kept when the
site is exported or published, and an import MUST NOT set it. A section whose choices are all "Same
as site" MUST draw exactly as before, byte for byte, on the site, in Preview and in exports.
Choices MUST change the site, Preview and exports alike, wherever Picture First draws the
section. "Same as site" means the drawing without a section override.

*Why:* the site's settings give the normal look; a card changes it for one section only when the
owner wants that section different, and can always undo it. Mary's approved pages must not move.

Status: Current · Implemented by: `frontend/src/site/read/sections.ts` `mapSections`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; frontend/src/admin/pages/sections/admin/editor/slot.ts (storyLook, readSectionSettings); backend/app/schemas/page_content/slot_section.py (SlotSection.compile_layout) · Spans: `frontend/src/admin/pages`, `backend/app/schemas/page_content` · Verified by: `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (independent choices, action, reset and reload); backend/tests/schemas/page_content/test_story_choices.py and backend/tests/services/cms_pages/test_story_choice_saves.py (strict enums, create, update, publish, reload and export); backend/tests/services/site_import/test_picture_first.py (test_import_omits_picture_split_even_after_template_validation); `frontend/tests/site/page-kinds/story-choices.test.mjs` (independent choices on content and contact templates, matched visitor, Preview and export URLs).

### DES-CRD-3

**The story card sets its own picture size and side.**
Look MUST offer "Picture size": Same as site, Half and half, Picture larger; and "Picture side":
Same as site, Left, Right. On sideways and laptop screens taller than 500 pixels, Half and half
MUST give the picture and its words equal widths; Picture larger MUST give the picture at least
three fifths of the width and let it fill up to nine tenths of the screen's height, so a tall
picture is visibly larger than with Same as site. Left and Right MUST put the picture on that side
whatever the section's place on the page; Same as site keeps the page's alternating sides. Phones,
tablets and short sideways screens MUST NOT change. This replaces the page setting "Pictures and
words" (DES-CNT-3): when built, a page saved with Half and half MUST draw the same as before, its
story sections each set to Half and half, and the page setting MUST no longer be offered.

*Why:* the page setting chose for every section at once, and its "Picture larger" left a tall
picture the same size, because the picture is held to 78% of the screen's height and the wider
column only added empty space. The choice belongs to each picture and its words.

Status: Current · Implemented by: `frontend/src/site/page-kinds/content/index.ts` `StorySection`; `frontend/src/site/page-kinds/content/story.ts` `sceneLookStyles`, `renderContentStory`; `frontend/src/site/read/sections.ts` `mapSections`; frontend/src/admin/pages/sections/admin/editor/slot.ts (storyLook), PageSectionsEditor.astro and editor/init.ts (read-only legacy page split) · Spans: `frontend/src/admin/pages` · Verified by: `frontend/tests/site/page-kinds/picture-split.test.mjs` (both positions and all size/side combinations, portrait height, neighboring track and legacy fallback at five viewports under both motion settings); `frontend/tests/admin/pages/admin/draws-editor.test.mjs` (per-story controls only in Picture First; preservation of the old page field); `frontend/tests/site/page-kinds/story-choices.test.mjs` (complete documents on both templates).

### DES-CRD-4

**The story card sets how its words look.**
Look MUST offer "Words line up": Same as site, Left, Centre; "Words size": Same as site, Smaller,
Normal, Larger; and "Words colour". Line up, size and colour MUST apply together to the small
label, heading, text and button wording of that section, on every screen. Words colour MUST show
Same as site, then one dot for each of the site's own colours, then "Other colour…", which opens a
colour picker. A colour picked there MUST be added to that site's dots on every story card, so it
can be used again in one click. When the chosen colour gives words less than 4.5 to 1 contrast
with what is behind them, the card MUST say so beside the choice and MUST still save it.

*Why:* the operator wants few options, but people like to change colours; the site's colours one
click away keep a site looking like one site, the picker is there when someone wants a colour of
their own, and the warning stops words nobody can read.

Status: Current · Implemented by: `frontend/src/site/read/sections.ts` `mapSections`; `frontend/src/site/page-kinds/content/index.ts` `StorySection`; `frontend/src/site/page-kinds/content/words.ts` `wordClasses`; `frontend/src/site/page-kinds/content/story.ts` `renderContentStory`; frontend/src/admin/pages/sections/admin/editor/slot.ts (storyLook, readSectionSettings) and storyColors.ts (site dots, native picker and contrast warning); frontend/src/admin/site-settings/core/storyPalette.ts (site palette and scene wall); backend/app/schemas/story_colors.py, site_config.py and page_content/slot_section.py (strict saved choices); backend/app/services/site_config/commands.py and _serializers.py (tenant settings writes and historical reads) · Spans: `frontend/src/admin/pages`, `frontend/src/admin/site-settings`, `backend/app/schemas`, `backend/app/services/site_config` · Verified by: `frontend/tests/site/page-kinds/story-words.test.mjs` (responsive wording and untouched neighbour, both templates and looks); `frontend/tests/admin/pages/admin/story-words.test.mjs` (compiled card, warning, save, reload and reused dots); `backend/tests/schemas/page_content/test_story_choices.py`, `backend/tests/services/cms_pages/test_story_choice_saves.py`, `backend/tests/services/site_config/test_story_words_colors.py` and `backend/tests/services/site_import/test_picture_first.py` (validation, publication, export, isolated site lists and importer omission).

### DES-CRD-5

**Black and white are always one click away.**
After the site's own colour dots, Words colour MUST always show a Black dot (`#000000`) and a White
dot (`#ffffff`), named so, even when none of the site's colours is black or white; a site colour
that is exactly black or white MUST NOT be shown twice. Picking one saves that exact colour.

*Why:* the operator asked for black words on Joyce's About page; the darkest dot was the site's
text colour, `#272727`, so the saved choice looked no different from before.

Status: Current · Implemented by: bindStoryColors (`frontend/src/admin/pages/sections/admin/editor/storyColors.ts`) adds missing Black and White dots after the normalized site palette; `frontend/src/site/page-kinds/content/words.ts` consumes the saved words_color unchanged · Spans: `frontend/src/admin/pages` · Verified by: `frontend/tests/admin/pages/admin/story-words.test.mjs` (compiled content and contact cards, phone and desktop dot order and colours, exact-match omission, warning, action saves, reload and reset without site writes).


### DES-CRD-6

**The doors card reads in the story card's order.**
The admin card for a Home's doors MUST follow DES-CRD-1: a top bar with the section's number and
kind ("1. Doors") and Move up, Move down and Delete; then Doors, one door after another, each with
its picture (shown large enough to see, with Choose, Change and Remove), title, button words and
where the button leads, and Add door, Move up, Move down and Remove for each door (one to four,
DES-HOM-2); then Look (DES-CRD-7). Each part MUST have its name as a heading, and the card MUST
NOT show section IDs, template keys or other technical names. Saving MUST keep every door as
before.

*Why:* the operator wants every card to read the same way; the doors card is the second, because
Joyce's site needs a Look choice on it.

Status: Current · Implemented by: `frontend/src/site/page-kinds/home/doors.ts` `renderDoorways`; frontend/src/admin/pages/sections/admin/editor/storyCard.ts (doorsLayout, arrangeStoryBar with the Doors kind) and editor/slot.ts (slotEditorHtml doors parts, large door pictures) · Spans: `frontend/src/admin/pages` · Verified by: `frontend/tests/admin/pages/admin/doorways-grid-editor.test.mjs` (bar "1. Doors" with Move up, Move down and Delete; headings Doors then Look; Choose, Change and Remove on each door; no technical names; every door kept across saves and reloads); `frontend/tests/admin/pages/admin/story-card.test.mjs` (story card unchanged).

### DES-CRD-7

**The doors card sets where the doors sit.**
Look MUST offer "Doors position": Same as site, Centre, Low, following DES-CRD-2. Same as site MUST
draw the doors exactly as today, just under the header. Centre MUST put the doors in the middle of
the space between the header and the bottom of the first screen, leaving equal space above their
pictures and below their buttons; Low MUST put them at the bottom of that space. Where the doors already fill the first screen, as on an upright or sideways phone, the
position MUST change nothing. The choice MUST be saved with that section only, so each site's doors
can sit differently, and MUST apply alike on the site, in Preview and in exports.

*Why:* Joyce's doors sit too close to the header; from pictures of all three at five screens on
2027-01-02 the operator chose Centre for Joyce and Same as site for Wendy. Centre first sat about
27 pixels high, centred above the hidden footer-links row that keeps the footer below the first
screen; the operator asked for equal space above and below at the same picture size.

Status: Current · Implemented by: `frontend/src/site/page-kinds/home/doors.ts` `doorsPosition`, `renderDoorways`; `frontend/src/site/route.ts` `renderSitePage`; frontend/src/admin/pages/sections/admin/editor/slot.ts (lookChoice "Doors position", readSectionSettings); backend/app/schemas/page_content/slot_section.py (SlotSection.compile_layout refuses any value but centre or low) · Spans: `frontend/src/admin/pages`, `backend/app/schemas` · Verified by: `frontend/tests/site/doors-position-screens.test.mjs` (Joyce's and Wendy's Homes: Same as site byte-identical and unclassed; Centre and Low move the doors on laptop and both tablets, Centre with equal space above the pictures and below the buttons within 2 pixels; on either phone nothing moves and Centre keeps the page height and footer position, at five viewports under both motion settings with no overflow; exports carry the choice); `frontend/tests/admin/pages/admin/doorways-grid-editor.test.mjs` (Same as site first, Centre and Low saved, kept on reload, Same as site stores nothing); backend/tests/services/cms_pages/test_doors_position.py (saved and read back, cleared, unknown values refused without change); `frontend/tests/site/site-fingerprints.test.mjs` and `frontend/tests/site/mary-fingerprint.test.mjs` (Joyce, Wendy and Mary unchanged).
## Picture First only

### DES-ONE-1

**Every site is drawn by Picture First.**
Every public page of every site MUST be drawn by Picture First: on the CMS, in the admin's Preview
of a page, for visitors who arrive through a demo link, in local demos, and in every export and
publish. A site MUST NOT be able to choose another design: the admin MUST NOT offer a "Page
designs" choice, and a new site, a signup, a starter or a demo site MUST be a Picture First site
from the start. A site saved before this rule, with any stored design value, MUST be drawn by
Picture First without the owner doing anything.

*Why:* the operator wants one way of drawing pages for the whole app. Two designs side by side made
the code hard to follow, and every new site still started on Classic.

Status: Current · Implemented by: `frontend/src/site/route.ts` (renderSitePage, unchanged portable drawing); frontend/src/admin/pages/public/pictureFirst.ts (pictureFirstResponse); frontend/src/admin/pages/admin/loadPreview.ts (private request-local page revision); frontend/src/admin/site-settings/core/identitySettings.ts (canonical form and read identity); backend/app/services/site_config/commands.py (normalized saves); backend/app/services/site_starters/apply.py (tenant-scoped creation); backend/app/services/export/builder.py (strict checking and 404 staging) · Spans: `frontend/src/admin`, `frontend/src/pages`, `backend/app` · Verified by: `frontend/tests/admin/pages/public/one-design.test.mjs` (complete Vite documents across settings and contexts), `frontend/tests/admin/pages/admin/one-design.test.mjs` (compiled framed Preview and settings action), `backend/tests/services/test_picture_first_creation.py` (starter families and generated demo drawings), `backend/tests/services/export/test_picture_first_export.py` (real local build and publish-ready files).

### DES-ONE-2

**The admin offers only what Picture First draws.**
Operators and owners MUST use the same drawing-aware controls, regardless of stored design. Section source, CSS and variant editors, unrestricted templates, the section builder and duplicate media editors MUST NOT be offered. Saving drawn fields MUST retain historical values that the editor does not offer. Login and signup MUST wear the FaberMax site's look (DES-APP-1, DES-APP-3), and authenticated Preview MUST use FaberMax's frame around the customer's own page. Preview embeds the complete request-local Picture First document without saving it.

*Why:* a control that does nothing on the site is a promise the admin cannot keep (DES-SET-4).

Status: Current · Implemented by: `frontend/src/site/draws.ts` (unchanged section capabilities); frontend/src/admin/pages/sections/admin/editor/picker.ts and slot.ts; frontend/src/admin/pages/templates/media/admin/json/readImageJson.ts; frontend/src/admin/site-settings/admin/forms/siteConfigForm.ts; backend/app/services/site_config/commands.py; frontend/src/layouts/AdminFrame.astro and admin/Mark.astro; frontend/src/admin/pages/admin/PreviewScreen.astro · Spans: `frontend/src/admin`, `frontend/src/layouts`, `frontend/src/pages`, `backend/app/services/site_config` · Verified by: `frontend/tests/admin/pages/admin/draws-editor.test.mjs`, `frontend/tests/admin/site-settings/settings-stage-notes.test.mjs`, `frontend/tests/admin/pages/admin/admin-boundary.test.mjs`, `backend/tests/services/site_config/test_editor_saves.py`.

### DES-ONE-3

**Only the Picture First visitor implementation remains.**
The previous visitor drawing and export implementation MUST be removed, including its styles,
motion, components, demo banners and tests. Picture First in `frontend/src/site/` is the only
visitor drawing; transport and export adapters stay outside the portable package. Publishing MUST
NOT depend on removed code or text. Each drawn section layout's definition MUST be kept (DES-ONE-7),
because it names the section's slots (photo, title, text, button), which the admin and Picture First
use. After the
removal, every page of Mary's site MUST draw and export byte for byte as before.

*Why:* the operator could not tell which code was Classic and which was Picture First; with
Classic gone, the visitor side is one folder.

Status: Current · Implemented by: `frontend/src/site/route.ts` (single portable drawing); frontend/src/pages/index.astro and dynamic visitor routes (terminal responses); backend/app/services/export/builder.py (explicit export route markers); frontend/src/layouts/BaseLayout.astro (admin frame) · Spans: `frontend/src/pages`, `frontend/src/admin`, `frontend/src/layouts`, `backend/app` · Verified by: `frontend/tests/admin/pages/public/pictureFirst.test.ts` "DES-ONE-3 all four visitor routes terminate at the Picture First adapter"; backend/tests/services/export/test_picture_first.py (staged dynamic paths); `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (compiled admin); `frontend/tests/site/mary-fingerprint.test.mjs` (complete Mary document and publish digests).

### DES-ONE-4

**The rules describe only Picture First.**
No rule in this spec MAY treat the removed renderer as a design a site can use, as the reference for what a
setting means, or as an exception: each clause that does MUST be rewritten or superseded in the
build that removes the matching code.

*Why:* many rules were written while sites moved over one at a time ("Classic unchanged", "as
Classic does"); once Classic is gone they would describe code that no longer exists.

Status: Current · Implemented by: `frontend/src/site/route.ts` (renderSitePage is the spec's sole drawing reference); frontend/src/site/designs.md (single-design rules and supersession records) · Spans: `frontend/tests` · Verified by: `frontend/tests/site/single-design.test.mjs` "DES-ONE-4 documents one design and keeps superseded rules as tombstones".

### DES-ONE-5

**The backend saves only what Picture First draws.**
Every page save MUST be checked against what Picture First draws, from the admin, Orion, the
importers and the scripts alike. A page's template MUST be home, content, contact or media; the
unchecked `custom` template MUST NOT exist. A page's sections MUST be slot sections whose layout
Picture First draws; the older section types (hero, image_link_text, content_hero, rich_text,
thumbnail_grid, contact_intro, contact_details, contact_form_block) MUST NOT be saved, and
Picture First MUST NOT keep code that draws them. The site settings MUST NOT hold a page design
choice; a stored value is ignored. A new Home, content or contact page MUST start with sections
Picture First draws. Every page of every live site MUST draw exactly as before.

*Why:* the visitor side was already one design (DES-ONE-1), but the backend still accepted and
started pages with Classic sections, so a save could make a page that answers 404. A query of the
live sites on 2026-12-31 found only Picture First sections, so nothing needs moving.

Status: Current · Implemented by: `frontend/src/site/read/sections.ts` `mapSections` (slot sections only; no older-type branches); `frontend/src/site/draws.ts` `sectionDraws` (no pictured-field condition); frontend/src/site/draws.json and backend/app/cms/picture_first_draws.json (rendering holds slot_section only; write.defaultSections starts empty); backend/app/schemas/page_content/home.py, content.py, contact.py (list[SlotSection]); backend/app/schemas/page_templates.py (no `custom` template); backend/app/services/cms_pages/commands.py (a stored page design is dropped); backend/app/services/cms_pages/_picture_sections.py and frontend/src/admin/pages/sections/core/pictureSections.ts (older types count zero) · Spans: `backend/app/schemas`, `backend/app/services/cms_pages`, `backend/app/cms`, `frontend/src/admin/pages` · Verified by: `frontend/tests/site/route.test.ts` "DES-ONE-5: an older section type is not drawn"; backend/tests/api/endpoints/admin/cms_pages/test_create_content.py (every older type refused); backend/tests/services/cms_pages/test_draw_policy.py (older sections refused, a stored one kept as it was); backend/tests/api/endpoints/admin/test_page_templates.py (no custom template, slot sections only); backend/tests/services/cms_pages/test_picture_sections.py (older types count zero; shared counts match the frontend); backend/tests/schemas/page_content/test_known_content.py (no starter sections); `frontend/tests/site/mary-fingerprint.test.mjs` (every Mary page draws exactly as before).

### DES-ONE-6

**Only the Picture First builders remain.**
The backend MUST NOT keep code that builds pages Picture First cannot draw: the six site
starters and the script and import options that apply them (`apply_starter.py`, `--starter`,
`--orion`, `--outline`, `--galleries-as-series`), Orion's site organizer, the folder import
(`--folder`), the import modules only those use, the design families other than the palette the
import look reads, the Blueprint and roofing demos, the redesign preview
(`preview_site_import.py`), and the section builder and template gallery scripts. The
Squarespace and saved-copy imports, copying a site already in FaberMax (IMP-CPY-1) and content
files (`apply_site_content.py`) MUST keep working unchanged.

*Why:* these builders made Classic pages; DES-ONE-1 promised a starter or demo site would be Picture
First from the start, and they never were. Wendy, the last folder import, is now copied instead.

Status: Planned · Partial evidence: every builder named was removed in #183, and the Squarespace import, copying (IMP-CPY-1) and content files still pass their tests; the docs map has no TypeScript implementer to record for a backend-only removal.

### DES-ONE-7

**The section library holds only layouts Picture First draws.**
The built-in section library, which the admin and Orion choose from, MUST hold only the layouts
Picture First draws (those in `draws.json`). Every other layout definition MUST be removed, with
the content scenes only those layouts used. This narrows DES-ONE-3, which kept every layout
definition for its slot names. The "classic" look mood is a style word and stays.

*Why:* a layout the admin or Orion can choose but Picture First cannot draw is the same broken
promise as DES-ONE-2; most of the library was written for Classic.

Status: Current · Implemented by: frontend/src/admin/pages/sections/core/slotSection.ts (slotSectionWithLayouts, built-in layouts only); `frontend/src/site/draws.ts` (the drawn layouts the library matches); backend/app/cms/slot_layouts/builtin.py (BUILTIN_LAYOUTS, the ten drawn layouts); backend/app/schemas/page_content/slot_section.py (SlotLayoutKey, no custom layout); backend/app/cms/scenes.py; backend/app/cms/picture_first_draws.json and frontend/src/site/draws.json (no opaque custom layouts); backend/app/services/cms_pages/_draw_policy.py; frontend/src/admin/pages/sections/admin/PageSectionsEditor.astro · Spans: `backend/app/cms`, `backend/app/schemas`, `backend/app/services/cms_pages`, `frontend/src/admin/pages`, `orion/workflows` · Verified by: backend/tests/schemas/page_content/test_slot_section_keys.py (library = saved keys = draws.json layouts); backend/tests/schemas/page_content/test_slot_section.py (custom and removed layouts refused); backend/tests/api/endpoints/admin/cms_pages/test_create_content.py and test_update_content.py (refused on create and update, even for an operator, page unchanged); backend/tests/api/endpoints/admin/test_slot_layouts.py (the editor's list); `frontend/tests/site/mary-fingerprint.test.mjs` (Mary unchanged).

## Where things live

### DES-ORG-1

**The frontend has two sides: site/ and admin/.**
Everything a visitor sees MUST be drawn from `frontend/src/site/`, and every screen an owner
or operator uses MUST live in
`frontend/src/admin/`. Code in `site/` MUST NOT import anything at runtime from `admin/`
(type-only CMS imports follow DES-PKG-1). The admin MAY read the drawing's shared lists, `draws.json` and `fonts.json`.
`frontend/src/pages/` keeps its name, because Astro needs it for web addresses; its files only
connect an address to `site/` or `admin/`. These rules (`designs.md`) belong in `site/` with the
code. Every visitor page, picture and export of Mary's site MUST stay byte for byte the same
through the move.

*Why:* the operator could not tell where a page is built. One folder for the site and one for the
admin, each named for what it is, makes that obvious.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; [HomeScreen.astro](../admin/home/admin/HomeScreen.astro) and [loadPreview.ts](../admin/pages/admin/loadPreview.ts) serve the Astro admin routes · Spans: `frontend/src/admin`, `frontend/src/pages` · Verified by: `frontend/tests/organization/admin-groups.test.mjs` "DES-ORG-1: admin screen routes delegate to the owning group"; `frontend/tests/site/package.test.ts` "DES-ORG-1: site imports and re-exports outside the drawing are type-only"; `frontend/tests/site/mary-fingerprint.test.mjs` "DES-ORG-5: Mary visitor pages and complete publish artifact".

### DES-ORG-2

**Folders in site/ say what they draw.**
`site/` MUST be organised as: `read/` (turning CMS data into the drawing's own types:
`cms.ts`, `sections.ts`, the photo and gallery readers), `route.ts` (which kind of page an
address is), `page-kinds/` (home, gallery, picture, story, contact, not found), `parts/`
(header, menu, footer, look), `style/` (CSS), `motion/` and `screens/`. A file MUST NOT exist
only to pass on another file's exports; callers import the real file.

*Why:* "templates" meant both the drawing and the admin editors, and "skin" did not say it was
the CSS.

Status: Current · Implemented by: `frontend/src/site/route.ts` `renderSitePage`; `frontend/src/site/read/cms.ts` `fromCms`; `frontend/src/site/page-kinds/home/index.ts` `renderHome`; `frontend/src/site/style/index.ts` `pictureFirst` · Verified by: `frontend/tests/site/package.test.ts` "DES-ORG-2: route, readers and renderers live in named site folders" and "DES-ORG-2: site modules are implementations, not forwarding files".

### DES-ORG-3

**Folders in admin/ match the tiles on admin Home.**
`admin/` MUST have one folder per admin Home tile, named after it: `site-profile/`,
`site-settings/`, `media/`, `pages/`, `header/` (header navigation and menu together),
`footer/` and `publish/` (with the custom domain card in
`publish/domain/`). The screens that are not tiles get `home/` (the tiles themselves),
`site-list/` (the operator's list of sites and demo links), `orion/` and `i18n/`. Each folder
keeps the `admin/`, `core/` and `public/` shape. Folder names MUST use lower case with hyphens.

*Why:* the operator finds code by the screen it belongs to; the folder should carry the screen's
name.

Status: Current · Implemented by: `frontend/src/admin/home/tiles.ts` `homeTiles`; [SiteListScreen.astro](../admin/site-list/admin/SiteListScreen.astro) shows the demo links and [PublishScreen.astro](../admin/publish/admin/PublishScreen.astro) includes the domain card · Spans: `frontend/src/admin` · Verified by: `frontend/tests/organization/admin-groups.test.mjs` "DES-ORG-3: tile folders own the screens and keep lower-case directory names"; `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` "authenticated screens, Preview and complete visitor documents".

### DES-ORG-4

**No dead code.**
A frontend file that nothing imports MUST be removed (today
`pages/templates/admin/components/LayoutCardSelect.astro` and `pages/templates/media/layouts.ts`).
An admin editor for a section type that Picture First never draws MUST be removed; the saved
sections keep their data and stay read-only, as DES-ONE-2 requires.

*Why:* leftover code from the retired design looks live and sends a reader the wrong way.

Status: Current · Implemented by: `frontend/src/site/draws.ts` (sectionDraws checks the capability table); [cards.ts](../admin/pages/sections/admin/editor/cards.ts) selects fields or an opaque card; [read.ts](../admin/pages/sections/admin/editor/read.ts) returns the opaque section without rebuilding its content · Spans: `frontend/src/admin/pages`, `frontend/tests` · Verified by: `frontend/tests/organization/no-dead-files.test.mjs` (complete import inventory and reachability probes); `frontend/tests/admin/pages/admin/legacy-sections.test.mjs` (read-only cards and save/reload through the update action); backend/tests/services/cms_pages/test_draw_policy.py (stored typed sections through owner PATCH and GET).

### DES-ORG-5

**One living drawing check instead of frozen copies.**
Tests MUST NOT keep frozen copies of the drawing code, and MUST NOT require it to stay identical to an
earlier version. One test MUST compare Mary's drawn pages, pictures and export with a saved
fingerprint. Joyce's and Wendy's approved sites (`joycerobins`, `wendyfostercreative`) MUST be
held the same way, each drawn from a copy of its live data with its real header and footer, so a
change made for one site is caught wherever it reaches another. A deliberate design change
refreshes the affected fingerprints with one named command each (`npm run mary:fingerprint`,
`npm run site:fingerprint <name>`), in the same commit as the change. Byte-for-byte proof that a
change leaves these sites alone is made against their fingerprints.

*Why:* each build added a frozen copy to prove nothing changed, and together they block every
later design change, such as making story words solid. Joyce's and Wendy's were added on 2027-01-02, before
giving sections their own options, so one site's corrections cannot move another.

Status: Current · Implemented by: frontend/tests/support/mary-fingerprint.mjs (drawFingerprint builds and inventories the fixture); `frontend/src/site/route.ts` (renderSitePage supplies the actual drawing) · Spans: `frontend/tests`, `backend/app/services/export` · Verified by: `frontend/tests/site/mary-fingerprint.test.mjs` "DES-ORG-5: Mary visitor pages and complete publish artifact"; `frontend/tests/site/site-fingerprints.test.mjs` "DES-ORG-5: joycerobins visitor pages and complete publish artifact" and the same for wendyfostercreative (fixtures converted from the live rows through the backend's public queries; a changed door title fails both the page and its export).

### DES-ORG-6

**READMEs are maps.**
Every README under `frontend/src/` MUST say, in a short table, what each file or folder is for
and what calls what. READMEs MUST NOT hold test reports or build histories. A clause in
`designs.md` MUST state the rule and its reason; evidence stays in its Status line and history in
`clause-index.md`.

*Why:* the operator reads the READMEs to find their way, and today they read like build logs.

Status: Current · Policy · Implemented by: the [frontend source maps](../README.md), including the [Picture First map](README.md), and the [grouped test map](../../tests/README.md) · Verified by: review

## The FaberMax app's look

### DES-APP-1

**Login and signup wear the FaberMax site's header and footer.**
The login page (`/admin/auth`, reached from `/login`) and the signup page (`/signup`) MUST be
drawn inside the FaberMax site's own header and footer, with the same site drawing as its Home
(`frontend/src/site/route.ts`), in that site's colours, fonts and logo, with the form between
them. The FaberMax site is the default site (`CMS_DEFAULT_SITE`); its settings MUST be used
whichever site's address a person signs in from, and no other site's settings MAY change these
pages. A header link to the login page MUST show as the current page there. Signup is by invite,
so the header MUST NOT gain a signup link from this rule.

*Why:* the operator wants one look for FaberMax, changed in one place: the FaberMax site's own
admin, which only the operator can edit.

Status: Current · Implemented by: `frontend/src/site/app-frame.ts` `renderAppFrame` (the site's sharedHeader, sharedFooter and own look around the screen's main; a login link counts as current); `frontend/src/admin/home/appLook.ts` `loadAppLook` `appSiteFrame`; frontend/src/layouts/AdminFrame.astro (siteFrame, from LoginScreen and SignupScreen); backend/app/api/endpoints/public/app_look.py (get_app_look: the default site on every address, published pages only) · Spans: `frontend/src/site`, `frontend/src/layouts`, `frontend/src/admin/home`, `backend/app/api` · Verified by: `frontend/tests/site/app-frame.test.ts` (FaberMax's saved settings: the same header and footer as its Pricing page, Log in current in both menus, an `/admin/auth` link current, no signup link, prefixed addresses and logo); `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` "login and signup wear the FaberMax site, the admin its look, and both fall back" (compiled app: one header on three site addresses, unchanged forms, none of the edited site's colours); `backend/tests/api/endpoints/public/test_app_look.py` (every address and the customer's own owner get FaberMax's look; drafts never; `CMS_DEFAULT_SITE` picks it); `backend/tests/api/test_routers.py` (the route never follows the address).

### DES-APP-2

**The admin takes the FaberMax look and keeps its own bar.**
Every admin screen MUST use the FaberMax site's colours, fonts and logo (its logo, or the word
"FaberMax" when it has none) in place of the fixed default theme. The admin's working bar (the
site being edited, the screens, Log out) MUST stay an admin bar and MUST NOT show the FaberMax
site's menu. Preview of a customer's page MUST still show that customer's own header, footer and
look.

*Why:* the admin is FaberMax's app for every site, so it wears FaberMax's look, but its bar has
work to do that a site menu would get in the way of.

Status: Current · Implemented by: `frontend/src/admin/home/appLook.ts` `appAdminLook` (the FaberMax site's resolved theme and logo); frontend/src/layouts/BaseLayout.astro and frontend/src/layouts/AdminFrame.astro (theme variables, fonts, motion and pictures); frontend/src/layouts/admin/Mark.astro (logo or word) · Spans: `frontend/src/layouts`, `frontend/src/admin/home` · Verified by: `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (every authenticated screen on three differently themed sites carries FaberMax's colours, the logo as the mark on an admin screen and Preview's bar, Preview still the customer's own drawing); `frontend/tests/admin/pages/admin/profile-pages.test.mjs` (translated mark unchanged).

### DES-APP-3

**Signing in never depends on the look.**
If the FaberMax site's settings cannot be read, or its header or footer cannot be drawn, the login
and signup pages MUST still work, shown in a plain frame (a thin bar with "FaberMax" and the form),
and the admin MUST use the fixed default theme. The failure MUST be logged, and the next request
MUST try the FaberMax look again.

*Why:* a deploy, a database hiccup or a bad saved setting must never lock anyone, the operator
included, out of signing in to fix it.

Status: Current · Implemented by: `frontend/src/admin/home/appLook.ts` `readAppLook` `appAdminLook` `appSiteFrame` (short timeout, checked answer, each failure logged as one [app look] line, nothing kept between requests); frontend/src/layouts/AdminFrame.astro (plain bar and fixed theme) · Spans: `frontend/src/layouts`, `frontend/src/admin/home`, `backend/app/api` · Verified by: `frontend/tests/admin/pages/admin/admin-boundary.test.mjs` (a missing, slow or undrawable look still gives working login and signup forms in the plain frame and the fixed theme, logs one line each, and the next request draws the look again); `frontend/tests/site/app-frame.test.ts` (undrawable settings throw for the caller); `backend/tests/api/endpoints/public/test_app_look.py` (no site, or a `CMS_DEFAULT_SITE` naming none, answers 404 and creates nothing).
