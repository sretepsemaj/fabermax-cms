---
kind: reference
domain: none
status: current
---

# Site Config Theme System

## Goal
Keep Site Identity & Theme simple for MVP while creating a clean structure that can grow into page, header, and footer overrides later.

## MVP approach
- Use a small curated system-font registry.
- Let Orion choose only from supported font keys.
- Resolve font inheritance in one shared theme resolver.
- Keep brand and nav fonts optional.
- Treat blank brand/nav as "inherit primary".

## Folder shape
```text
frontend/src/features/siteConfig/core/theme/
  index.ts
  defaults.ts
  fonts.ts
  resolver.ts
  styleVars.ts
```

## Responsibilities

### `fonts.ts`
- Defines the supported font keys.
- Defines user-facing labels.
- Defines the CSS stacks for each key.
- Maps broad Orion language like `professional` or `classic` into supported keys.
- Exposes helpers for:
  - `resolveSiteFontKey`
  - `resolveSiteFontStack`
  - `siteFontLabelForValue`

### `defaults.ts`
- Defines the default resolved theme.
- Defines the default font key for the site.
- Defines fallback colors, layout, and radius values.

### `resolver.ts`
- Resolves partial theme input into a fully usable theme.
- Resolves font inheritance:
  - `primary`
  - `brand -> primary when null`
  - `nav -> primary when null`
- Resolves known font keys into CSS stacks.
- Tolerates older raw string values for backward compatibility.

### `styleVars.ts`
- Converts a resolved theme into CSS custom properties.
- Keeps runtime CSS output separate from theme resolution.

### `index.ts`
- Re-exports the public theme API for the rest of the app.

## MVP font registry
- `system-sans`
- `arial`
- `trebuchet`
- `verdana`
- `georgia`
- `times`

## Resolver rules
- `primary_font` should always resolve to a real CSS stack.
- `brand_font` should inherit primary when unset.
- `nav_font` should inherit primary when unset.
- Preview and public rendering should both use the same resolved theme output.

## Orion rules
- Orion should never invent arbitrary font stacks for MVP.
- Orion should choose from supported font keys or broad style words that map to supported font keys.
- Examples:
  - `professional` -> `system-sans`
  - `modern` -> `system-sans`
  - `classic` -> `georgia`
  - `friendly` -> `trebuchet`

## Long-term direction
- Keep Site Config as the base theme source.
- Later allow partial override themes for:
  - page
  - header
  - footer
- The resolver should eventually support:
  - `resolveSiteTheme(baseTheme, overrideTheme?)`
