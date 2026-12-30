---
kind: readme
domain: none
status: current
---

# Component Tokens

Theme tokens give components named values for colour, type, spacing and controls.

| Entry | Clauses | Purpose |
|---|---|---|
| [siteConfig.ts](siteConfig.ts) | — | Convert a resolved site theme into component tokens. |
| [scale.ts](scale.ts) | — | Map text, spacing, motion and picture choices to scale values. |
| [defaults.ts](defaults.ts) | — | Fallback values for each token group. |
| [types.ts](types.ts) | — | Token groups and CSS variable map types. |
| [cssVars.ts](cssVars.ts) | — | Convert tokens into a CSS variable map or inline declaration string. |
| [index.ts](index.ts) | — | Export token types, defaults and conversion functions. |

`admin/site-settings/core/theme/styleVars.ts` calls `siteThemeToTokens` and passes its result to `siteTokensToCssVars`.
