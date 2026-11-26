---
kind: reference
domain: none
status: current
---

# Component System Plan

## 1. Purpose

This doc defines the next architecture phase after the Pages section migration.

The goal is to build a clean shared component system that:

- keeps admin and public rendering separate
- links both through one token foundation
- lets Site Config control visual design through tokens
- gives Home/Content/Contact sections shared building blocks
- reduces repeated card/field/button/layout code

This is not a Pages migration doc.
Pages migration is complete enough to support this next phase.

## 2. Core Design Principle

We want one shared design foundation with two different consumers:

- Admin UI
- Public website UI

They should not be the same components.
They should be linked through the same token and primitive system.

The rule is:

1. Site Config owns editable design intent
2. token layer maps that intent into shared semantic tokens
3. CSS variables expose those tokens to the browser
4. shared UI primitives consume those tokens
5. admin/public pattern components compose those primitives
6. feature/template assemblies consume those patterns

## 3. Target Architecture

We want the component system to be layered like this:

### A. Tokens

Own:

- token names
- token categories
- token mapping from Site Config
- CSS variable naming
- defaults/fallbacks

Suggested location:

```text
frontend/src/components/tokens/
```

### B. Shared UI primitives

Own:

- low-level reusable visual building blocks
- no domain logic
- no admin-specific workflow logic
- no public-template-specific composition

Suggested location:

```text
frontend/src/components/ui/
```

Examples:

- Button
- Input
- Select
- Textarea
- Panel or Surface
- Container
- Stack
- Inline
- Badge

### C. Shared admin patterns

Own:

- reusable admin workflow pieces
- built from tokens + UI primitives
- still no feature/domain logic

Suggested location:

```text
frontend/src/components/admin/
```

Examples:

- AdminCard
- FieldGroup
- ActionRow
- EmptyState
- SummaryCard
- SectionPickerCard
- AccordionEditorCard
- SaveBar

### D. Shared public patterns

Own:

- reusable public-facing presentation pieces
- built from tokens + UI primitives
- still not page-template-specific

Suggested location:

```text
frontend/src/components/public/
```

Examples:

- SectionShell
- SectionHeading
- ContentBand
- ActionGroup
- MediaFigure
- RichTextBlock
- PageContainer

### E. Feature/template assemblies

Own:

- actual page sections
- actual feature cards
- actual workflow/domain-specific UI

These stay in feature folders, not in shared `components`.

Examples:

- Home Hero section
- Content Rich Text section
- Contact Details section
- Site Profile card
- Header Nav editor

Suggested ownership:

```text
frontend/src/features/*
```

## 4. Ownership Rules

### Shared `components/*` should own:

- tokens
- low-level primitives
- shared admin patterns
- shared public patterns

### `features/*` should own:

- domain logic
- template-specific sections
- feature-specific card assemblies
- admin flows for a domain
- public renderers for a domain/template

### Important rule

Do not move template-owned Home/Content/Contact sections into the shared `components` tree.

They should consume shared components, not become shared components.

## 5. Token Categories

We should define tokens in three conceptual layers.

### A. Core tokens

Raw reusable scales.

Examples:

- spacing scale
- radius scale
- border width scale
- font-size scale
- line-height scale
- shadow scale

These are foundational building blocks.

### B. Semantic site tokens

These are the real app-facing tokens Site Config should control.

Examples:

- page background
- surface background
- text color
- muted text color
- border color
- accent color
- body font
- heading font
- nav font
- card radius
- button radius
- input radius
- section spacing
- container width

These are the main tokens components should consume.

### C. Context tokens

Only if truly needed later.

Examples:

- admin panel tone
- public section padding mode
- public content max-width variant

We should keep this layer light and avoid over-specialization too early.

## 6. First Token Categories To Implement

### Color tokens

- background
- surface
- surface soft
- text
- text muted
- border
- accent
- accent contrast
- success
- warning
- danger

### Typography tokens

- body font
- heading font
- nav font
- body size
- small text size
- heading scale
- line heights
- weights

### Radius tokens

- panel radius
- card radius
- button radius
- input radius

### Spacing tokens

- section vertical spacing
- page gutter
- card padding
- field gap
- stack gap
- inline gap

### Border tokens

- border width
- border contrast
- divider color

### Shadow tokens

- panel shadow
- overlay shadow

### Layout tokens

- site max width
- text max width
- section content width
- form width

### Action tokens

- button style
- hover style
- focus ring color
- button padding scale

### Input tokens

- input background
- input border
- input text
- input focus ring
- input padding

## 7. Button Rule

The button system should explicitly support the desired hover behavior:

- default button behavior may include filled/outline/text variants
- hover underline should be a first-class style behavior

That means button behavior should be tokenized or variant-driven rather than hardcoded per section/card.

Important current preference:

- preserve the ability for buttons/links to use hover underline as a consistent design rule

This should be represented in:

- token naming
- button primitive behavior
- admin/public pattern composition where relevant

## 8. Site Config Integration

Site Config should mostly control:

- colors
- typography
- radii
- spacing
- button feel
- container widths
- border softness

Site Config should usually not directly control:

- individual Home Hero layout composition
- individual Contact section markup
- feature-specific card content structure

The intended flow is:

1. Site Config stores design choices
2. token mapping resolves those choices into token values
3. CSS variables expose those values
4. shared components consume the variables
5. features inherit the design system

## 9. CSS Variable Strategy

Tokens should exist in both:

- code structure
- CSS variable output

### Code should define:

- token names
- token groups
- mapping helpers
- defaults and fallbacks

### CSS should define:

- actual runtime variables
- where they are attached in the DOM
- default/fallback values when config is absent

Example concept:

- code token: `site.color.accent`
- CSS variable: `--site-color-accent`

This gives us:

- a maintainable token model in code
- a browser-native styling system through CSS variables

## 10. First Implementation Slice

The first actual build pass after this planning phase should be:

### A. Token foundation

- define token categories
- define token naming
- define CSS variable naming
- define mapping from Site Config into token output

### B. Base UI primitives

- Button
- Input
- Select
- Textarea
- Surface
- Container

Primitive API decisions from the first primitive pass:

- `Button.astro` supports `variant`, `tone`, `disabled`, and button-or-link rendering via `href`.
- `Button.astro` consumes `--site-button-hover-decoration` so hover underline stays token-compatible.
- `Input.astro`, `Select.astro`, and `Textarea.astro` consume the `--site-input-*` token variables.
- `Surface.astro` is a generic block wrapper with `tone`, `padding`, `radius`, and `bordered` props; it is not admin- or section-specific.
- `Panel.astro` is compatibility-only and delegates to `Surface.astro`; do not treat it as a second long-term surface primitive.
- `Container.astro` is a centered width wrapper with `width` and `padding` props; it has no section spacing opinion.

### C. Base admin patterns

- AdminCard
- FieldGroup
- ActionRow

Reason:

- admin has the most repeated inconsistency today
- these components will immediately improve the Pages editor and future admin domains
- this is safer than starting with public art-direction-heavy sections

## 11. Planned Migration Order

### Pass 1

- token foundation
- base UI primitives
- base admin patterns

### Pass 2

- migrate Pages section editor UI to use new admin/shared pieces

### Pass 3

- define shared public patterns
- SectionShell
- SectionHeading
- ActionGroup
- MediaFigure
- PageContainer

### Pass 4

- migrate Home/Content/Contact public sections to use shared public patterns

### Pass 5

- extend the same system to other admin domains
- Site Profile
- Header Nav
- Site Config

## 12. What Should Wait

These should wait until after the initial token/component passes:

- full public visual redesign of all sections
- deep client-side section-editor rewrite
- registry-driven field-schema system
- media migration into sections
- Orion-generated section payload architecture
- admin/public sub-token specialization beyond what is necessary

## 13. Success Criteria

This component-system phase is succeeding when:

1. Site Config meaningfully maps into a token foundation
2. admin and public both consume the same token base
3. repeated UI stops being rebuilt ad hoc
4. Pages section editor begins using shared admin patterns
5. public sections begin using shared public patterns
6. feature/template assemblies remain in `features/*`
7. the system becomes easier to extend, not more abstract and confusing

## 14. Guiding Rules

1. Do not flatten feature/template code into shared `components`.
2. Do not let shared components own domain logic.
3. Do not bypass tokens when a primitive/pattern should consume them.
4. If a pattern repeats three or more times, it should be evaluated for extraction.
5. Keep admin and public separate in composition, unified in token foundation.
6. Build the smallest stable foundation first, then migrate consumers onto it.