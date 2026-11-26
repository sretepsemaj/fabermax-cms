---
kind: reference
domain: none
status: current
---

# Page Legacy Audit

## 1. Purpose

This is a retirement audit for the old non-`page.sections.v1` page systems for Home, Content, and Contact.

The goal is to identify which legacy files are still active, which are bridge/fallback only, which should be removable after migration, which appear removable now, and which areas need extra caution before deletion.

This audit is documentation-only. It does not delete code, migrate Content, migrate Contact, redesign Media, or change backend/API contracts.

## 2. Current source of truth

- Home: mixed state. New Home pages are seeded with `page.sections.v1`; public/admin Home use the new section engine when saved content has `schema: "page.sections.v1"`. Old Home template code remains bridge/fallback for legacy Home content and for the hard-coded `/` fallback when no CMS Home exists.
- Content: legacy template system is still active. Content does not yet use `page.sections.v1` in admin or public rendering.
- Contact: legacy template system is still active. Contact does not yet use `page.sections.v1` in admin or public rendering.
- Media: intentionally excluded from retirement scope in this audit. Media is mentioned only where shared page/editor dependencies also route through Media.

## 3. Home audit

### Route and public bridge

#### `frontend/src/pages/index.astro`
- Classification: Bridge.
- Why: This is still the real Astro route for `/`. It checks for a CMS page at `/`; if found it delegates to `CmsPageRenderer`, otherwise it renders the old hard-coded featured-media fallback.
- Reachability: Active route, but old hard-coded markup is fallback only.
- Before removal: CMS Home at `/` must be guaranteed in all environments, and product must accept removing the no-CMS-home fallback.

#### `frontend/src/features/pages/templates/home/public/template.astro`
- Classification: Active + Bridge.
- Why: Active for Home public rendering. It now branches: `page.sections.v1` renders via `PageSectionsRenderer`; non-v1 content renders the old Home template layout.
- Reachability: Imported by `features/pages/public/registry.ts`, used by `CmsPageRenderer` for Home pages.
- Before removal: Keep the file as the Home public entrypoint. Only the legacy branch/imports can be removed after all Home content is confirmed or migrated to `page.sections.v1`.

#### `frontend/src/features/pages/templates/home/public/layouts/registry.ts`
- Classification: Bridge.
- Why: Only used by the legacy branch in `home/public/template.astro` to map old `layout_variant` values to layout components.
- Before removal: Remove only after the legacy branch in `home/public/template.astro` is gone.

#### `frontend/src/features/pages/templates/home/public/layouts/HomeCenter.astro`
#### `frontend/src/features/pages/templates/home/public/layouts/HomeLeft.astro`
#### `frontend/src/features/pages/templates/home/public/layouts/HomeRight.astro`
- Classification: Bridge.
- Why: Legacy Home render components for old `layout_variant` content. Duplicated by new Home section public components under `templates/home/sections/public/*`.
- Before removal: All persisted Home pages must be `page.sections.v1`, and `home/public/template.astro` legacy branch must be removed.

### Legacy Home schema/defaults

#### `frontend/src/features/pages/templates/home/schema/content.ts`
- Classification: Bridge.
- Why: Normalizes old Home content for legacy public rendering and legacy admin editor. Also used by `home/admin/pageHeaderEditor.astro` while Home v1 intentionally skips the old page header card.
- Before removal: Remove after Home fallback editing/rendering is retired. Do not remove while any old Home content may still exist.

#### `frontend/src/features/pages/templates/home/schema/types.ts`
- Classification: Bridge.
- Why: Types for the old Home schema consumed by `schema/content.ts`, old admin sections, old public layouts, and `layouts.ts`.
- Before removal: Same as `schema/content.ts`.

#### `frontend/src/features/pages/templates/home/layouts.ts`
- Classification: Bridge.
- Why: Defines old Home alignment/layout values and normalization used by old Home schema/editor/layouts.
- Before removal: Remove after old Home schema/editor/public layout code is retired.

### Legacy Home admin editor

#### `frontend/src/features/pages/templates/home/admin/templateEditor.astro`
- Classification: Bridge.
- Why: Rendered by `PageContentSection.astro` only when Home content is not `page.sections.v1`.
- Before removal: Remove after old Home content is no longer supported in admin.

#### `frontend/src/features/pages/templates/home/admin/templateEditor.ts`
- Classification: Bridge.
- Why: Client initializer for old Home admin editor. Only loaded through old `sections/sectionsEditor.astro`.
- Before removal: Remove with old Home admin editor.

#### `frontend/src/features/pages/templates/home/admin/pageHeaderEditor.astro`
- Classification: Bridge.
- Why: In `EditPage.astro`, Home page header editor is shown only when Home is not `page.sections.v1`. New Home section flow skips this old header card.
- Before removal: Remove after old Home admin content path is gone.

#### `frontend/src/features/pages/templates/home/admin/seoEditor.astro`
- Classification: Active.
- Why: SEO remains page-owned and is rendered for Home in `EditPage.astro` regardless of `page.sections.v1`.
- Before removal: Do not remove as part of legacy Home retirement unless replaced by a shared SEO editor.

#### `frontend/src/features/pages/templates/home/admin/sections/sectionsEditor.astro`
- Classification: Bridge.
- Why: Old Home section list/editor. It creates old `content_json` and initializes `initHomeTemplateEditor`. Replaced for v1 Home by `PageSectionsEditor.astro`.
- Before removal: Remove after no Home pages need non-v1 editing.

#### `frontend/src/features/pages/templates/home/admin/sections/actionFields.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/layoutPicker.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/sectionCardMainLayout.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/imageField.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/sectionTemplate.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/layoutCards.astro`
#### `frontend/src/features/pages/templates/home/admin/sections/cardHeaderFields.astro`
- Classification: Bridge.
- Why: Subcomponents for old `home/admin/sections/sectionsEditor.astro`. The new Home `page.sections.v1` admin path uses shared `features/pages/sections/admin/*` plus `templates/home/sections/admin/*` instead.
- Before removal: Remove with old Home admin editor.

#### `frontend/src/features/pages/templates/home/admin/json/homeDom.ts`
#### `frontend/src/features/pages/templates/home/admin/json/readHomeJson.ts`
#### `frontend/src/features/pages/templates/home/admin/json/homeSectionsEditor.ts`
#### `frontend/src/features/pages/templates/home/admin/json/writeHomeJson.ts`
- Classification: Bridge.
- Why: Old Home client serialization and add/remove behavior for non-v1 content. Duplicated in purpose by `features/pages/sections/admin/pageSectionsEditorClient.ts` for the new path.
- Before removal: Remove with old Home admin editor.

### New Home section system for reference

#### `frontend/src/features/pages/templates/home/sections/*`
- Classification: Active.
- Why: Current Home `page.sections.v1` registry/defaults/admin/public implementation. This is not legacy.
- Before removal: Do not remove. This is the replacement path.

## 4. Content audit

Content has not been migrated to `page.sections.v1`; therefore most Content template files are active, not bridge-only.

### Public Content rendering

#### `frontend/src/features/pages/templates/content/public/template.astro`
- Classification: Active.
- Why: Main public renderer for CMS pages where `page.template === "content"`. Imported by `features/pages/public/registry.ts` and used by `CmsPageRenderer`.
- Before removal: Build Content `page.sections.v1` registry/admin/public renderers, migrate/seed Content pages to v1, and add a bridge branch like Home before retiring the legacy branch.

#### `frontend/src/features/pages/templates/content/public/layouts/registry.ts`
#### `frontend/src/features/pages/templates/content/public/layouts/ContentCenter.astro`
#### `frontend/src/features/pages/templates/content/public/layouts/ContentLeft.astro`
#### `frontend/src/features/pages/templates/content/public/layouts/ContentRight.astro`
- Classification: Active.
- Why: Current public layout renderers for old Content sections (`centered`, `image-left`, `image-right`).
- Before removal: Content public rendering must switch to `page.sections.v1`, and old Content fallback support must be retired.

### Content schema/defaults

#### `frontend/src/features/pages/templates/content/schema/content.ts`
- Classification: Active.
- Why: Normalizes current Content page JSON for public rendering and admin editing. It owns current defaults for legacy Content sections.
- Before removal: Content v1 migration must provide equivalent defaults/normalization, and old Content pages must be migrated or unsupported.

#### `frontend/src/features/pages/templates/content/schema/types.ts`
- Classification: Active.
- Why: Types for the current Content schema used by schema/admin/public/layout files.
- Before removal: Remove only after all old Content schema consumers are gone.

#### `frontend/src/features/pages/templates/content/layouts.ts`
- Classification: Active.
- Why: Current Content layout option and normalization helper used by Content schema/admin/public path.
- Before removal: Replace with Content v1 layout definitions in a Content section registry.

### Content admin editor

#### `frontend/src/features/pages/templates/content/admin/templateEditor.astro`
- Classification: Active.
- Why: Rendered by `PageContentSection.astro` for `page.template === "content"`.
- Before removal: Content admin must have a v1 editor path.

#### `frontend/src/features/pages/templates/content/admin/templateEditor.ts`
- Classification: Active.
- Why: Client initializer for current Content admin sections editor.
- Before removal: Remove only after Content v1 admin editor replaces it.

#### `frontend/src/features/pages/templates/content/admin/pageHeaderEditor.astro`
- Classification: Active.
- Why: Rendered by `EditPage.astro` for Content pages.
- Before removal: Replace with a shared page header/section model if Content page header becomes section-owned or otherwise redesigned.

#### `frontend/src/features/pages/templates/content/admin/seoEditor.astro`
- Classification: Active.
- Why: Rendered by `EditPage.astro` for Content SEO. SEO remains page-owned.
- Before removal: Do not remove unless replaced by shared SEO editor.

#### `frontend/src/features/pages/templates/content/admin/sections/sectionsEditor.astro`
- Classification: Active.
- Why: Current Content section editor; emits old `content_json` and initializes `initContentTemplateEditor`.
- Before removal: Content v1 admin path must exist and saved Content pages must be migrated or bridged.

#### `frontend/src/features/pages/templates/content/admin/sections/actionFields.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/layoutPicker.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/sectionCardMainLayout.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/imageField.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/sectionTemplate.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/layoutCards.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/cardHeaderFields.astro`
#### `frontend/src/features/pages/templates/content/admin/sections/bodyField.astro`
- Classification: Active.
- Why: Subcomponents of the current Content admin editor.
- Before removal: Remove after Content v1 editor fully replaces old Content editing.

#### `frontend/src/features/pages/templates/content/admin/json/contentDom.ts`
#### `frontend/src/features/pages/templates/content/admin/json/readContentJson.ts`
#### `frontend/src/features/pages/templates/content/admin/json/writeContentJson.ts`
#### `frontend/src/features/pages/templates/content/admin/json/contentSectionsEditor.ts`
- Classification: Active.
- Why: Current Content admin serialization/add/remove behavior.
- Before removal: Remove with old Content editor after Content v1 cutover.

## 5. Contact audit

Contact has not been migrated to `page.sections.v1`; therefore most Contact template files are active. Contact also has an extra demo route that appears safe to remove after review.

### Public Contact rendering

#### `frontend/src/features/pages/templates/contact/public/template.astro`
- Classification: Active.
- Why: Main public renderer for CMS pages where `page.template === "contact"`. Imported by `features/pages/public/registry.ts` and used by `CmsPageRenderer`.
- Before removal: Build Contact v1 registry/admin/public renderers, migrate/seed Contact pages to v1, and keep a bridge until old saved Contact content is handled.

#### `frontend/src/features/pages/templates/contact/public/sections/ContactSectionRenderer.astro`
- Classification: Active.
- Why: Routes current Contact legacy section types to public blocks.
- Before removal: Replace with Contact v1 public section rendering and retire old Contact fallback.

#### `frontend/src/features/pages/templates/contact/public/sections/ContactDetailsBlock.astro`
#### `frontend/src/features/pages/templates/contact/public/sections/ContactIntroBlock.astro`
#### `frontend/src/features/pages/templates/contact/public/sections/ContactFormBlock.astro`
- Classification: Active.
- Why: Current Contact public section block renderers.
- Before removal: Contact v1 public renderer must cover these content needs or explicitly remove them from product scope.

#### `frontend/src/features/pages/templates/contact/public/layouts/registry.ts`
#### `frontend/src/features/pages/templates/contact/public/layouts/ContactCenter.astro`
#### `frontend/src/features/pages/templates/contact/public/layouts/ContactLeft.astro`
#### `frontend/src/features/pages/templates/contact/public/layouts/ContactRight.astro`
- Classification: Unknown / likely legacy-adjacent.
- Why: These appear to be Contact layout renderers, but current `contact/public/template.astro` uses `ContactSectionRenderer.astro`, and direct imports were not found in the active Contact public path during this audit. They may be leftovers from an older Contact rendering approach.
- Before removal: Confirm with a targeted import/dead-code check and visual smoke of Contact pages. If no imports remain, these are candidates for removable now after review.

### Contact schema/defaults

#### `frontend/src/features/pages/templates/contact/schema/content.ts`
- Classification: Active.
- Why: Normalizes current Contact content for admin/public rendering. It also supports both the old `contact` shape and a newer block-ish `contact_details` shape.
- Before removal: Contact v1 migration must cover saved old and block-ish shapes or provide a migration.

#### `frontend/src/features/pages/templates/contact/schema/types.ts`
- Classification: Active.
- Why: Types for current Contact content consumed by schema/admin/public files.
- Before removal: Remove only after old Contact schema consumers are gone.

#### `frontend/src/features/pages/templates/contact/layouts.ts`
- Classification: Active.
- Why: Defines layout normalization used by Contact schema and admin editor.
- Before removal: Replace through Contact v1 registry/layout definitions.

### Contact admin editor

#### `frontend/src/features/pages/templates/contact/admin/templateEditor.astro`
- Classification: Active.
- Why: Rendered by `PageContentSection.astro` for `page.template === "contact"`.
- Before removal: Contact v1 admin editor must replace it.

#### `frontend/src/features/pages/templates/contact/admin/templateEditor.ts`
- Classification: Active.
- Why: Client initializer for current Contact admin sections editor.
- Before removal: Remove after Contact v1 admin cutover.

#### `frontend/src/features/pages/templates/contact/admin/pageHeaderEditor.astro`
- Classification: Active.
- Why: Rendered by `EditPage.astro` for Contact pages.
- Before removal: Replace only if Contact header becomes shared/v1-owned.

#### `frontend/src/features/pages/templates/contact/admin/seoEditor.astro`
- Classification: Active.
- Why: Rendered by `EditPage.astro` for Contact SEO. SEO remains page-owned.
- Before removal: Do not remove unless replaced by shared SEO editor.

#### `frontend/src/features/pages/templates/contact/admin/sections/sectionsEditor.astro`
- Classification: Active.
- Why: Current Contact section editor; emits old Contact `content_json` and initializes `initContactTemplateEditor`.
- Before removal: Contact v1 admin path must exist and old content must be migrated or bridged.

#### `frontend/src/features/pages/templates/contact/admin/sections/layoutPicker.astro`
#### `frontend/src/features/pages/templates/contact/admin/sections/sectionCardMainLayout.astro`
#### `frontend/src/features/pages/templates/contact/admin/sections/contactFields.astro`
#### `frontend/src/features/pages/templates/contact/admin/sections/sectionTemplate.astro`
#### `frontend/src/features/pages/templates/contact/admin/sections/layoutCards.astro`
- Classification: Active.
- Why: Subcomponents of the current Contact admin editor.
- Before removal: Remove after Contact v1 editor fully replaces old Contact editing.

#### `frontend/src/features/pages/templates/contact/admin/json/contactDom.ts`
#### `frontend/src/features/pages/templates/contact/admin/json/readContactJson.ts`
#### `frontend/src/features/pages/templates/contact/admin/json/writeContactJson.ts`
#### `frontend/src/features/pages/templates/contact/admin/json/contactSectionsEditor.ts`
- Classification: Active.
- Why: Current Contact admin serialization/add/remove behavior.
- Before removal: Remove with old Contact editor after Contact v1 cutover.

### Contact demo/experiment

#### `frontend/src/pages/contact-normalizer-demo.astro`
- Classification: Removable now / needs review.
- Why: Standalone demo route for Contact normalizer behavior. It imports `normalizeContactTemplateContent` but is not part of the CMS admin/public page flow.
- Before removal: Confirm the route is not intentionally exposed for stakeholder QA or docs. If not needed, this can be removed independently of Contact migration.

## 6. Shared dependencies

### Active shared page rendering and registry

#### `frontend/src/features/pages/public/components/CmsPageRenderer.astro`
- Classification: Active.
- Why: Shared public renderer for CMS pages. It fetches page/site data, selects a template from `cmsTemplateRegistry`, and wraps output in `BaseLayout`.
- Retirement note: Do not remove. It is the public bridge for all templates.

#### `frontend/src/features/pages/public/registry.ts`
- Classification: Active.
- Why: Maps `home`, `content`, `contact`, and `media` to public template components.
- Retirement note: Keep. Individual template entries should remain until their replacement renderers are wired.

#### `frontend/src/pages/[...path].astro`
- Classification: Active.
- Why: Catch-all CMS route for non-root pages. It delegates to `CmsPageRenderer`.
- Retirement note: Do not remove.

### Active shared admin page flow

#### `frontend/src/pages/admin/pages/[id].astro`
- Classification: Active.
- Why: Main admin page edit route. It loads page data/template metadata/media/site profile and renders `EditPage.astro`.
- Retirement note: Do not remove.

#### `frontend/src/features/pages/admin/components/editPage/EditPage.astro`
- Classification: Active.
- Why: Main page edit form shell. It conditionally hides old Home header when Home uses `page.sections.v1`; it still renders Content/Contact header and SEO editors.
- Retirement note: Keep. May need simplification after each template migrates.

#### `frontend/src/features/pages/admin/components/editPage/PageContentSection.astro`
- Classification: Active + Bridge.
- Why: Chooses between new Home `PageSectionsEditor` and old template editors for Home/Content/Contact/Media.
- Retirement note: This is a key migration bridge. Update it when Content and Contact get v1 paths; remove old template editor branches only after cutover.

#### `frontend/src/features/pages/admin/pageEditView.ts`
- Classification: Active.
- Why: Shared editor view model helper; not legacy-specific.
- Retirement note: Keep.

#### `frontend/src/features/pages/admin/pagesEditor.ts`
- Classification: Active.
- Why: Shared admin page editor client behavior for page settings/delete confirmation. Not template-specific.
- Retirement note: Keep.

### Active page create/update bridges

#### `frontend/src/pages/admin/action/pages/add.ts`
- Classification: Active + Bridge.
- Why: Current page creation path. It seeds Home with `createDefaultHomeSectionsContent()` but Content with `{}` and other templates from metadata/defaults.
- Retirement note: Update when Content/Contact are migrated to seed their v1 defaults. Do not remove.

#### `frontend/src/pages/admin/action/pages/update.ts`
- Classification: Active + Bridge.
- Why: Current page update path. For Home/Content/Contact/Media it reads `content_json`; if parsed content is `page.sections.v1`, it normalizes via `normalizePageSectionsContent`, otherwise preserves legacy object content.
- Retirement note: Keep through migration. Eventually this may become a general sections-aware update path.

### Shared `page.sections.v1` engine

#### `frontend/src/features/pages/sections/core/types.ts`
#### `frontend/src/features/pages/sections/core/normalize.ts`
#### `frontend/src/features/pages/sections/admin/PageSectionsEditor.astro`
#### `frontend/src/features/pages/sections/admin/SectionLibraryShell.astro`
#### `frontend/src/features/pages/sections/admin/SectionEditorShell.astro`
#### `frontend/src/features/pages/sections/admin/SectionActions.astro`
#### `frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts`
#### `frontend/src/features/pages/sections/public/PageSectionsRenderer.astro`
- Classification: Active.
- Why: Current new Home section system foundation. Not legacy.
- Retirement note: Keep and extend carefully for Content/Contact; avoid hardening Home assumptions into global behavior.

### Shared media/image dependency

#### `frontend/src/features/media/images/admin/components/ImagePathPicker.astro`
#### `frontend/src/features/media/images/core/paths.ts`
- Classification: Active shared dependency.
- Why: Used by legacy template image fields and new Home section image fields/public rendering.
- Retirement note: Not part of page legacy retirement. Keep.

### Backend template normalization

#### `backend/app/cms/templates/home.py`
- Classification: Bridge.
- Why: Backend still reports Home template metadata and can default/normalize old Home content. Frontend page creation now seeds Home v1, but backend may still normalize old Home input.
- Before removal: Backend/template service must intentionally recognize Home v1 defaults or no longer need template-specific old defaults.

#### `backend/app/cms/templates/content.py`
#### `backend/app/cms/templates/contact.py`
- Classification: Active.
- Why: Backend template definitions for active Content/Contact templates.
- Before removal: Content/Contact v1 backend default/normalization story must be decided.

#### `backend/app/services/cms_pages/_templates.py`
- Classification: Active shared dependency.
- Why: Normalizes page content using backend template registry for create/update.
- Retirement note: Do not remove. This is the backend compatibility boundary for all template content.

### Experiments/demos

#### `frontend/src/features/pages/pageBlocks/*`
#### `frontend/src/pages/page-blocks-demo.astro`
- Classification: Unknown / likely removable later or now after review.
- Why: Early page blocks experiment noted in the rebuild plan. Current CMS Home v1 path uses `features/pages/sections/*`, not `pageBlocks/*`; direct usage found only in `page-blocks-demo.astro`.
- Before removal: Confirm no one uses the demo route as reference. If not, it can be retired separately from Home/Content/Contact migration.

## 7. Proposed retirement order

### Can be cleaned now after review

1. `frontend/src/pages/contact-normalizer-demo.astro`
   - Standalone demo route; not part of active CMS flow.
2. `frontend/src/pages/page-blocks-demo.astro` and `frontend/src/features/pages/pageBlocks/*`
   - Early experiment, apparently only self-referenced by demo route.
3. Potentially `frontend/src/features/pages/templates/contact/public/layouts/*`
   - Only after confirming no imports remain and Contact public smoke still passes.

These should be separate cleanup commits/jobs, not mixed with migration work.

### Must wait for Home legacy cutover

- `frontend/src/pages/index.astro` hard-coded fallback branch.
- Legacy branch/imports inside `frontend/src/features/pages/templates/home/public/template.astro`.
- `frontend/src/features/pages/templates/home/public/layouts/*`.
- `frontend/src/features/pages/templates/home/schema/*`.
- `frontend/src/features/pages/templates/home/layouts.ts`.
- `frontend/src/features/pages/templates/home/admin/templateEditor.*`.
- `frontend/src/features/pages/templates/home/admin/pageHeaderEditor.astro`.
- `frontend/src/features/pages/templates/home/admin/sections/*`.
- `frontend/src/features/pages/templates/home/admin/json/*`.
- Backend old Home default in `backend/app/cms/templates/home.py`, if a v1-aware backend default replaces it.

### Must wait for Content migration

- All `frontend/src/features/pages/templates/content/admin/*` old editor files.
- All `frontend/src/features/pages/templates/content/public/*` old render/layout files.
- `frontend/src/features/pages/templates/content/schema/*`.
- `frontend/src/features/pages/templates/content/layouts.ts`.
- Backend Content old default in `backend/app/cms/templates/content.py`, if replaced by Content v1 default handling.

### Must wait for Contact migration

- All `frontend/src/features/pages/templates/contact/admin/*` old editor files.
- Current active Contact public files under `frontend/src/features/pages/templates/contact/public/template.astro` and `public/sections/*`.
- `frontend/src/features/pages/templates/contact/schema/*`.
- `frontend/src/features/pages/templates/contact/layouts.ts`.
- Backend Contact old default in `backend/app/cms/templates/contact.py`, if replaced by Contact v1 default handling.

### Fallback paths to keep temporarily

- `home/public/template.astro` legacy branch until all Home pages are v1.
- `PageContentSection.astro` old template editor branches until each template migrates.
- `pages/update.ts` legacy object preservation until old saved content has been migrated or explicitly abandoned.
- `CmsPageRenderer.astro` and `public/registry.ts` as the stable public rendering entrypoints.

## 8. Risks / cautions

- Saved legacy content risk: old Home/Content/Contact pages may still store non-v1 `content_json`. Removing normalizers/renderers before migration will silently break public pages or admin editing.
- Route risk: `/` is special. `frontend/src/pages/index.astro` still owns root and has a no-CMS fallback. Removing it requires confidence that CMS Home exists everywhere.
- Admin save risk: old template editors and new `PageSectionsEditor` both write `content_json`. Deleting old editors before Content/Contact migration would leave those templates without an edit surface.
- Backend default mismatch: frontend Home creation now seeds v1, but backend Home template default is still old shape. Decide whether backend should stay permissive or gain explicit v1 defaults before backend cleanup.
- Contact shape risk: Contact normalizer accepts both old `contact` and block-ish `contact_details` input. Migration must preserve or intentionally map both.
- Shared media risk: image picker/path helpers are used by both old and new systems. Do not delete media helpers as part of page legacy retirement.
- Demo route risk: demo/experiment routes are likely removable, but they may have been used for manual QA. Remove only in a reviewable cleanup pass.

## 9. Recommended next builder job

Next safest builder job:

Create a Content `page.sections.v1` migration MVP beside the existing legacy Content path.

Scope:
- Add `frontend/src/features/pages/templates/content/sections/` registry/defaults/admin/public for a minimal Content section type.
- Update `PageContentSection.astro` to use `PageSectionsEditor` for Content only when content is `page.sections.v1`.
- Update `content/public/template.astro` with the same bridge rule Home uses: render v1 via `PageSectionsRenderer` or Content-owned v1 renderer, otherwise keep legacy Content rendering.
- Update page creation so new Content pages seed v1 only after the bridge is proven.
- Do not remove old Content files in the same job.

Rationale: Content is the next migration step named in the rebuild plan, and it exercises generalizing the section engine without the special `/` routing risk of Home or the form/details complexity of Contact.
