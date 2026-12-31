---
kind: readme
domain: DES
status: current
---

# Home

**Status:** Current
**Spec:** [Where things live](../../site/designs.md#where-things-live)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [tiles.ts](tiles.ts) | Current | DES-ORG-3 | `homeTiles` orders the editing steps and derives each tile's link and summary from current site data. |
| [appLook.ts](appLook.ts) | Current | DES-APP-1..3 | Read the FaberMax site's look for login, signup and the admin; fall back to the fixed theme and plain frame, logging each failure. |
| [components/](components/README.md) | Current | — | Tile presentation for the Home screen. |
| [admin/](admin/README.md) | Current | — | Home and account route implementations. |
