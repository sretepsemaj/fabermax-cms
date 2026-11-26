---
kind: reference
domain: none
status: current
---

# Palette Plan: Seven Colors for the Site, the Sections and the Admin

Status: drafted 2026-10-31. C1 done (palette in the data), C2 done (palette
card). Next: C3.

## Goal

Every site has one **palette** of seven named colors. The site, its
sections, its header and footer, and the owner's admin all take their
colors from it. Contrast is always checked, so no choice can make text
unreadable.

Three kinds of owner use the same palette:

| Who | How they get a palette |
|---|---|
| **New, building by hand (free)** | Pick one brand color, or flip through ready palettes. The system fills in the rest. |
| **Fine-tuning by hand** | Change any of the seven circles in Site settings. |
| **Orion (paid)** | Orion sets all seven from the old site, the logo or the photos, and chooses a color for each section. |

The product idea behind it: anyone can build a decent site for free; Orion
builds one page that looks far better, and doing the whole site (or the
migration) is what people pay for.

## Where colors come from today

- **Global settings** hold page colors (bg, panel, text, text_muted,
  border), header colors (bg, text, border), footer colors (bg, text,
  border) and button colors (bg, hover, text). Stored in
  `site_configs.theme_json` (JSON, so a new shape needs no table change).
- **Templates have no colors of their own.** The 16 built-in templates use
  only `--site-color-*` variables, never a hex code.
- **Looks** (soft, accent, plain…) choose **which** global color a
  section uses; they never add a color. "Accent" is the button color
  (`tokens/siteConfig.ts`: accent = button bg).
- **The admin already wears the site's colors.** `BaseLayout.astro` puts
  the site's variables on every page, admin included, so the admin
  background and text are the site's. A dark site makes a dark admin. Only
  form fields and status colors are fixed (`--admin-color-*` in
  `global.css`).
- **Orion's setup** (`services/orion/site_config/setup/proposal.py`) picks
  a primary color, an accent color and light or dark, then fills page
  colors from fixed defaults.
- **There is no way back to the admin from the site.** An owner who views
  their page has to find /admin again by hand.

## The seven colors

| Name | Job | Today's closest value |
|---|---|---|
| **Background** | The page itself | page.bg |
| **Surface** | Cards and soft panels | page.panel |
| **Text** | Words | page.text |
| **Soft text** | Captions, dates, small notes | page.text_muted |
| **Brand** | The main color: buttons, links, highlights | button.bg |
| **Accent** | A second color for variety | (new; starts as Brand) |
| **Dark** | Strong blocks, often the footer | footer.bg |

Worked out from these, never typed by hand:

- hover shades (Brand hover, Accent hover)
- borders (a mix of Text into Background)
- **text on each color**: for Brand, Accent and Dark, the system picks
  light or dark words, whichever reads better
- the soft tint templates already use (`SOFT_TINT`)

### Contrast rules

- Body text on its background: at least 4.5 to 1 (the common web
  standard, WCAG AA). Large headings and buttons: at least 3 to 1.
- The **backend checks** every palette it saves (it is the source of
  truth). A palette that fails is refused with a plain reason: "Soft text
  is too pale on Background."
- The admin card warns as you pick, before Save.

## How it is stored

`theme.colors.palette` holds the seven colors, plus where they came from:

```json
"palette": {
  "background": "#fafaf7", "surface": "#f1f0ea", "text": "#16181d",
  "soft_text": "#5b6170", "brand": "#1e40af", "accent": "#b45309",
  "dark": "#16181d",
  "source": "human",
  "orion": { "...the seven colors Orion chose, kept for 'Back to Orion's colors'" }
}
```

- `source`: `human`, `ready:<key>` (a ready palette) or `orion`.
- Header, footer and button colors become **roles**: "header background
  = Surface". A role can still be `custom` with its own color, for the few
  who want it.
- **Old sites keep their look.** A site without a palette gets one read
  from its current colors (table above), and its header, footer and
  buttons keep their exact colors as `custom` until the owner changes
  them. Nothing on a live site changes the day this ships.

## The admin

- **Calm, fixed backgrounds** for the admin: its own light background,
  panels and text, so the admin is always readable, whatever the site
  looks like.
- **The site's Brand color** for the admin's main buttons, ticks, links
  and focus rings. If Brand is too pale on the admin background, the
  admin uses a darker shade of it.
- **A palette strip** (the seven circles) next to the site name on admin
  home, as the site's signature.
- **A "Back to admin" bar** on the site preview
  (`<slug>.cms.fabermax.com`) for logged-in owners: "← Admin · Edit this
  page". Never in the published (exported) site.

## Sections (Orion's part)

- Each section gets a **color** choice: Background, Surface, Dark, Brand
  or Accent. Its words, links and buttons switch to the colors that read
  on it.
- Templates move from global variables to **section variables**
  (`--section-bg`, `--section-text`…), which default to today's global
  ones, so nothing changes until a color is chosen.
- Orion picks section colors to give a page rhythm (light, dark, light,
  brand). People building by hand can pick too; Orion just does it
  better.
- The screenshot check runs before and after this change.

### Built in C1

- `services/site_config/palette/`: `contrast.py` (hex codes, mixing,
  contrast), `derive.py` (a palette read from the site's colors; the
  worked-out colors), `rules.py` (the check before a palette is stored).
- Every read has `theme.colors.palette`: the stored one, or one read from
  the site's colors with `source: "site_colors"`, plus `worked_out`.
- The check before storing: seven hex codes; Text on Background and on
  Surface, and Soft text on Background, at least 4.5 to 1. Words on
  Brand, Accent and Dark are picked to read, so they cannot fail. A
  refused palette is a 422 with code `PALETTE_UNREADABLE` and one
  detail per problem.
- Sending `{"source": "site_colors"}` clears a stored palette.
- The Site settings form saves with PUT, so a PUT without a palette drops
  a stored one; the palette card sends it with every save (C2).

### Built in C2

- **A stored palette sets the page and button colors** (normalize, in
  `_serializers.py`): page bg, panel, text, muted text and border, and the
  button's colors and hover, worked out from the seven. Page or button
  colors sent with a stored palette are replaced. Header and footer keep
  their own colors until C4.
- Twelve ready palettes (nine light, three dark) in
  `services/site_config/palette/ready.py`, at
  `GET /admin/v1/site-config/palettes`; a test checks each one passes.
- The Colors card in Site settings: seven circles, a live preview, warnings
  as you pick, "Start from one color" (light or dark), ready palettes, then
  the Header and Footer folds. The old Page fold is gone.
- Orion's draft fills the circles from its page and button colors; its
  APPLY reads them back.
- Open questions answered: ready palettes come as light and dark ones, not
  pairs. Whether Dark is the footer is for C4.

## Ready palettes

- About 12 to start, made by hand, each with a name and a mood ("Calm
  linen", "Gallery white", "Deep forest").
- Tagged by business type, so a site profile's starter can suggest a few.
- Shown as cards you flip through, like template looks.

## Milestones

Each is one branch and one PR.

| | What | Visible change |
|---|---|---|
| **C1** | Palette in the data: schema, contrast check in the backend, old sites read into a palette, the worked-out colors. | None. |
| **C2** | Palette card in Site settings: the seven circles, "Pick one color", ready palettes, contrast warnings. Replaces today's Colors card. | Yes |
| **C3** | Admin makeup: calm fixed admin backgrounds, Brand for buttons and ticks, palette strip on admin home. Plus the "Back to admin" bar on the site preview. | Yes |
| **C4** | Header, footer and buttons choose palette roles (Custom still possible). | Yes |
| **C5** | Section colors: section variables in all 16 templates, a Color choice per section. Screenshot check. | Yes |
| **C6** | Orion and the palette: Orion sets all seven (setup, import from an old site or logo), "Set by Orion" on the card, "Back to Orion's colors", Orion picks section colors. | Yes |
| **C7** | Later: generated images (icons, tabs, backgrounds) in the palette, with the owner approving each. Its own plan when we get there. | — |

## Not in this plan

- Charging for Orion (billing). C6 builds the Orion side; who may use it
  is decided with billing.
- Fonts and spacing: they stay as they are.
- Per-page palettes: one palette per site.

## Open questions

- Should ready palettes come in light and dark pairs?
- Does the Dark color always become the footer by default, or only in
  some starters?
