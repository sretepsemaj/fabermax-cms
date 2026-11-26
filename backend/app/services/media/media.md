---
kind: spec
domain: MED
status: planned
appendix: none
---

# Picture details

**Status:** Planned. Governing spec for the `MED` domain
([registry](../../../../architecture.md#domain-code-registry)), covering the picture details kept
in `backend/app/services/media/`.

## Contents

| Area | Clauses | Status |
|---|---|---|
| [Details](#details) | MED-SIZE-1, MED-SQS-1 | 2 Planned |

## Details

### MED-SIZE-1

**A picture has a size, kept as written.**
A picture MUST have an optional Size, kept as free display text exactly as typed, edited in the
admin picture card beside Price and shown on the picture's public page when set.

*Why:* an artist states size in her own words, such as "19 x 26 inches (image size)".

Status: Planned · Verified by: not built

### MED-SQS-1

**A site's picture details can be recovered from Squarespace.**
A script MUST fill a site's pictures' size, price, medium and notes from saved Squarespace gallery
pages, exactly as written there, matching each by category and title; without `--apply` it MUST
change nothing and report what it would change, and it MUST report every item it cannot match.

*Why:* the import from Squarespace lost every price and size; her own words must come back intact.

Status: Planned · Verified by: not built
