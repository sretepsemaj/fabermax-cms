---
kind: reference
domain: none
status: current
---

# FaberMax Skin Spec: Picture First

Nov 4, 2026 · Aaron Peters

The reference the CMS is being built towards. `skin.css`, `skin.js` and
`markup.html` beside this file are the skin as designed, outside the CMS.

## What a skin is

A skin is the whole look of the site in one package. It holds one motion rule,
three page templates and a separate layout for each screen. The CMS supplies
the content, and the skin decides how that content looks and moves on a phone,
a tablet and a laptop.

This skin is called **Picture first**. The picture always arrives before its
words, and the words always leave before the picture. Each screen gets its own
layout, not one page that shrinks or stretches to fit.

- Live preview: Three Screens. Pick a template (Home, Media, Content), then a
  screen (All three, Phone, Tablet, Laptop). In All three, the screens scroll together.
- Files: `skin.css` (all layout and screen rules) and `skin.js` (the fade motion).
- The rule to build to: anything the CMS adds has to look right on all three
  screens before it ships.

## Screens

The skin picks a layout from both the width and the shape of the screen, so a
tablet turned sideways gets the laptop layout. There are four media-query rules.
The tested sizes are 390 × 844 (phone), 820 × 1180 (tablet) and 1440 × 900 (laptop).

| Screen | Media query | Side margin | Layout |
|---|---|---|---|
| Phone (default) | none, base styles | 16 px | Stacked: picture on top, words under it |
| Tablet, upright | `(min-width: 600px) and (max-aspect-ratio: 5/4)` | 40 px | Stacked, bigger picture and type, full menu |
| Sideways (tablet turned, small laptop, phone on its side) | `(min-aspect-ratio: 5/4) and (min-width: 640px)` | 40 px | Side by side: picture left, words right |
| Laptop and up | `(min-aspect-ratio: 5/4) and (min-width: 1100px)` | 64 px | Side by side, wider picture, thin line beside the words |

Heights use svh units, so mobile browser toolbars never push a scene off screen.

In the CMS these are the named screens of `backend/app/cms/screens.py`:
`--phone`, `--tablet`, `--tablet-up`, `--sideways`, `--laptop`.

## Templates

There are three templates. Home is mounted to the screen and never scrolls.
Media and Content scroll through scenes and share one site header and footer.

| Template | Structure | Phone | Tablet | Laptop |
|---|---|---|---|---|
| Home | Own header (name + tagline), one stage, own footer (links). Exactly 100svh tall, overflow hidden. | Name on top, painting in the middle, words under it, links along the bottom | Same stack, bigger painting and name | Name top-left, painting left, words right, links in one bottom line |
| Media | Shared header, page title, one scene per piece, shared footer | Painting full width, words centered under it, menu collapses to "Menu" | Painting about two-thirds of the height, full menu | Painting left, words right behind a thin line |
| Content | Shared header, page title, 3–4 repeatable sections, shared footer | Image on top, text left-aligned under it | Larger image and type | Image and text side by side, swapping sides every section |

**Scene:** a tall track (250svh for Media, 210svh for Content) holding a sticky
stage that is one screen tall. While the reader scrolls through the track, the
stage stays pinned and fades.

**Home stage:** the same picture-and-words stage, run by a clock instead of
scroll. It shows one painting at a time, swaps paintings while both are
invisible, and shows dots for position.

## Motion

Every scene runs the same curve, driven by a progress value p from 0 to 1. In
Media and Content, p is how far the reader has scrolled through the scene's
track. On Home, p is time through an 8-second slot per painting. The script
writes two CSS variables on the scene, `--pic` and `--words`, and the CSS uses
them for opacity and movement.

| Part | Fades in | Fully shown | Fades out |
|---|---|---|---|
| Picture (`--pic`) | p 0.04 → 0.24 | 0.24 → 0.82 | 0.82 → 0.95 |
| Words (`--words`) | p 0.24 → 0.40 | 0.40 → 0.66 | 0.66 → 0.78 |

- Picture: opacity follows `--pic`, and the scale grows from 0.97 to 1.
- Words: opacity follows `--words`. They rise 14 px when stacked. When side by
  side, they slide 18 px in from the side they sit on.
- Home: all screens read the same clock, so every open screen shows the same
  painting at the same moment.
- Reduced motion: when the visitor's system asks for less motion, everything
  shows at full opacity with no movement.

## Content fields

The CMS only needs to provide these fields. The skin handles layout, sizing and
motion. Images should be at least 2000 px on the long side, and the skin never crops them.

| Template | Field | Type | Notes |
|---|---|---|---|
| Site (all) | Artist name | Text | Header and footer |
| Site (all) | Tagline | Short text | e.g. "Pastel landscapes" |
| Site (all) | Nav links | List of label + URL | 3–4 items |
| Home | Featured pieces | List of Media pieces | 3–6 recommended; cycles every 8 s |
| Home | Home link label | Short text | e.g. "See the work →" |
| Media | Page title + intro | Text | One line of intro |
| Media piece | Image | Image + alt text | Alt text is required |
| Media piece | Title | Text | e.g. "Approaching Acoma (179)" |
| Media piece | Category | Text | e.g. "Desert landscapes" |
| Media piece | Medium line | Text | e.g. "Pastel · Mary Silverwood" |
| Media piece | Ask link | URL | "Ask about this piece →" |
| Content | Page title + intro | Text | |
| Content section (repeat 3–4) | Number or eyebrow | Short text | e.g. "01" |
| Content section | Heading | Text | |
| Content section | Body | Text, about 40 words or fewer | Has to fit one phone screen under the image |
| Content section | Image + alt text | Image | |
| Content section | Link | Label + URL | Optional |

## Build notes

The skin is plain HTML, CSS and JavaScript, with no framework, so it drops into any CMS theme.

| File | What it is |
|---|---|
| `skin.css` | Colors (light and dark), fonts, and every layout rule for all four screens |
| `skin.js` | The fade curve. Scroll scenes start automatically, and Home reads its paintings from `data-slides` |
| `markup.html` | Markup for each template, with CMS fields marked `{{like_this}}` |

- Put `class="g-body"` on `<body>`, load the Google Fonts link noted at the top
  of `skin.css`, and load `skin.js` at the end of the page.
- Keep the class names. The screen rules hang on `g-track`, `g-stage`,
  `g-photo`, `g-words`, `c-track` and `h-page`.
- Content sections swap sides on laptop by order (even sections flip), so the
  CMS just repeats the block.
- Dark mode follows the visitor's system setting through the color tokens at
  the top of `skin.css`.

## Sign-off checklist

Before sign-off, check each template on:

- [ ] Phone, 390 × 844 (and turned sideways)
- [ ] Tablet, 820 × 1180 (and turned sideways)
- [ ] Laptop, 1440 × 900
- [ ] Home fills exactly one screen with no scroll on all three
- [ ] Picture arrives before words, and words leave before the picture, in every scene
- [ ] Reduced-motion setting shows everything without fades
- [ ] Matches the live preview side by side

The scene sheet (`backend/app/utils/scripts/scene_sheet.py`) pictures every
scene on these five screens.
