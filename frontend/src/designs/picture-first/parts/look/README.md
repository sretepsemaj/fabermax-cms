---
kind: readme
domain: DES
status: current
---

# Picture First look

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

DES-PRT-1/2: `usesOwnLook` is the selection used both for drawing and for the live adapter's conditional header load. Default documents get no additional stylesheet. In own look, Header receives resolved font stacks and the opaque header settings and returns its rules; Look never interprets header settings.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-LOOK-1..3, DES-PKG-1, DES-PRT-1, DES-SET-3 | `usesOwnLook`, `ownLookCss`, `applyOwnLook`: select palette and local faces, assemble and apply the additive stylesheet |
| `fonts.ts` | Current | DES-LOOK-2 | `fontResolver` binds the shared catalogue to a safe lookup by name, alias or stack |
