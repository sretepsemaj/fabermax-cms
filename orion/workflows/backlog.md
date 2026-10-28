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

- **Animations in slot sections.** The layout CSS allows transitions and
  transforms but not @keyframes yet: keyframe names need scoping per
  section, and every animation must stop under prefers-reduced-motion.
  2026-10-28.

- **Friendlier layout error messages.** A refused layout shows the raw
  validation text ("Page content does not fit its template:
  content.sections.2.slot_section: Value error, ..."). Operators can read
  it; when the section builder agent writes layouts, it should get the
  same reasons in a cleaner form. 2026-10-28.

## Housekeeping

- **orion/README.md points at folders that do not exist** (task-tiers,
  safety, run-logs, rubrics). Add them or fix the README when the agent
  contracts are written. 2026-10-28.
- **Frontend logic has no tests.** The project tests are Python only, so
  menu groups, the scale and similar frontend code are checked by static
  builds and screenshots. Consider a small test runner for pure
  TypeScript functions. 2026-10-28.
