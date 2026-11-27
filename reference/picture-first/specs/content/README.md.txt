---
kind: readme
domain: CNT
status: planned
---

# src/content/

A site's page files and the checks they pass before a build.

**Status:** Planned — bounded reader/check implemented; generator enforcement unbuilt.
**Spec:** [Content](content.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `content.md` | Current | CNT | Spec |
| [site-reader.ts](site-reader.ts) | Current | CNT-CHK-1, CNT-SRC-1 | Bounded data reader and pre-build check API |
| [reader-reference.md](reader-reference.md) | Current | — | Interface, conventions and security assumptions |
| [tests](../../tests/content/site-reader.test.ts) | Current | — | Temporary fabricated-site tests; not generator evidence |
