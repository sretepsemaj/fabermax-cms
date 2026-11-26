---
kind: reference
domain: none
status: current
---

# Roofline Studio: the fictional roofing demonstration

The original fictional example is retained. The user subsequently requested
an actual-data experiment; the currently served preview on port 8787 is
that source-based version. See [private-web-import.md](private-web-import.md).
The fictional build can still be viewed separately using its saved output.

Status: built and reviewed locally on `feat/coordinated-design-starters`.
Nothing was imported from Rocky Mountain Roofing, deployed to a public
host, or added to a customer database.

## What is built

Seven complete demonstration pages using the actual FaberMax page schemas,
section renderer, header, footer and theme:

- Home (`/`)
- Services (`/services`)
- Roof repair (`/services/roof-repair`)
- Projects/concept illustrations (`/projects`)
- About (`/about`)
- Planning guide (`/guides/planning-a-roofing-enquiry`)
- Contact/demo limitations (`/contact`)

Original copy and locally drawn architectural illustrations, no borrowed
logo, photography, testimonials, metadata or business claims. Roofline
Studio is explicitly fictional. The illustrations are concepts, not real
projects or construction specifications. No phone/address is invented;
no enquiry form sends or collects personal information.

The demonstration uses the reusable `roofing` starter and `trade_editorial`
family. The fixtures are separate from those designs:

- `backend/app/cms/demos/roofing/`: original page copy and metadata.
- `backend/app/services/site_demos/roofing/`: snapshot validation, original
  illustration generator, local build, rendered checks and screenshots.
- `backend/app/cms/starters/roofing.py`: page recipes only.
- `backend/app/cms/design_families/trade_editorial.py`: presentation only.

## Reusable improvements discovered through the example

- Opt-in `theme_inline_split` header uses the same width and gutters as the
  body and footer. Old presets keep their existing dimensions.
- Hero's new `editorial` look: strong, restrained title and architectural
  image; words come first on mobile. Existing hero looks remain available.
- Text's new `article` look: readable opening for a long-form page.
- Photos' new `editorial` look: a featured study beside supporting cards,
  with optional labels, titles, captions and links. All images are shown
  whole in this look. Home and Projects share original portfolio fixtures
  in `backend/app/cms/demos/roofing/projects.py`; content is not in the template.
- Sections can opt into `settings.heading_level = "h1"` or `"h2"`. The
  backend transforms only the main title, not repeated card/step titles,
  and never mutates the cached template tree. Unset settings preserve the
  old markup. Roofing recipes explicitly identify their page headings.

## Build and view, without touching real data

From the repository root:

```bash
# Fresh, automatically named temporary output; includes browser review.
.venv/bin/python backend/app/utils/scripts/build_roofing_demo.py --screenshots

# Or choose an EMPTY directory and serve on loopback after building.
.venv/bin/python backend/app/utils/scripts/build_roofing_demo.py \
  --output /tmp/roofing-review-new --screenshots --serve

# View an existing build without replacing it.
.venv/bin/python backend/app/utils/scripts/build_roofing_demo.py \
  --output /tmp/roofing-review-new --serve-existing
```

Requires frontend dependencies and Playwright Chromium already installed.
No environment file is loaded. Imported database configuration is pointed
to a separate temporary runtime directory; this workflow never opens a
database session. Existing output is refused, not overwritten.

The server binds **127.0.0.1 only**, normally port 8787. For a remote VPS,
use your existing authorised SSH connection, for example:

```bash
ssh -N -L 8787:127.0.0.1:8787 YOUR_VPS_SSH_HOST
```

Then open `http://127.0.0.1:8787/` on your own computer. Do not expose the
port through a public proxy. The local server is for development review,
not an authenticated internet preview service.

### Current review artefacts

The current editorial-project build is at `/tmp/fabermax-roofing-editorial/`.
Earlier reviews remain at `/tmp/fabermax-roofing-scenes-final/` and
`/tmp/fabermax-roofing-demo/`. These are disposable local artefacts.
In the current folder:

- `dist/`: the rendered website.
- `review.json`: per-page metadata, headings, references and safety checks.
- `screenshots/`: seven pages at 390px and 1280px; `checks.json` records
  overflow, broken images, H1s, forms, keyboard FAQ and mobile-menu checks.
  The portfolio checks also verify the featured-card hierarchy, visible
  project details, whole-image rendering and ordered mobile cards.
- `snapshot/` and `public/`: disposable rendering inputs.
- `server.log` and `server.pid`: current loopback preview process, if running.

Temporary files may disappear after cleanup/reboot. Rebuilding restores the
same original fixtures and illustrations.

## Indexing and publication boundaries

Every page has a visible fictional-business notice and `noindex, nofollow,
noarchive`. robots.txt disallows crawling; the local server also sends
`X-Robots-Tag` and disables directory listings. These are additional signals,
not access control; loopback binding is the network boundary.

The build uses the existing static renderer with an explicit `local_demo`
flag restricted to loopback canonical URLs. Ordinary exports force that
flag off even if inherited from the environment. There is no database site,
export-run record, remote repository or deployment action for the demo.
The snapshot's `published` values are rendering inputs only, not changes
to any real site's publication state. Do not upload this output folder.

## What the checks establish

- Seven distinct, complete titles/descriptions matching the reviewed copy.
- Exactly one H1 on each rendered page.
- Local canonical URLs and social metadata, including an original 1200×630
  sharing image. No fabricated local-business/review structured data.
- Internal page/assets references resolve; images have descriptive alt text.
- No live forms, external asset references or analytics integrations.
- All 14 browser page/width cases pass: no horizontal overflow or broken
  images; keyboard-operated FAQs and mobile menu open/close correctly.
- A test deletes and regenerates disposable snapshot/assets byte-for-byte;
  an unrelated file and the design-family definition remain unchanged.
- Gallery-specific review: 76 rendered cases pass, including long/missing
  captions, mixed image shapes, one/two/three/five items and an empty list.
  All 36 legacy-look comparisons are pixel-identical. Temporary fixture and
  results: `/tmp/gallery-design-review.py`, `/tmp/gallery-before-editorial/`
  and `/tmp/gallery-after-editorial/`.
- Backend: **1804 passed, 3 skipped**. Ruff/Pyright pass. Frontend check:
  **0 errors**, 15 hints. Frontend build passes.

This is not a search-ranking assessment, comprehensive accessibility audit
or proof of live enquiry delivery. Desktop and mobile screenshots were
reviewed and the mobile hero order was refined from that review.

## Scroll scenes: first motion prototype

The Home and Roof repair recipes now opt into `settings.transition = "scene"`.
Other pages, especially the long-form guide, retain normal still composition.
This setting is saved with the recipe; existing sites do not acquire it just
because the library changes.

- Soft, theme-derived background washes dissolve as each section passes
  through the viewport. A small translation/scale gives the composition
  depth at entry/exit, with the middle held still for reading.
- Text stays opaque. Nested entrance animations are suppressed inside a
  scene, so there is not a second, unrelated fade on its words.
- Scrolling stays native: no pinning, snapping, forced scroll, scroll-event
  loop or extra scroll distance. The animation reverses with scroll direction.
- A **Scroll effects: on/off** control sits at the top in normal flow; it
  never covers page text. Keyboard focus holds its scene still.
- Theme motion controls the distance and scale. `none`, reduced-motion
  preferences, absent JavaScript and failed timeline-capability checks all
  use a still fallback. Users cannot override the OS preference here.
- The shared role lives in `frontend/src/styles/motion/scenes.css`, imported
  by the component stylesheet. The controller lives in
  `frontend/src/components/motion/`; templates do not invent animation code.

`--screenshots` now also writes `scene-checks.json` and entry/middle/exit
viewport screenshots at phone and desktop widths. Browser checks verify
actual scroll-linked transforms, background opacity, reverse scrolling,
opaque text, native scrolling, pause/resume, keyboard focus, site motion
none, system reduced motion, no-JavaScript and capability-gate fallbacks.
All pass for the current build. These are targeted Chromium checks, not a
claim that every browser/device has been manually tested.

The scene prototype used **http://127.0.0.1:8787/**. That port now serves the
separate actual-data experiment; source fixtures and previous rendered
fictional builds remain available. No public deployment has occurred.

## Next real-data trial

The next useful test is approved content, not more made-up material. Start
with three to six photographs the user owns or has permission to use, plus
a short factual brief for each: name, what is shown, relevant service and an
optional verified location/link. Keep the original files and facts as the
reference; missing details are left empty, never invented.

Use a fresh private, editable CMS site with this same starter and compare
source material against the rendered result. This is a future input trial,
not an import performed by this design pass. No contractor content has been
copied and the existing production sites remain untouched.

## What comes next

1. Human review of the complete visual example: keep/refine the composition,
   typography, illustrations and spacing before calling the family final.
2. Apply approved content to an editable, access-controlled CMS site if a
   customer wants a real version. This demo is a reproducible static review,
   not an editable customer site in the admin.
3. For a live business: verified services, areas, contact details, licences
   and approved project imagery; no claims carried over from fiction.
4. Test real form delivery, spam protection, privacy information and failure
   handling separately. Verify the real migration's URL/redirect coverage,
   final canonical domain and accurate structured data before launch.

After stopping its recorded server process, the disposable output directory
can be deleted by an explicit operator action. Keep the fixture source,
illustration generator, section looks, recipes and family. No customer-site
or shared-library deletion is part of the build command.
