---
kind: readme
domain: none
status: current
---

# Local own-look fonts

Authoritative catalogue: `frontend/src/designs/picture-first/fonts.json`; portable wrapper:
`fonts.ts`. Each face records its original source URL, basename, weight, format and upstream
Unicode range. Acquired on 2026-12-15 from each family's Google CSS2 stylesheet with a modern
browser User-Agent, then its latin and latin-ext fonts.gstatic.com files. No conversion,
subsetting, renaming or font editing was performed. Hashed Google URLs identify the acquired
font versions. Each family's README records the exact stylesheet request.

Each licence was downloaded separately from google/fonts and verified byte-for-byte against
commit `99c71a05dd6b9e1224bd42d3ecef52ad91f72f65`. Six families use SIL Open Font License 1.1;
Ubuntu uses its own Ubuntu Font Licence 1.0 in UFL.txt. The catalogue/validation also permits
original upstream TrueType and Apache License 2.0; neither was needed for this acquisition.

| Family folder | Faces | Licence |
|---|---|---|
| [jost/](jost/README.md) | 400, 500, 600, 700 WOFF2 | Own OFL.txt |
| [cormorant/](cormorant/README.md) | 400, 500, 600, 700 WOFF2 | Own OFL.txt |
| [montserrat/](montserrat/README.md) | 400, 500, 600, 700 WOFF2 | Own OFL.txt |
| [roboto/](roboto/README.md) | 400, 500, 600, 700 WOFF2 | Own OFL.txt |
| [namdhinggo/](namdhinggo/README.md) | 400, 500, 600, 700 WOFF2 | Own OFL.txt |
| [rubik-storm/](rubik-storm/README.md) | 400 WOFF2; normal browser weight synthesis | Own OFL.txt |
| [ubuntu/](ubuntu/README.md) | 400, 500, 700 WOFF2; browser matching uses 700 for missing 600 | Own UFL.txt |

Every family has latin/ and latin-ext/ subset directories, with original filenames. Repeated
weight declarations may reference the same original variable file. Published pages never
request these acquisition URLs: local /fonts/ URLs receive the site/export prefix once.
The production exporter stages this complete tree, including each original font and licence,
into its temporary public directory and final artifact; callers need not copy fonts.
