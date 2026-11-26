---
kind: reference
domain: none
status: current
---

# Media Template Audit

Branch: `media-template-audit`

This is an audit/planning pass only. No code refactor, behavior change, commit, or push was performed.

## Read-first context

Requested docs checked first:

- `orion/workflows/component-system-plan.md`
- `orion/workflows/public-section-component-audit.md` was not present under that exact name; the adjacent current doc `orion/workflows/component--public-section-audit.md` was read instead.
- `orion/workflows/media-storage-audit.md`

Relevant context from those docs:

- Shared `components/*` should own reusable tokens, primitives, admin patterns, and public presentation patterns.
- Feature/template folders should keep domain logic, saved content contracts, registries, and actual template assemblies.
- Home/Content/Contact have moved to `page.sections.v1` with template-owned section registries/renderers that consume shared public wrappers.
- Media already has a separate inventory/library role: reusable media rows own files, variants, metadata, visibility, collection/category, and public detail URLs.
- Media deletion/asset management should remain in Media Manager; page/template deletion should remove references, not files.

## Current system summary

Media is currently a hybrid, but not in the same way as Home/Content/Contact.

It is:

- template-like for page-level presentation settings:
  - optional page header;
  - gallery source mode;
  - selected `media_role` and optional `collection`;
  - display toggles;
  - page-level gallery links.
- inventory-like for actual content:
  - gallery items are loaded from reusable `Media` rows;
  - images, thumbnails, metadata, visibility, collection/category, and public item URLs live in the Media domain;
  - the Media page/template does not store individual gallery item blocks in page JSON.

That means Media should not be treated as just another `page.sections.v1` page-builder template. It is a gallery/index view over an inventory system, with a small template-owned query/display configuration.

## Ownership map

### Public Media page rendering

Owned by:

- `frontend/src/features/pages/public/registry.ts`
  - registers `media` to the Media public template.
- `frontend/src/features/pages/templates/media/public/template.astro`
  - normalizes Media page content;
  - reads `source`, `page_header`, `display`, and `links`;
  - calls `getMedia()` with `media_role`, optional `collection`, `limit: 24`, and `sort: sort_order`;
  - converts API rows with `toImageMediaViewItems()`;
  - dispatches to a Media gallery layout component.
- `frontend/src/features/pages/templates/media/public/layouts/registry.ts`
  - maps `layout_variant` to layout components.
- `frontend/src/features/pages/templates/media/public/layouts/ImageGrid.astro`
  - owns current gallery card/grid markup;
  - renders `item.thumb_path ?? item.file_path`;
  - links each item to `item.public_href` when available;
  - conditionally shows title, description, price, collection, and materials.
- `frontend/src/features/pages/templates/media/schema/content.ts`
  - frontend default and normalization for the Media template content JSON.
- `frontend/src/features/pages/templates/media/schema/types.ts`
  - frontend type contract for Media template content.

Media also relies on reusable media-domain public helpers:

- `frontend/src/features/media/public/api.ts`
  - public media API fetch wrapper.
- `frontend/src/features/media/images/core/normalize.ts`
  - converts generic media rows to image gallery view items.
- `frontend/src/features/media/images/core/paths.ts`
  - builds image public detail hrefs.
- `frontend/src/features/media/core/mediaPaths.ts`
  - shared media public path helper used elsewhere.

### Media admin editing for the page template

Owned by:

- `frontend/src/features/pages/admin/components/editPage/PageContentSection.astro`
  - routes `page.template === 'media'` to `ImageTemplateEditor`.
  - routes Home/Content/Contact to `PageSectionsEditor` instead.
- `frontend/src/features/pages/admin/components/editPage/EditPage.astro`
  - adds `data-image-template-editor` to the edit form for Media pages.
- `frontend/src/features/pages/templates/media/admin/templateEditor.astro`
  - renders hidden `content_json` and the Media template editor subpanels.
- `frontend/src/features/pages/templates/media/admin/templateEditor.ts`
  - initializes Media template JSON syncing.
- `frontend/src/features/pages/templates/media/admin/json/*`
  - reads/writes Media template content JSON from DOM fields.
- `frontend/src/features/pages/templates/media/admin/source/sourceEditor.astro`
  - owns `source.mode`, `source.media_role`, and `source.collection` controls.
- `frontend/src/features/pages/templates/media/admin/display/*`
  - owns gallery layout and visible-field toggles.
- `frontend/src/features/pages/templates/media/admin/links/*`
  - owns optional page-level gallery links.
- `frontend/src/features/pages/templates/media/admin/pageHeaderEditor.astro`
  - owns page header fields, though this is currently separate from `templateEditor.astro` and should be checked before any cleanup because it may be legacy/unused wiring.
- `frontend/src/features/pages/templates/media/admin/seoEditor.astro`
  - delegates to the shared page SEO editor.

The actual Media inventory/admin manager is separate from the page-template editor:

- `frontend/src/pages/admin/media/index.astro`
- `frontend/src/pages/admin/media/images/index.astro`
- `frontend/src/pages/admin/media/images/edit.astro`
- `frontend/src/features/media/admin/components/MediaIndexPage.astro`
- `frontend/src/features/media/images/admin/components/ImageMediaPage.astro`
- `frontend/src/features/media/images/admin/components/EditImageMediaPage.astro`
- `frontend/src/features/media/admin/api.ts`
- `frontend/src/features/media/images/admin/components/ImagePathPicker.astro`

Backend Media ownership, needed for understanding the relationship:

- `backend/app/cms/templates/media.py`
  - backend default/normalization for Media page template content.
- `backend/app/models/media.py`
  - canonical media inventory row: `file_key`, `media_type`, `media_role`, `status`, `is_featured`, file/thumb paths, collection/category/tags/materials/price, soft delete fields, etc.
- `backend/app/schemas/media.py`
  - API media item/labels schema.
- `backend/app/api/endpoints/public/media.py`
  - public list/labels/featured endpoints.
- `backend/app/api/endpoints/admin/media.py`
  - admin list/get/upload/save/delete endpoints.
- `backend/app/services/media/*`
  - query, upload, storage, serialization, save/delete mechanics.

## Is Media using `page.sections.v1`?

No.

Home/Content/Contact public templates call:

- `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
- their template-owned section registries under `templates/<template>/sections/`

Media does not. Media public rendering goes directly through:

- `frontend/src/features/pages/templates/media/public/template.astro`
- `frontend/src/features/pages/templates/media/public/layouts/*`

Media admin also does not use `PageSectionsEditor`; `PageContentSection.astro` explicitly sends Media to `ImageTemplateEditor` while Home/Content/Contact go to `PageSectionsEditor`.

## Public render assessment

### Current structure

The public Media page is small:

1. Normalize page JSON.
2. Fetch reusable media rows from the public media API.
3. Render optional page header.
4. Render optional gallery links.
5. Render an image grid layout.

There is only one current layout variant: `grid`.

### Duplicated vs unique markup

Duplicated/shared-looking markup:

- page header stack resembles the shared `SectionHeading` pattern:
  - eyebrow;
  - heading;
  - intro/body text;
  - tokenized text/muted colors.
- outer max-width/gutter resembles `PageContainer`.
- page-level gallery links resemble an `ActionGroup`/Button use case.
- gallery cards/panels use repeated tokenized radius, border, panel, and text classes that could optionally use `PublicPanel` or another local gallery card helper.

Unique/domain-specific markup:

- API-backed gallery item loop over `ImageMediaViewItem[]`.
- use of `thumb_path ?? file_path` for thumbnail grid display.
- link target is `item.public_href`, derived from Media row taxonomy/path identity.
- visible fields are controlled by Media template display toggles: title, description, price, collection, materials.
- gallery item metadata comes from reusable inventory rows, not section content.

### Relationship to existing shared public wrappers

Current shared public wrappers now exist:

- `frontend/src/components/public/SectionShell.astro`
- `frontend/src/components/public/PageContainer.astro`
- `frontend/src/components/public/SectionHeading.astro`
- `frontend/src/components/public/ActionGroup.astro`
- `frontend/src/components/public/MediaFigure.astro`
- `frontend/src/components/public/PublicPanel.astro`

Home/Content/Contact public sections already consume these wrappers.

Media public rendering does not currently consume them. It hand-codes section/container/header/link/grid card classes.

### Should Media adopt shared `components/public/*`?

Partially, not as a full migration to the Home/Content/Contact section model.

Useful low-risk wrapper adoption:

- `SectionShell` for the outer section spacing/surface.
- `PageContainer` for the content width/gutter.
- `SectionHeading` for the optional page header.
- possibly `ActionGroup` or `Button` for page-level gallery links if multiple generic links are enough.

Use caution with:

- `MediaFigure`: current `MediaFigure` is for one figure with optional link and image shape. It can be useful for individual images, but Media gallery cards need thumbnail-first behavior plus inventory metadata and public detail links. A local `MediaGalleryCard` or `ImageGrid` should continue to own that assembly.
- `PublicPanel`: could help card surface consistency, but forcing every gallery item through a generic panel risks making inventory/gallery design less flexible.

Overall: Media should keep its own render components and borrow only low-level/shared public patterns where they remove obvious repeated shell/header/link code.

## Admin flow assessment

### Media page-template editor

The Media page-template editor is custom and compact. It stores one hidden `content_json` payload and syncs a small set of controls into that JSON.

Strengths:

- It is much simpler than a page-builder section editor.
- It has a clear saved contract matching backend defaults in `backend/app/cms/templates/media.py`.
- Source selection is intentionally query-like (`media_role`, optional collection), which matches Media's inventory nature.
- Display controls are gallery-level options, not per-section layout composition.

Odd or legacy areas:

- `pageHeaderEditor.astro` exists as a separate Media page-header editor, but the current `templateEditor.astro` only renders Source, Display, and Links panels. The JSON reader still reads `[data-image-header-field]` and `[data-image-header-toggle]`, so this should be checked before future cleanup. If the page-header editor is not mounted elsewhere, header editing may be incomplete or stale.
- Some Media template admin panels still hand-code local card shells (`rounded... border... bg-white... p-4`) instead of consistently using `AdminCard`/`AdminSection`/shared admin wrappers.
- `linksEditor.astro` uses a raw `<button>` with token classes rather than the shared `Button` primitive.

### Media inventory/admin manager

The Media Manager is already largely migrated to the shared admin component system:

- `AdminPageShell width="content"`
- `AdminPageHeader`
- `AdminCard`
- `AdminSection`
- `AdminField`
- `AdminInput`
- `AdminSelect`
- `AdminTextarea`
- `AdminToggleRow`
- `AdminActionRow`
- `AdminToolbar`
- `Button`

It preserves native file inputs, upload/edit/delete form contracts, and media metadata fields. This is stable enough for MVP.

Highest-value admin cleanup, if any:

1. Verify and fix the Media page-header editor wiring if it is currently unused or not displayed.
2. Lightly align Media template editor panels with shared admin wrappers/primitives.
3. Keep file inputs native and preserve upload/save/delete form names.
4. Do not redesign the Media Manager inventory flow in the same pass as public wrapper adoption.

## Relationship to upload/media library system

Media page/template content does not directly own files. It owns a query/display configuration.

The actual assets are reusable `Media` rows:

- `media_role` identifies usage/purpose, defaulting to `media_image` for library/gallery assets.
- `file_path` and `thumb_path` are persisted on the row.
- `collection`, `category`, `slug`, `sort_order`, `tags`, `materials`, `price`, `status`, and `is_featured` provide inventory/gallery metadata.
- public rendering fetches rows through `/public/v1/media` filters and renders the resulting inventory list.

This differs from Home/Content/Contact section images:

- Home/Content/Contact sections store selected image references inside page section JSON.
- They use the shared picker/upload engine and pass roles like `home_image`, `content_image`, or `contact_image`.
- Their public renderers consume section-owned content and call `resolveCmsImageSrc()`.

Media should remain the main inventory/gallery owner. Other page templates should reference media assets but should not become asset managers. Reusable asset creation, metadata editing, deletion, role filters, and library/gallery inventory should stay under Media Manager.

## Component-system fit

Recommended direction: A. keep Media mostly template-owned, only borrowing a few public wrappers.

Why not B, a full migration like Home/Content/Contact:

- Media is not a stack of authored page sections.
- Its central behavior is querying and displaying reusable media inventory rows.
- The saved content contract is a small query/display config, not `page.sections.v1`.
- Public gallery cards need media-row metadata, thumbnails, public detail links, and inventory visibility semantics.

Why not C, a totally separate path with no shared components:

- Media's outer page shell, heading, container, and action links are ordinary public presentation patterns.
- Shared wrappers can improve visual consistency without changing ownership.
- Home/Content/Contact have already proven `SectionShell`, `PageContainer`, and `SectionHeading` as useful wrappers.

Best fit:

- Keep `frontend/src/features/pages/templates/media/*` as the owner of Media template schema, admin editor, public template, layout registry, and gallery layout components.
- Let Media consume `components/public/*` for shell/header/link consistency.
- Keep gallery item/card assembly local to Media unless multiple non-Media gallery/inventory views emerge.

## MVP recommendation

For MVP, leave Media mostly alone.

A small cleanup is worthwhile, but should be narrow:

1. Verify the Media page-header editor path and restore/remove stale wiring as needed.
2. Optionally update `media/public/template.astro` to use `SectionShell`, `PageContainer`, and `SectionHeading` for the outer/header structure.
3. Optionally use shared `Button`/`ActionGroup` for gallery links if the current link list fits that API.
4. Keep `ImageGrid.astro` template-owned.
5. Keep the Media Manager inventory/admin flow as-is unless a specific bug is found.

Do not migrate Media to `page.sections.v1` for MVP.

## Future migration recommendation

A future Media pass can be incremental:

- Public wrapper pass:
  - wrap the Media template with `SectionShell`/`PageContainer`/`SectionHeading`;
  - preserve output and query behavior.
- Gallery card polish pass:
  - decide whether a local `MediaGalleryCard.astro` makes `ImageGrid.astro` easier to maintain;
  - keep it under `features/pages/templates/media/public/layouts/` or a Media-owned public components folder.
- Layout expansion pass:
  - add new Media-owned layout variants only when real gallery needs appear, e.g. masonry, list, featured-first.
- Admin cleanup pass:
  - align template editor panels with shared admin wrappers;
  - verify header editing;
  - preserve `content_json` contract.
- Media library pass:
  - improve role/collection filters and domain asset visibility in Media Manager, not in generic page sections.

Only consider a fuller section-style migration if Media later needs authored content blocks around the gallery. Even then, a likely better shape would be a Media template with optional intro/footer sections plus a Media-owned gallery block, not a generic conversion of inventory rows into page sections.

## Risks / things not to overbuild

Avoid:

- forcing Media into `page.sections.v1` just for architectural symmetry;
- over-generalizing gallery/inventory behavior into generic page sections;
- moving Media row metadata, upload, delete, or inventory filters into page-template section code;
- making Home/Content/Contact section images behave like Media inventory rows by default;
- creating a generic gallery system before there are multiple real gallery consumers;
- hiding Media's query/display contract behind too much abstraction;
- mixing reusable asset management with page-layout composition too tightly;
- treating folder paths as taxonomy; DB metadata remains canonical;
- deleting media files when removing pages/templates/references;
- redesigning Media Manager during a public wrapper cleanup.

## Practical conclusion

Media should mostly stay its own system.

It should adopt a few shared public components for shell, container, heading, and maybe action links, because those are presentational and already shared across Home/Content/Contact. But the gallery query, layout registry, card metadata, thumbnail selection, public detail links, and inventory/admin manager should remain Media-owned.

Recommended next step:

- Do one small Media cleanup pass: verify/fix the page-header editor wiring and optionally wrap the public Media template with `SectionShell`, `PageContainer`, and `SectionHeading` while leaving `ImageGrid.astro`, the media API query, and the Media Manager unchanged.

## Verification

Run for this doc-only pass:

```bash
cd /opt/fabermax/repos/cms && git diff --check
```
