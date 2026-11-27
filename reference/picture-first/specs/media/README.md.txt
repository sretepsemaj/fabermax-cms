---
kind: readme
domain: MED
status: current
---

# src/media/

Each site's originals in the media store, and its library of images, pieces and documents.

**Status:** Current. Library validation, reader, image/document lookup and soft-image list built.
Document records accept only lowercase SHA-256 `.pdf` filenames, not paths; validation does
not store files or verify bytes, hashes or MIME types. Physical document storage and future
import/generator document handling remain gaps. Documents are optional for legacy image-only
libraries; explicit empty lists are preserved. Piece medium is required, size and price optional
(and nonblank when supplied). See the spec for validation boundaries.
**Spec:** [Media](media.md)

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| `media.md` | Current | MED | Spec |
| `library.ts` | Current | MED-DOC-1, MED-LIB-1, MED-SIZE-2 | Validated site libraries, ID lookup and soft-image reporting |
