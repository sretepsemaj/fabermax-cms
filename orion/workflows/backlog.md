---
kind: reference
domain: none
status: current
---

# Backlog

Things to fix or build later, so they are not forgotten and do not pull
work away from what is in progress. Add an item when it comes up; remove
it in the PR that does it. Plans with milestones (agent-sections-plan.md,
migration-plan.md) stay the place for big work; this is for the rest.

Each item: what is wrong or wanted, then where it came from.

## Bugs

- **The piece page shows "Tags: sold".** The import tags sold-out pieces
  "sold" and the piece page lists tags. Either hide tags on piece pages or
  stop showing that one. Joyce's site, 2026-10-28.
- **Orion setup can reset the text and spacing choices.** Some Orion flows
  save the whole theme at once without the new scale, which then reads as
  standard again. Fix when Orion learns the design system (agent-sections
  S4). Found while building S2a, 2026-10-28.

- **Section links accept any address, including javascript:.** The
  existing sections' buttons and links (SectionAction.href) are not
  checked; only admins edit pages, but a `javascript:` link would run in
  visitors' browsers. Slot sections already allow only /, #, https://,
  mailto: and tel:; apply the same rule to SectionAction. Found while
  building S3a, 2026-10-28.

## Importer

- **Extra product photos are left out.** 12 of Joyce's pieces have more
  than one photo; only the main one comes over. Needs several photos per
  piece (agent-sections S6). 2026-10-28.
- **Squarespace menu folders.** A site with menu folders should keep
  them as groups with the owner's names, instead of the "Collections"
  placeholder. Do it with the first site that has folders. 2026-10-28.
- **Home page text copied as-is.** "PLEASE CLICK HERE" and similar layout
  text from the old site becomes the home page text. A job for the
  migration architect (Orion), or a rule that flags link-only lines.
  2026-10-28.
- **Piece addresses: collection, category, title.** The importer files
  every piece under the category "pieces" (/necklaces/pieces/<slug>);
  Wendy's site, set up by hand, has no such segment. Wanted:
  /jewelry/necklaces/<piece title>, with "jewelry" as the collection and
  each Squarespace collection as a category. Gallery pages then filter by
  category and live at two-part addresses (/jewelry/necklaces). Fix the
  importer, then Joyce's 188 pieces once, before her site is published
  (so no redirects are needed for these addresses). 2026-10-29.
- **Redirects from the old site's addresses.** At the domain switch, every
  old Squarespace address (joycerobins.com/necklaces/<slug>) should lead to
  its new page, so bookmarks, Pinterest pins and search results keep
  working. The importer knows each old address and where it went, so the
  export can write a small redirect page at each one, on for every
  migration. Goes with migration-plan M2 and M6. 2026-10-29.
- **Links inside paragraphs are lost.** The importer keeps a paragraph's
  words but not the links in it: Mary's About says "( full bio )
  (selected press)" with nothing to click. Linked documents (PDFs) are
  kept and listed since feat/import-linked-files; links to pages and
  other sites inside text need the text field to hold links first.
  2026-10-29.
- **Stored documents have no place in the admin.** Imported PDFs live
  under media/sites/<id>/files/ and are reached only through the page
  that links to them: they cannot be listed, replaced or uploaded by
  hand. A Files card, or documents in the media library. 2026-10-29.

- **Photos need a medium size.** Every photo is stored at up to 1600px and
  as a 400px thumbnail; grids and cards show the full size because 400px
  looks soft on phone and laptop screens (2-3x). A medium size (about
  800px) would make galleries several times lighter (Mary's Landscapes
  gallery is 8.4 MB for 70 pastels). Needs: the size in image processing,
  a column for it, re-making it for every stored photo, and srcset on
  cards. 2026-10-30.

## Admin

- **Site settings as a hub.** Site settings becomes a directory of cards
  (identity, colors, text and spacing, menu, header, footer, domain,
  publish, style guide), each opening its own page and showing a short
  summary; cards for settings that live elsewhere link there. Planned as
  agent-sections S2d. 2026-10-28.
- **Text and spacing page with a live preview** of each page type
  (gallery card, piece page, text section) and "Reset to standard".
  Part of S2d. 2026-10-28.
- **Per-page text overrides.** A page that should differ from the site's
  text settings ("larger headings here") sets that in its own page
  settings; the global scale stays the default. 2026-10-28.
- **The Menu card on its own screen** (/admin/pages/menu) once the Pages
  screen is decluttered, or when the menu gains links and icons.
  2026-10-28.
- **Menu items that are not pages** (links to other sites, icons in
  dropdowns), with the header redesign. 2026-10-28.
- **Header and footer styles, like page templates.** A "Choose a style"
  card first on the Header and Footer screens: flip through whole header
  (or footer) styles, the way sections choose a template and a look, then
  fine-tune in the cards below. Styles come in pairs, so a header and
  footer can match, and later tie to the site's look. The screens leave
  the top spot free for it. 2026-10-31.

- **Animations in slot sections.** The layout CSS allows transitions and
  transforms but not @keyframes yet: keyframe names need scoping per
  section, and every animation must stop under prefers-reduced-motion.
  2026-10-28.

- **Friendlier layout error messages.** A refused layout shows the raw
  validation text ("Page content does not fit its template:
  content.sections.2.slot_section: Value error, ..."). Operators can read
  it; when the section builder agent writes layouts, it should get the
  same reasons in a cleaner form. 2026-10-28.

- **A long site name is cut off in the header** ("Mary Silver…") when the
  menu has many items. The name should win over the menu: wrap the menu,
  or fold it sooner into the phone menu. Seen on the Mary Silverwood
  import, 2026-10-30.
- **"Apply" and "Save changes" in Site settings are easy to mix up.**
  The style card's Apply only previews; the save button sits apart, under
  the identity card. Pressing Apply and leaving loses the change. Part of
  the Site settings hub (S2d): one clear save per card. 2026-10-30.
- **The image picker shows only the 24 newest images.** Picking one of
  Joyce's 200 pieces for a section (or for Orion) means it must be among
  the newest. Needs paging or a search, and filtering by collection.
  2026-10-29.
- **One-button Publish.** Publish builds and pushes in one click, instead
  of Build then Publish. 2026-10-31.
- **Hosting on Cloudflare Pages.** Cloudflare Pages reads the same GitHub
  repository, so Publish does not change; the site gets faster worldwide,
  and every branch gets its own preview link (the sales preview idea).
  Moving a domain's records to Cloudflare must leave email (MX) records
  exactly as they are. 2026-10-31.

## Sales

- **A private preview link to pitch a business.** The selling flow: pick a
  business with a dated site; import it (organised and modernised) into a
  private site; email them a link where they can click around their new
  site, with a before and after picture and the price; if they say yes,
  invite them as owner, take payment (invoices at first), connect their
  domain and publish; if not, switch the link off and delete the site.
  Today a customer site can only be seen by its members, so needed: a
  secret, unguessable link per site that shows it read-only with no login,
  hidden from search engines (noindex), expiring (about 30 days), that can
  be switched off, with a small bar "Preview made for <business>, not public
  yet". Only for the owner being pitched (their content); cold email
  follows CAN-SPAM (who we are, honest, easy "no thanks"). Same as step 6
  of template-library.md, the sales preview. Proposed to build before the
  template modernisation, so pitching can start. 2026-10-30.

## Search (SEO)

- **An SEO pass by an agent.** Owners skip this work; an agent can do it
  every time: a title and one-line description per page and piece, alt
  text on every photo, one main heading per page in order, a sitemap, and
  structured data (product, artist, place). Start with an audit of what
  FaberMax pages produce today, then a pre-publish check that lists what
  is missing. 2026-10-29.

## Housekeeping

- **orion/README.md points at folders that do not exist** (task-tiers,
  safety, run-logs, rubrics). Add them or fix the README when the agent
  contracts are written. 2026-10-28.
- **Frontend logic has no tests.** The project tests are Python only, so
  menu groups, the scale and similar frontend code are checked by static
  builds and screenshots. Consider a small test runner for pure
  TypeScript functions. 2026-10-28.
