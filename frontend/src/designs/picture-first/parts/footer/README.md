---
kind: readme
domain: DES
status: current
---

# Picture First footer

**Status:** Current
**Spec:** [Five-screen page designs](../../../designs.md)

Every page uses `sharedFooter`; `homeFooter` is a compatibility alias for the same function. Full settings supply the footer’s own tagline; absent or partial options interpret only `show_site_name`, keeping the old markup and identity tagline even if `enabled` is supplied. Record IDs and timestamps are not needed for full settings. Featured, own-picture and doorway Home place this full footer after the opening presentation. The neutral `picture-first` preservation values are listed in the [operator instructions](../../../../../../backend/README.md#preserve-an-existing-picture-first-publication).

The four historical Classic keys share their delivered geometry. The opt-in layouts centre the groups, tighten the lanes, separate columns, or lead with a larger brand. Explicit name, width, brand arrangement and link grouping take priority over Classic branch defaults, including in brand-led navigation (twice the selected logo height). `homeRowSpace` reserves only the old row’s intrinsic height: inert, hidden text spans use the same safe labels, grouping and navigation lettering, so wrapping still contributes to layout. There is no second navigation or interactive link. Historical compact selectors in the configured stylesheet remain inert to preserve non-Home document bytes. The footer inherits the existing look; it does not apply stage-2 theme controls.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `index.ts` | Current | DES-FTR-1, DES-FTR-3, DES-HDR-1, DES-KEEP-1, DES-PKG-1, DES-PRT-1 | Settings interpretation, shared footer, inert Home row measurement and legacy call compatibility |
| `configured-styles.ts` | Current | DES-FTR-1 | Named-screen geometry for settings-driven layouts |
| `styles.ts` | Current | DES-FTR-3 | Shared, Home and content-page footer CSS fragments |
