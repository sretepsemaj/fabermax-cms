---
kind: readme
domain: none
status: current
---

# Header navigation

`core/layoutPresets.ts` supplies the real admin catalogue. `core/types.ts`, `core/normalize.ts` and `admin/forms/headerNavForm.ts` carry the optional `picture-first` original-responsive layout through load and save. This choice does not change the default layout. Classic still uses its existing public components; Picture First interprets the same typed settings in `designs/picture-first/parts/header`.

| Entry | Purpose |
|---|---|
| `core/` | Types, normalization and presets |
| `admin/` | Editor and form payload; the layout card explains Picture First’s responsive Menu when that design is selected |
| `public/` | Public API reader and Classic layouts |
