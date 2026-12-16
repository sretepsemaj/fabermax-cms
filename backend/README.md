---
kind: readme
domain: none
status: current
---

# Backend

The saved-copy and Picture First page-fidelity import requirements and evidence are in
[site import](app/services/site_import/README.md); CLI entry points are under
`app/utils/scripts/`. Backend tests use temporary databases, never real data.

## Preserve an existing Picture First publication

First inspect `ops/live.sh keep_picture_first_look.py --site <slug>` (dry run). Only if the list is correct, run `ops/live.sh keep_picture_first_look.py --site <slug> --apply`. The command requires an existing installation, site and header. If there is no footer row it plans a new one for that site only. It lists the old and new value of every changed field, then commits the approved changes in one transaction. A second run on the preserved settings writes nothing.

The preserved header settings are:

| Controls | Values (in order) |
|---|---|
| `layout_preset`, `sticky`, `header_height`, `content_width`, `text_direction` | `picture-first`, `false`, `standard`, `site`, `ltr` |
| `show_site_name_with_logo`, `brand_font_size`, `brand_font_weight`, `brand_letter_spacing`, `brand_gap`, `brand_max_logo_height` | `false`, `md`, `semibold`, `normal`, `normal`, `md` |
| `nav_font_size`, `nav_font_weight`, `nav_text_transform`, `nav_letter_spacing`, `link_spacing` | `md`, `normal`, `none`, `normal`, `normal` |
| `show_bottom_border`, `border_thickness` | `true`, `thin` |

The plan sets `show_children_as_dropdown=false` on each parent, even if all its children are drafts or hidden. It leaves the children, menu membership, order, labels, SEO, publication and content alone. This keeps the old per-screen header and compact Home while galleries and related-page rows still work. Changing a header control or turning on Home or a dropdown opts into the measured header.

For the footer, the plan sets:

| Controls | Preserved values |
|---|---|
| `enabled`, `layout_preset`, `content_width`, `text_direction` | `true`, `picture-first`, `full`, `ltr` |
| `show_logo`, `show_site_name`, `brand_layout`, `logo_max_height` | `false`, the previous name switch (`true` if absent), `stacked`, `sm` |
| `show_page_links`, `show_custom_links`, `link_layout` | `true`, `false`, `inline` |
| `show_tagline`, `content.tagline` | If the trimmed identity tagline was visible, `true` and that text; otherwise `false` and leave the stored footer text alone |
| `show_social_links`, `show_copyright` | `false`, `false` (keep stored social/custom links and copyright mode/text) |
| `show_top_border`, `border_thickness` | `true`, `thin` |

An already-preserved `picture-first` header and its menu are left alone during the footer step. For an unpreserved header the command refuses before writing if Home is publicly enabled, Home has populated doors, an orphan would be promoted, own-look lettering or centring cannot be matched, or the requested site or settings are missing. No theme, identity, page content or saved visitor copy is rewritten. Apply on a live site is an operator step, after migration and inspection of the dry run.

| Entry | Purpose |
|---|---|
| [app/](app/README.md) | Application and services |
| [tests/](tests/README.md) | Backend test policy, layout and import verification |
| `alembic.ini` | Migration configuration |
| `pytest.ini` | Test configuration |
| `requirements-dev.txt` | Development dependencies |
