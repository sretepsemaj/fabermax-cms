---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/

**Status:** Current
**Spec:** [Five-screen page designs](../designs.md)

DES-GAL-3/4: nonempty published two-part galleries offer a still `/all` grid and accessible
outline-only SVG view switches in `pictureFirst.sharedHeader`, outside Menu. The raw eligibility helper also feeds visitor and export routing, so broken
pictures fail explicitly. Legacy picture slug `all` is retained in the library, but the grid
wins that address; it has no separately routed picture page. Shared screen, stylesheet and motion
behavior is unchanged; `parts/header/index.ts` handles the optional third header argument. Gallery/grid
styles are local. Gallery and picture enquiries are removed; their renderers retain ignored
optional `askUrl` slots before unchanged `currentPath`/`options` slots. The site router passes
`undefined` and no longer computes a contact destination. Focused gallery-all tests cover
five screens, both motion/colour preferences and JavaScript on/off. Updated gallery/grid/picture
fingerprints also compare complete preserved-base documents after only exact switch/enquiry
removal, with separate complete script comparisons.

Own Look (`applyOwnLook`) is a single additive style element after the original styles.
Absent/default Look never enters it. Seven palette values are restricted to hex colours;
unlisted fonts never reach CSS. `fonts.json` is the one authoritative catalogue; backend
`services/site_config/sync_fonts.py` mechanically mirrors it into a packaged JSON resource,
with parity tests. Optional `aliases` recognize exact existing system stacks from the
production template-check themes: `Georgia, "DejaVu Serif", serif` resolves to Georgia;
`"Helvetica Neue", Arial, "DejaVu Sans", sans-serif` resolves to Arial. These are aliases of
existing choices, not additional families or arbitrary fallback-list parsing. Own Look emits
only the catalogue's canonical stack; Classic keeps its saved stack unchanged.
Admin selectors use the designs wrapper, not Classic's font-loading code.
Fonts and original per-family licences live in `frontend/public/fonts/`; published pages and
exports use only local URLs. See that folder's README for acquisition, weights and provenance.

Header geometry and lettering now follow the saved controls for either look. The six Classic
layouts select split, adjacent lanes, centred brand row, centred stack, page-gutter split or
prominent brand with a last menu action. The explicit `picture-first` choice can preserve
the old responsive header; see the operator instructions in the backend README. Brand sm/md/lg/xl = 1/1.25/1.5/1.75rem;
normal/medium/semibold/bold = 400/500/600/700; narrow/normal/wide spacing = -.01/0/.08em;
tight/normal/wide link gaps = 12/20/32px. Nav size sm/md/lg = .875/1/1.125rem.
Brand case is always none; menu none retains the supplied words. Home adds the same native
Menu header without changing slide data, motion scripts, pictures or action destination.
Live/preview draws load header settings for either look; the export checker and build use snapshot header_nav.

Portable Picture First package, including `renderMediaPiece`, `MediaPieceContent`,
`pieceNeighbours` and `mediaPieceTemplate` in templates/media; `Piece` includes an
optional readonly description. Picture page styling is isolated in skin/Piece.css.ts.

Portable Picture First package; the public response adapter now consumes it for every site. `renderSitePage` maps published CMS pages and gallery pieces, reporting unsupported data with the portable kind: classic result and absent paths as not_found. For ordinary visitors the public adapter interprets the former as failure recovery (kept copy or Picture First 404), never as Classic; the latter is a direct Picture First 404, even if a stale copy exists. Demo/admin-preview/prerender/export paths do not access copies. Real visitor snapshot exports now fail closed under DES-ALL-4, through a shared helper outside this portable package; a deliberately staged Picture First 404 remains in the final static repo. Demo and Preview use the same renderer, with no copy reads, writes or Classic fallback. `templates/not-found.ts` uses existing chrome, optional loaded pages and footer settings without media or I/O. It does not inspect page_design or activate a site. Callers own image and site-address callbacks. Home accepts one to six Featured gallery pieces or one to twelve explicitly selected own photos; `featuredPieces` selection and complete default documents are unchanged. Own Photos are resolved separately, never added to the gallery library. Empty categories retain their title choice and introduction; every published child remains in menu order, with a name-only link when it has no cover.

DES-ALL-3: draws.json is the common capability description, loaded by portable imports and mirrored byte-for-byte for backend writes. sections.ts and site.ts consume its compatibility tables only; public inputs are never pruned. Admin projections recursively omit undrawn editable values, while unsupported sections stay opaque/read-only. The backend checks raw values before compilation, grandfathering only saved violation occurrences and existing Home choices, not repairing stored content. Defaults and transport exceptions are explicit in the JSON. Evidence: draws.test.ts compares every successful Mary page/picture document with the frozen e3a32c75 reference and checks mirror parity; existing compatibility goldens remain untouched.

Section mapping reads saved values, never slot HTML/CSS/tree. Story pictures and text draw in any saved order on content/contact pages. Natural picture-then-text pages retain complete base bytes; a fifth story picture and unrelated invalid content still fail explicitly. Admin/backend enforcement counts scene parts and supported photo sections, never contact photos; legacy over-limit pages may save without increasing their count. Page photos use a copied library and collision-free local IDs. `MappingError` denotes data incompatibility and carries optional page path, one-based CMS section position, saved section ID and explicit reason code; renderer and callback failures propagate. Technical messages and compatibility reason strings are unchanged. `ownerFailureMessage` supplies portable plain corrective guidance with an optional admin label, separately from technical data. Nested validators attach saved context without parsing English messages. SEO titles are selected separately from content headings. Optional PageHead and href context is forwarded to all renderers. Saved picture scenes, FAQ and CTA values now map without invented headings; gallery labels use the matching published media page. Blank descriptions are omitted.

Executed evidence (not proposed): from `frontend/tests`, `node --test` with named files
`designs/picture-first/mary-live.test.ts`,
`designs/picture-first/templates/mary-details.test.ts`,
`features/pages/public/pictureFirst-admin-bar.test.ts`, and
`designs/picture-first/mary-live-screens.test.ts` passed. The last uses real Chromium,
local immutable Mary assets, five exact sizes and both motion settings, including below-fold content.
The adapter tests exercise the actual public adapter outside this portable source root.
Independent acceptance also passed exact legacy HTML comparisons, adapter integration,
local-image screen checks and Astro check (zero errors). No site was activated.

Content reading (DES-SUB-1, DES-CNT-1, DES-CNT-2, DES-SID-1): executed
`content-reading.test.ts` and `content-reading-screens.test.ts` under
`frontend/tests/designs/picture-first/` prove the proposed About/Contact/Selected press split,
parent navigation, exact prose and links, readable year columns, shortened opaque scenes,
short headers, five screens with both motion settings, and no-script reachability. The tests
clone the immutable live fixture; production mapping never moves data or removes the stopgap CTA.
Independent acceptance repeated navigation, press destinations, short headers and dense
phone-turned/laptop scroll checks and passed. Focused content/mapping/header/package/stylesheet,
motion and compatibility tests passed, as did Astro check with zero errors, in temporary copies.
The compatibility test preserves pre-edit markup/content/scripts separately from reviewed
shared stylesheet changes. Baseline provenance was verified despite the dangling `.git`
reference: reconstructing the saved pre-edit snapshot produced Git tree
`32e0060d1ac1db5b61fc919e331b840d422b7b71`, exactly the tree for `2d479fb`
in the supplied FAS context. Its existing complete-document goldens also passed.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `fonts.json` | Current | — | Authoritative licensed local font catalogue |
| `fonts.ts` | Current | DES-LOOK-2 | Catalogue import and public lookup bound to the Look part's resolver |
| `look.ts` | Current | — | Compatibility exports for the look and header parts |
| `gallery.ts` | Current | DES-GAL-3 | Shared raw-picture eligibility and published leaf-gallery grid address resolution/enumeration |
| `draws.json` | Current | — | Shared nested capability data: new-write policy separate from unchanged rendering compatibility; byte mirror in backend/app/cms |
| `draws.ts` | Current | DES-ALL-3, DES-CRD-1, DES-GAL-5, DES-HOM-2, DES-ONE-2, DES-SET-4 | Portable accessors and recursive admin-only projections |
| `failure.ts` | Current | DES-ALL-2, DES-ALL-4 | Portable owner sentences for structured mapping failures and generic unknown errors |
| `public-head.ts` | Current | — | Pure public metadata precedence, pieces and canonical passthrough |
| `site.ts` | Current | DES-ADM-1, DES-ADM-4, DES-ALL-2..3, DES-CON-2, DES-GAL-1..3, DES-GAL-5, DES-HOM-1..2, DES-LOOK-1, DES-LOOK-3, DES-MAP-1, DES-ONE-1, DES-ONE-3..4, DES-PCE-2, DES-PRT-2, DES-SUB-1, DES-TTL-1 | renderSitePage portable routing, content/contact picture split, collection-aware galleries, explicit fallbacks and SEO title precedence |
| `admin-bar.ts` | Current | DES-ADM-2..3, DES-SWT-3 | Pure escaped member bar markup and scoped styles; adapter owns eligibility |
| `sections.ts` | Current | DES-ALL-2..3, DES-CON-1..2, DES-CRD-2..4, DES-MAP-2, DES-ORD-1 | Saved section values including per-story picture size, side and word settings, ordered text/links/contact details, typed sections and compatibility checks |
| `home-photos.ts` | Current | DES-ALL-2, DES-HOM-1 | Strict first-strip own Home photo resolution without gallery eligibility or mutation |
| `page-photos.ts` | Current | DES-ALL-2, DES-MAP-3 | Isolated pagePhotos resolution, dimensions and alt priority; MappingError |
| `cms.ts` | Current | DES-CMS-1..3, DES-GAL-3, DES-TPL-5 | Translate public CMS data, preserve nonblank descriptions and select Featured pictures |
| `library.ts` | Current | DES-CMS-3, DES-PKG-1, DES-TPL-2, DES-TPL-5 | Portable picture and document types |
| [parts/](parts/README.md) | Current | DES | [Header](parts/header/README.md), [Footer](parts/footer/README.md), [Menu](parts/menu/README.md) and [Look](parts/look/README.md) |
| [motion/](motion/README.md) | Current | DES | Pure curves and standalone browser drivers |
| [screens/](screens/README.md) | Current | DES | Five-screen registry, resolution and style checks |
| [skin/](skin/README.md) | Current | DES | CSS assembly, tokens and compatibility chrome references |
| [templates/](templates/README.md) | Current | DES | Page renderers and content contracts |
