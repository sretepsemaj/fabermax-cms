---
kind: readme
domain: DES
status: current
---

# Picture First look

This part turns a site’s own palette and supported typefaces into visitor-page styles.

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [index.ts](index.ts) | Current | DES-LOOK-1..3, DES-PKG-1, DES-PRT-1, DES-SET-3 | Select the site look and assemble and insert the palette and lettering CSS. |
| [fonts.ts](fonts.ts) | Current | DES-LOOK-2 | Resolve catalogue names, aliases and stacks to supported local faces. |

`site.ts` and the not-found renderer call `applyOwnLook`; the package’s `fonts.ts` binds the font resolver to `fonts.json`.
