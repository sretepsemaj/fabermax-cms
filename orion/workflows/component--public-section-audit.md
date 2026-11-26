---
kind: reference
domain: none
status: current
---

# Public Section Component Audit

## Purpose

Audit-first pass for the public/template section component system. This pass documents current ownership, duplication, token use, and a safe migration path toward shared public section components.

This is planning only. It does not refactor code, change render behavior, commit, or push.

## Evidence reviewed

Requested docs:

```text
orion/workflows/component-system-audit.md
orion/workflows/component-system-plan.md
```

Primary public/component paths:

```text
frontend/src/components/tokens/*
frontend/src/components/ui/*
frontend/src/components/public/*
frontend/src/features/pages/sections/public/PageSectionsRenderer.astro
frontend/src/features/pages/sections/core/*
frontend/src/features/pages/templates/home/sections/*
frontend/src/features/pages/templates/content/sections/*
frontend/src/features/pages/templates/contact/sections/*
frontend/src/features/pages/templates/*/public/template.astro
```

## Current state summary

The section system is already split in a useful direction:

- Shared section data contract lives in `frontend/src/features/pages/sections/core/`.
- Template registries/defaults/types live under each template:
  - `frontend/src/features/pages/templates/home/sections/`
  - `frontend/src/features/pages/templates/content/sections/`
  - `frontend/src/features/pages/templates/contact/sections/`
- Public template pages call the shared renderer:
  - `home/public/template.astro`
  - `content/public/template.astro`
  - `contact/public/template.astro`
- Actual public section markup still lives in template-owned section components.

The main gap is that there is still no `frontend/src/components/public/` directory. Public sections hand-code section shells, containers, heading stacks, media figures, action links, panels, and simple form controls directly in each renderer.

Since the previous component-system audit, the base token/UI layer has improved:

- `frontend/src/components/tokens/*` exists and maps Site Config theme values into a broader token set.
- `frontend/src/components/ui/Button.astro`, `Container.astro`, `Surface.astro`, `Input.astro`, `Select.astro`, and `Textarea.astro` now exist and are materially more reusable than the older audit described.
- `Panel.astro` is now a compatibility wrapper around `Surface.astro`.
- `BtnLk.astro` now uses current `--site-*` variables, but remains a narrow legacy-ish public link style.

The public section system is therefore ready for a small shared public pattern layer, but not for flattening template section ownership into shared components.

## Shared public/UI primitives

### Stable and reusable

`frontend/src/components/tokens/*`

- Stable foundation for Site Config to runtime CSS variables.
- Provides current coverage for colors, typography, radii, spacing, layout, buttons, and inputs.
- Emits newer variables needed by the component-system plan, including:
  - `--site-color-bg-soft`
  - `--site-color-surface-soft`
  - `--site-color-accent*`
  - `--site-space-*`
  - `--site-button-*`
  - `--site-input-*`
  - `--site-radius-panel`

`frontend/src/components/ui/Button.astro`

- Stable base primitive.
- Supports link-or-button rendering, variants, tones, disabled state, and hover decoration via tokens.
- Already used by admin pages and the section editor, but public section renderers still duplicate button/link classes instead of using it or a public wrapper around it.

`frontend/src/components/ui/Container.astro`

- Stable base primitive.
- Supports `site`, `content`, `form`, and `none` widths through tokenized max widths.
- Good low-level primitive for a public `PageContainer` / `PublicContainer` wrapper.

`frontend/src/components/ui/Surface.astro`

- Stable base primitive.
- Provides tokenized surface tone, padding, radius, and border behavior.
- Good low-level primitive for public panels, cards, and contact blocks.

`frontend/src/components/ui/Input.astro`, `Select.astro`, `Textarea.astro`

- Stable base form primitives.
- Useful for public contact form rendering and admin fields.
- Current public contact form block does not consume them yet.

### Legacy / unused / transitional

`frontend/src/components/ui/Panel.astro`

- Transitional compatibility wrapper around `Surface.astro`.
- Safe to keep while migrating older call sites, but should not be the preferred surface name for new public section work.

`frontend/src/components/ui/BtnLk.astro`

- Transitional/narrow primitive.
- Current implementation is token-aligned, but the abbreviated name and built-in uppercase/large text treatment make it unsuitable as the general public action primitive.
- Prefer `Button.astro` directly or a future `components/public/ActionGroup.astro` / `PublicLinkButton.astro` wrapper.

`frontend/src/components/public/`

- Missing entirely.
- This is the main architectural gap for public section standardization.

### Missing for a clean public section system

Recommended shared public pattern components:

```text
frontend/src/components/public/SectionShell.astro
frontend/src/components/public/PageContainer.astro
frontend/src/components/public/SectionHeading.astro
frontend/src/components/public/ActionGroup.astro
frontend/src/components/public/MediaFigure.astro
frontend/src/components/public/TwoColumnMediaText.astro
frontend/src/components/public/PublicPanel.astro
frontend/src/components/public/RichTextBlock.astro
```

These should compose `components/ui/*` primitives rather than replacing them.

## Active page sections system

### Where real rendering ownership currently lives

Public render ownership is split across two layers:

1. `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
   - Normalizes `page.sections.v1` content.
   - Dispatches by `template` + `section.type`.
   - Imports every Home/Content/Contact public section component directly.
   - Owns global alternating section background via `.page-sections-v1 > section:nth-child(even)`.

2. Template public section components
   - Own the actual markup and visual layout.
   - Examples:
     - `home/sections/public/HeroSection.astro`
     - `home/sections/public/ImageLinkTextSection.astro`
     - `content/sections/public/ContentHeroSection.astro`
     - `content/sections/public/RichTextSection.astro`
     - `content/sections/public/ImageLinkTextSection.astro`
     - `contact/sections/public/ContactIntroSection.astro`
     - `contact/sections/public/ContactDetailsSection.astro`
     - `contact/sections/public/ContactFormBlockSection.astro`

The renderer owns dispatch and page-level sequencing. Template section components own the render details. That split is basically correct, but `PageSectionsRenderer.astro` is too centralized because it hardcodes all template-owned components.

### What is shared already

Shared already:

- Section schema: `PAGE_SECTIONS_SCHEMA = 'page.sections.v1'`.
- Normalization: `normalizePageSectionsContent()`.
- Registry shape: `PageSectionRegistry`.
- Public templates pass their own registry into `PageSectionsRenderer`.
- Registries/defaults/types are template-owned.
- Media path resolution is shared through `resolveCmsImageSrc()`.
- Site/theme tokens are shared through `components/tokens` and `BaseLayout` style vars.

### What is duplicated across template section renderers

Repeated public render patterns:

- Outer section wrapper:
  - `w-full px-6 py-*`
  - grid-based section wrappers in Contact.
- Inner container:
  - `mx-auto ... max-w-[var(--site-container-width)]`
  - `mx-auto ... max-w-[var(--site-content-width)]`
- Heading/body stack:
  - eyebrow with uppercase tracking and muted text.
  - `h1` / `h2` with `font-semibold tracking-tight`.
  - body text with muted color and fixed line-height.
- Action/link row:
  - primary filled button classes repeated in Home hero and Content hero.
  - secondary text-link styling repeated in Home hero.
- Media/image wrapper:
  - `figure` with `max-w-[28rem]` / `max-w-[30rem]`.
  - optional link wrapper around image.
  - square image with `aspect-square w-full object-cover`.
- Two-column media/text layout:
  - Home image+text and Content image+text are almost the same component.
  - Content hero and Home hero share a related image/text pattern.
- Panel/card blocks:
  - Contact details and contact form block both use rounded/bordered white panels.
- Alignment helpers:
  - Contact sections repeat left/center/right class derivation.
- Form controls:
  - Contact form manually styles input/textarea/button instead of using UI primitives.

### What should remain template-specific

Keep these in template feature folders:

- Section type names and saved content contracts.
- Registry labels, descriptions, layouts, defaults, and summarizers.
- Template-specific layout decisions like:
  - Home hero centered vs image-right behavior.
  - Content hero ordering and text emphasis.
  - Contact section alignment semantics.
- Template-specific copy field names and domain handling.
- Contact-detail semantics: email, phone, location rendering, `mailto:` and `tel:` links.
- Any art-direction choices that distinguish Home vs Content vs Contact.

## Section-shell opportunities

### Should become shared public section components

`SectionShell.astro`

- Owns outer `<section>` wrapper semantics and vertical spacing variants.
- Suggested props:
  - `spacing="hero|default|compact|none"`
  - `surface="transparent|soft|panel"`
  - `class`
- Should replace repeated `w-full px-6 py-*` and reduce reliance on renderer-level `nth-child` background styling.

`PageContainer.astro` or `PublicContainer.astro`

- Thin public wrapper around `components/ui/Container.astro`.
- Suggested props:
  - `width="site|content|form"`
  - `padding="none|sm|md|lg"`
- Keeps public section width decisions consistent without forcing every layout to use the same max width.

`SectionHeading.astro`

- Owns eyebrow + heading + body stack.
- Suggested props:
  - `eyebrow`
  - `heading`
  - `body`
  - `as="h1|h2|h3"`
  - `align="left|center|right"`
  - `size="hero|section|compact"`
- Should not decide entire section layout.

`ActionGroup.astro`

- Owns primary/secondary public action row.
- Should use `components/ui/Button.astro` or a small public link-button wrapper.
- Handles alignment and wrapping.

`MediaFigure.astro`

- Owns optional linked figure/image rendering.
- Suggested props:
  - `src`
  - `alt`
  - `href`
  - `labelFallback`
  - `shape="square|wide|natural"`
  - `maxWidth`
- Centralizes image link accessibility and object-fit rules.

`TwoColumnMediaText.astro`

- Owns the common responsive two-column composition.
- Suggested props:
  - `mediaPosition="left|right"`
  - `gap="default|wide"`
  - `mediaWidth`
- Should provide slots for media and text so template components keep content decisions.

`PublicPanel.astro`

- Thin public pattern wrapper around `Surface.astro` for panel-like content blocks.
- Useful for Contact details/form blocks.
- Should prefer token surfaces over hardcoded `bg-white`.

`RichTextBlock.astro`

- Owns readable text width, whitespace handling, body line-height, and muted/body variants.
- Useful for Content rich text and small body blocks.

### Should remain per-template/per-layout

Do not over-extract:

- The exact Home hero composition.
- Content hero section identity and headline hierarchy.
- Contact detail field rendering and fallback text.
- Contact form behavior and eventual submission wiring.
- Layout names and saved `section.layout` values.
- Section ordering, registry membership, and default content.
- Template-specific editorial emphasis, image sizing exceptions, and future art-directed variants.

## Theme/token consumption

### Where token usage is already good

Good current token usage:

- Public sections consistently use:
  - `--site-container-width`
  - `--site-content-width`
  - `--site-color-text-muted`
  - `--site-color-button-*`
  - `--site-radius-button`
  - `--site-radius-card`
  - `--site-radius-input`
  - `--site-color-border-soft`
- `components/tokens` now emits the broader planned token vocabulary.
- `components/ui/Button`, `Container`, `Surface`, `Input`, `Select`, and `Textarea` consume tokenized values.
- `BaseLayout` remains the right place for applying resolved theme vars to the document.

### Where section markup hardcodes too much styling

Hardcoded or duplicated styling to reduce:

- `px-6 py-20`, `py-16 md:py-24`, `py-14 md:py-20` should become section spacing variants over time.
- `max-w-[28rem]`, `max-w-[30rem]`, `max-w-xl`, `max-w-2xl`, `max-w-3xl` should remain overridable, but common defaults should live in public layout/media wrappers.
- Repeated `text-3xl`, `text-4xl`, `md:text-5xl`, `tracking-tight`, `leading-8` should be mediated by `SectionHeading` sizes where they are common.
- Primary/secondary link classes should be replaced by `ActionGroup` + `Button` behavior.
- Contact panels use `bg-white`; public panels should prefer `Surface` / `--site-color-panel` or a public panel tone.
- Contact form inputs manually style borders/radii/padding instead of using `Input` and `Textarea`.
- `PageSectionsRenderer.astro` applies alternating backgrounds globally with `nth-child(even)`, which is too blunt once more templates/layouts exist.

### Where shared wrappers would improve consistency without flattening identity

Shared public wrappers should improve:

- vertical rhythm between sections;
- consistent gutters and content widths;
- heading/body typography defaults;
- accessible linked media behavior;
- action row wrapping/alignment;
- panel surface colors/radii/borders;
- public form control consistency.

They should not force:

- every hero to look the same;
- every image to use one size;
- every template to share section type names;
- every Contact block to become a generic card;
- central dispatch to know every possible future template section forever.

## Proposed ownership model

### `frontend/src/components/ui/`

Own low-level primitives only:

```text
Button.astro
Container.astro
Surface.astro
Input.astro
Select.astro
Textarea.astro
Panel.astro        # compatibility only; delegates to Surface
BtnLk.astro        # transitional/narrow; avoid new broad use
```

Rules:

- No domain logic.
- No page-section content parsing.
- No Home/Content/Contact-specific assumptions.
- Consume tokens, not hardcoded public section layout opinions.

### `frontend/src/components/public/`

Create this as the shared public pattern layer:

```text
SectionShell.astro
PageContainer.astro
SectionHeading.astro
ActionGroup.astro
MediaFigure.astro
TwoColumnMediaText.astro
PublicPanel.astro
RichTextBlock.astro
```

Rules:

- Compose `components/ui/*` primitives.
- Own repeated public website presentation patterns.
- No saved section schema logic.
- No template registry/defaults ownership.
- Prop/slot APIs should be simple and layout-oriented, not schema-oriented.

### `frontend/src/features/pages/sections/`

Keep shared page-section engine ownership here:

```text
core/types.ts
core/normalize.ts
public/PageSectionsRenderer.astro
admin/*
```

Recommended future adjustment:

- Keep `PageSectionsRenderer.astro` responsible for normalization and sequencing.
- Reduce hardcoded template imports over time. Prefer a render-map/registry handoff or template-specific renderer composition so adding a new template does not require expanding one central switch forever.
- Remove or replace renderer-level `nth-child` background behavior with explicit section/pattern surface props during migration.

### `frontend/src/features/pages/templates/home/sections/`

Keep Home section ownership here:

- Home-specific registries/defaults/types.
- Home hero section semantics.
- Home image+link+text section semantics.

During migration, Home components should consume:

- `SectionShell`
- `PageContainer`
- `SectionHeading`
- `ActionGroup`
- `MediaFigure`
- `TwoColumnMediaText`

Home is the best proof template because it has both hero/action and image/text patterns without Contact-specific form/detail complexity.

### `frontend/src/features/pages/templates/content/sections/`

Keep Content section ownership here:

- Content-specific registries/defaults/types.
- Content hero semantics.
- Rich text section semantics.
- Content image+link+text semantics.

During migration, Content should reuse the wrappers proven in Home, then verify differences stay explicit:

- hero ordering and heading scale;
- rich text width and whitespace behavior;
- image/text section spacing.

### `frontend/src/features/pages/templates/contact/sections/`

Keep Contact section ownership here:

- Contact-specific registries/defaults/types.
- Contact intro alignment semantics.
- Contact detail field rendering.
- Contact form block semantics and future submission behavior.

Contact should migrate after Home/Content wrappers exist because it exercises panels, alignment, and form primitives. Those should not drive the first public wrapper API by themselves.

## Migration order

### Pass 1: Introduce shared public wrappers without changing section output broadly

Create `frontend/src/components/public/` with the smallest stable wrappers:

1. `SectionShell.astro`
2. `PageContainer.astro`
3. `SectionHeading.astro`
4. `ActionGroup.astro`
5. `MediaFigure.astro`

Keep APIs prop/slot-based and avoid schema-specific props.

### Pass 2: Migrate Home as the proof template

Migrate:

- `home/sections/public/HeroSection.astro`
- `home/sections/public/ImageLinkTextSection.astro`

Reason:

- Home proves hero, action row, optional linked image, centered vs image-right, and image/text layout.
- It is less risky than Contact because there are no form semantics.

### Pass 3: Extract or introduce `TwoColumnMediaText.astro`

After seeing Home migration, introduce a two-column wrapper only if it materially simplifies both:

- Home image+link+text
- Content image+link+text / Content hero

Do not create this too early if it makes hero variants awkward.

### Pass 4: Migrate Content sections

Migrate:

- `ContentHeroSection.astro`
- `RichTextSection.astro`
- `ImageLinkTextSection.astro`

Use Home-proven wrappers. Add `RichTextBlock.astro` only when the Content rich text migration shows the shape clearly.

### Pass 5: Replace renderer-level alternating background

Move background/surface decisions out of `.page-sections-v1 > section:nth-child(even)` and into explicit section wrapper props or template renderer choices.

Do this after Home/Content have wrapper usage so the replacement can be verified visually and does not unexpectedly alter Contact.

### Pass 6: Migrate Contact last

Migrate:

- `ContactIntroSection.astro`
- `ContactDetailsSection.astro`
- `ContactFormBlockSection.astro`

Use:

- `SectionHeading` for intro/header copy.
- `PublicPanel` for details/form panels.
- `Input` and `Textarea` for form controls.
- A small local Contact detail row helper only if needed; do not promote Contact-specific label/value rendering into shared public components prematurely.

### Pass 7: Revisit renderer dispatch ownership

After public wrappers are stable, decide whether `PageSectionsRenderer.astro` should continue hardcoded imports or move toward one of these:

- template-owned public renderer maps;
- a registry field that supplies render component metadata;
- one template-specific public renderer per template that calls shared normalization.

This should be a separate pass because it changes ownership shape more than visual component reuse.

## Risks / things not to over-generalize

- Do not move Home/Content/Contact sections into `components/public`; they should consume shared public patterns, not become shared patterns.
- Do not let the first public wrapper API be dictated only by Contact panels/forms.
- Do not make `TwoColumnMediaText` so rigid that hero variants become workarounds.
- Do not hide saved section schemas behind generic components; template registries should remain easy to inspect.
- Do not use one vague shared component for both admin and public composition. Keep `components/ui` low-level, `components/admin` admin-patterned, and `components/public` public-patterned.
- Do not over-tokenize every typography and spacing detail before migration proves repetition. Start with wrappers and existing tokens.
- Do not keep renderer-level `nth-child` background treatment long-term; it will become surprising when templates need deliberate surfaces.
- Do not redesign Site Config or media storage as part of this migration.

## Recommended target architecture summary

The target model should be:

```text
components/tokens/
  Site Config -> semantic token mapping and CSS variable output.

components/ui/
  Low-level primitives: Button, Container, Surface, Input, Select, Textarea.

components/public/
  Public website patterns: SectionShell, PageContainer, SectionHeading,
  ActionGroup, MediaFigure, TwoColumnMediaText, PublicPanel, RichTextBlock.

features/pages/sections/
  Shared section schema, normalization, editor, and public sequencing/dispatch.

features/pages/templates/<template>/sections/
  Template-owned section registries, defaults, types, editors, and public section assemblies.
```

This preserves shared structural consistency while keeping template-specific freedom and leaving a clean path for future templates/sections.

## Verification

Run after this doc-only pass:

```bash
cd /opt/fabermax/repos/cms && git diff --check
```
