---
kind: readme
domain: DES
status: current
---

# frontend/src/designs/picture-first/screens/

Named screen classes let templates write responsive CSS for the five viewing sizes.

**Status:** Current
**Spec:** [Five-screen page designs](../../designs.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [screens.ts](screens.ts) | Current | DES-SCR-1 | Tested viewport sizes, screen selection and named CSS media definitions. |
| [resolve-screen-media.ts](resolve-screen-media.ts) | Current | DES-SCR-1, DES-SID-1 | Expand named screen queries into browser media conditions. |
| [stylesheet-check.ts](stylesheet-check.ts) | Current | DES-PKG-1 | Flag unnamed width queries and unsupported viewport height units in embedded CSS. |

Templates and parts call `screensCss` and `resolveScreenMedia`; `stylesheet-check.ts` reads the embedded skin styles.
