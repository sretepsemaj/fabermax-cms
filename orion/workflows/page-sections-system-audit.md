---
kind: reference
domain: none
status: current
---

# Page Sections System Audit

## 1. Purpose

This is a post-migration audit of the current Pages section system on `page-rebuild` after:

- Home was moved to `page.sections.v1`.
- Content was moved to `page.sections.v1`.
- Contact was moved to `page.sections.v1`.
- Old Home/Content/Contact legacy template editors, schema normalizers, and public layout/render paths were retired.
- The old `pageBlocks` experiment was removed.

This is a documentation-only audit. It does not delete files, migrate data, redesign Media, or change backend/API behavior.

The goal is to identify whether any additional cleanup is needed before merging `page-rebuild` to `main` and moving on to the component/token/building-block phase.

## 2. Current active architecture

### Shared section engine

The active shared engine is under:

```text
frontend/src/features/pages/sections/
  core/types.ts
  core/normalize.ts
  admin/PageSectionsEditor.astro
  admin/SectionLibraryShell.astro
  admin/SectionEditorShell.astro
  admin/SectionActions.astro
  admin/pageSectionsEditorClient.ts
  public/PageSectionsRenderer.astro
```

Responsibilities today:

- defines the `page.sections.v1` JSON shape
- normalizes section records enough for rendering/editing
- provides the admin section picker
- provides the admin section list/editor shell
- serializes sections back into the existing hidden `content_json` form field
- provides the public section renderer entrypoint

### Template-owned section implementations

Home, Content, and Contact now own their section definitions under template-specific folders:

```text
frontend/src/features/pages/templates/home/sections/
frontend/src/features/pages/templates/content/sections/
frontend/src/features/pages/templates/contact/sections/
```

Each template family currently has:

```text
sections/types.ts
sections/defaults.ts
sections/registry.ts
sections/admin/*
sections/public/*
```

This matches the intended hybrid model from the rebuild plan:

- shared engine
- template-owned section registries/defaults/admin/public implementations

### Home current state

Home is now section-based in the active frontend path.

Active files:

```text
frontend/src/features/pages/templates/home/public/template.astro
frontend/src/features/pages/templates/home/sections/defaults.ts
frontend/src/features/pages/templates/home/sections/registry.ts
frontend/src/features/pages/templates/home/sections/admin/HeroSectionEditor.astro
frontend/src/features/pages/templates/home/sections/admin/ImageLinkTextEditor.astro
frontend/src/features/pages/templates/home/sections/public/HeroSection.astro
frontend/src/features/pages/templates/home/sections/public/ImageLinkTextSection.astro
```

The old Home template editor/schema/public layout stack has been removed.

### Content current state

Content is now section-based in the active frontend path.

Active files:

```text
frontend/src/features/pages/templates/content/public/template.astro
frontend/src/features/pages/templates/content/sections/defaults.ts
frontend/src/features/pages/templates/content/sections/registry.ts
frontend/src/features/pages/templates/content/sections/admin/ContentHeroSectionEditor.astro
frontend/src/features/pages/templates/content/sections/admin/RichTextSectionEditor.astro
frontend/src/features/pages/templates/content/sections/admin/ImageLinkTextSectionEditor.astro
frontend/src/features/pages/templates/content/sections/public/ContentHeroSection.astro
frontend/src/features/pages/templates/content/sections/public/RichTextSection.astro
frontend/src/features/pages/templates/content/sections/public/ImageLinkTextSection.astro
```

The old Content template editor/schema/public layout stack has been removed.

### Contact current state

Contact is now section-based in the active frontend path.

Active files:

```text
frontend/src/features/pages/templates/contact/public/template.astro
frontend/src/features/pages/templates/contact/sections/defaults.ts
frontend/src/features/pages/templates/contact/sections/registry.ts
frontend/src/features/pages/templates/contact/sections/admin/ContactIntroSectionEditor.astro
frontend/src/features/pages/templates/contact/sections/admin/ContactDetailsSectionEditor.astro
frontend/src/features/pages/templates/contact/sections/admin/ContactFormBlockSectionEditor.astro
frontend/src/features/pages/templates/contact/sections/public/ContactIntroSection.astro
frontend/src/features/pages/templates/contact/sections/public/ContactDetailsSection.astro
frontend/src/features/pages/templates/contact/sections/public/ContactFormBlockSection.astro
```

The old Contact template editor/schema/public section/layout stack has been removed.

### Media intentionally excluded

Media remains on its existing template architecture:

```text
frontend/src/features/pages/templates/media/
```

This audit intentionally does not recommend Media cleanup or Media section migration before the component/token phase unless a separate Media job is created.

## 3. Active source of truth

### Is `page.sections.v1` now the active source of truth for Home/Content/Contact?

Yes, for the current frontend admin/public flow.

Evidence:

- New page creation seeds v1 defaults for Home, Content, and Contact in:

```text
frontend/src/pages/admin/action/pages/add.ts
```

- Page editing routes Home/Content/Contact directly into `PageSectionsEditor` in:

```text
frontend/src/features/pages/admin/components/editPage/PageContentSection.astro
```

- Page update normalizes Home/Content/Contact submitted JSON through `normalizePageSectionsContent` in:

```text
frontend/src/pages/admin/action/pages/update.ts
```

- Public template entrypoints for Home/Content/Contact now render through `PageSectionsRenderer`:

```text
frontend/src/features/pages/templates/home/public/template.astro
frontend/src/features/pages/templates/content/public/template.astro
frontend/src/features/pages/templates/contact/public/template.astro
```

- No old `normalizeHomeTemplateContent`, `normalizeContentTemplateContent`, `normalizeContactTemplateContent`, `HomeTemplateEditor`, `ContentTemplateEditor`, or `ContactTemplateEditor` references remain under `frontend/src`.

### Remaining caveat: backend defaults are still old-shape

The backend template definitions still contain old default JSON shapes:

```text
backend/app/cms/templates/home.py
backend/app/cms/templates/content.py
backend/app/cms/templates/contact.py
```

The backend currently accepts dict content and passes it through template normalization. Frontend admin creation sends v1 content explicitly, so normal admin-created pages are fine. But a direct backend/API creation with `content: null` for Home/Content/Contact can still receive an old-shape default from backend template defaults.

That old-shape default is no longer a first-class frontend render/edit model. If it reaches the v1-only frontend public templates, `normalizePageSectionsContent` will preserve only section-like fields it understands (`id`, `type`, `layout`, `content`) and will not transform old top-level section fields into v1 `content` objects.

This is the main remaining source-of-truth mismatch.

## 4. Remaining bridge/control files

### `frontend/src/features/pages/public/registry.ts`

Status: healthy shared infrastructure.

Why it exists:

- maps CMS template keys to public template entrypoints
- still needed by `CmsPageRenderer`

Recommendation:

- keep before merge
- later, if Media joins `page.sections.v1`, this can stay as the stable template entrypoint registry

### `frontend/src/features/pages/public/components/CmsPageRenderer.astro`

Status: healthy shared infrastructure.

Why it exists:

- loads CMS page data by path
- loads site config
- selects template entrypoint from `cmsTemplateRegistry`
- wraps page output in `BaseLayout`

Recommendation:

- keep before merge
- no cleanup needed now

### `frontend/src/pages/index.astro`

Status: bridge / route fallback.

Why it exists:

- `/` is a special Astro route
- if a CMS page exists at `/`, it delegates to `CmsPageRenderer`
- otherwise it renders the older hard-coded featured-media fallback

Health:

- it is still an intentional route-level fallback, not old Home template logic
- it does still contain older home-like presentation markup, but that markup only runs when no CMS Home page exists

Recommendation:

- keep before merge unless the team is ready to require a CMS Home page in every environment
- clean later when seed/deploy guarantees a Home page at `/`

### `frontend/src/features/pages/admin/components/editPage/EditPage.astro`

Status: healthy shared control file with some Media-specific branching.

Why it exists:

- owns the shared page edit form layout
- renders page settings, content/sections, SEO, and save actions
- keeps Media-specific page header/SEO wrappers because Media was intentionally excluded

Health:

- Home/Content/Contact old header/editor wrappers have been removed
- Media-specific branching remains intentionally active

Recommendation:

- keep before merge
- no Home/Content/Contact cleanup needed here

### `frontend/src/features/pages/admin/components/editPage/PageContentSection.astro`

Status: healthy bridge/control file, but still a template switch.

Why it exists:

- routes Home/Content/Contact to `PageSectionsEditor` with the correct template registry
- routes Media to its existing `ImageTemplateEditor`
- preserves generic structured fields fallback for other templates

Health:

- no old Home/Content/Contact editor imports remain
- the switch is currently simple and explicit

Recommendation:

- keep before merge
- consider a small future cleanup to replace the Home/Content/Contact ternary with a registry map if more section-based templates are added

### `frontend/src/pages/admin/action/pages/add.ts`

Status: active create bridge.

Why it exists:

- creates CMS pages through the existing backend API
- seeds v1 defaults for Home/Content/Contact on frontend admin creation
- falls back to template metadata for other templates

Health:

- functional and safe for current admin flow
- contains some old generic `structured_fields` seeding logic, still needed for non-section templates / future generic templates

Recommendation:

- keep before merge
- backend defaults should be aligned separately, not by removing this file

### `frontend/src/pages/admin/action/pages/update.ts`

Status: active save bridge.

Why it exists:

- reads the hidden `content_json` field from the admin form
- normalizes Home/Content/Contact through `normalizePageSectionsContent`
- preserves Media raw JSON behavior
- persists through existing page update API

Health:

- now correctly treats Home/Content/Contact as section-based
- the condition still explicitly names `content`, `media`, `home`, and `contact`; this is acceptable while Media remains separate

Recommendation:

- keep before merge
- no cleanup required unless introducing a central template capability map

### Backend template files

Status: temporary compatibility / mismatch.

Paths:

```text
backend/app/cms/templates/home.py
backend/app/cms/templates/content.py
backend/app/cms/templates/contact.py
backend/app/services/cms_pages/_templates.py
```

Why they exist:

- backend template registry still validates known template keys and normalizes page content
- backend template metadata is still used by admin page creation/edit flows

Health:

- metadata is still useful
- default content for Home/Content/Contact is stale old-shape JSON

Recommendation:

- align backend Home/Content/Contact defaults to `page.sections.v1` before merging if direct API/backend-created pages matter
- otherwise document the risk and do it immediately after merge

## 5. Redundant / confusing files or structure

### `types.ts` under template-owned section folders is mostly empty

Paths:

```text
frontend/src/features/pages/templates/home/sections/types.ts
frontend/src/features/pages/templates/content/sections/types.ts
frontend/src/features/pages/templates/contact/sections/types.ts
```

These files currently provide little value because most section content is still typed as `Record<string, unknown>` or `Record<string, any>` in the editors/renderers.

Recommendation:

- not a merge blocker
- either fill these with real template section content types during the component-system phase, or remove them in a small cleanup if they remain empty

### Shared renderer/editor dispatch is hard-coded by template and type

Paths:

```text
frontend/src/features/pages/sections/public/PageSectionsRenderer.astro
frontend/src/features/pages/sections/admin/SectionEditorShell.astro
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

The registries are the source of labels, layouts, defaults, and summaries, but not component dispatch. Public renderer and admin editor shell still import every known Home/Content/Contact component directly and select them through `template === ... && section.type === ...` conditionals.

This is understandable for the MVP, but it is the biggest architectural muddiness left in the section engine.

Recommendation:

- not a blocker if no new templates are added before merge
- before the component/token phase gets large, consider moving renderer/editor resolution closer to template-owned modules or adding a lightweight section component registry
- avoid a heavy plugin system for now

### Dynamic client editor duplicates editor markup

Path:

```text
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

The initial server-rendered editor cards come from Astro components, but newly-added sections are built from HTML strings inside the client script. That duplicates the field contracts in the Astro editor components.

Risk:

- new section types require changes in three places: registry/defaults, Astro editor shell, and client HTML string generation
- drift is likely once the component system expands

Recommendation:

- acceptable for MVP / merge if tested
- should be cleaned during the component/building-block phase, likely by rendering a simpler generic editor from registry field definitions or by adopting a safer client-side section editor rendering strategy

### Section naming overlap: `image_link_text`

Home and Content both use `image_link_text` as a section type.

This currently works because the renderer/editor also receives `template`, but it means `type` is not globally unique. That is consistent with template-owned registries, but future tooling must remember that section type identity is really `(template, type)`, not just `type`.

Recommendation:

- not a blocker
- document this rule in future section developer docs
- if Orion/component tooling needs globally unique IDs later, use namespaced keys such as `home.image_link_text` / `content.image_link_text`

### Content copy appears in shared image picker HTML

Path:

```text
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

The dynamic image picker markup includes the label `Content media`, even for Home sections. This is small UX/copy drift, not architectural breakage.

Recommendation:

- small cleanup before merge if desired: make the copy generic, for example `Page media`
- not a blocker

## 6. Shared-engine audit

### What belongs correctly in `frontend/src/features/pages/sections/`

Healthy shared responsibilities:

- section JSON contract: `core/types.ts`
- schema guard and normalization: `core/normalize.ts`
- common section picker card: `admin/SectionLibraryShell.astro`
- common section list/edit container: `admin/SectionEditorShell.astro`
- common move/delete controls: `admin/SectionActions.astro`
- common hidden-field serialization and reorder/delete/add behavior: `admin/pageSectionsEditorClient.ts`
- common public section render entrypoint: `public/PageSectionsRenderer.astro`

These align with the rebuild plan.

### What is too template-specific inside the shared engine

The following are template-specific but currently live in shared engine files:

- imports of Home/Content/Contact section editor components in `SectionEditorShell.astro`
- imports of Home/Content/Contact public section components in `PageSectionsRenderer.astro`
- type-specific editor HTML strings in `pageSectionsEditorClient.ts`
- type-specific summary fallbacks in `pageSectionsEditorClient.ts`
- `actionStatus` logic that knows about `hero` and `content_hero`

This does not block merging, but it limits scalability.

### What is too generic or muddy

`normalizePageSectionsContent` is intentionally permissive. It preserves unknown section types and only requires `type`. That is good for forward compatibility, but it means invalid sections silently disappear if `type` is missing, and wrong layouts/content shapes can pass through until a renderer fails to show content.

Recommendation:

- keep permissive frontend normalization for now
- consider registry-aware validation later, probably at save time or backend boundary
- do not build heavy backend validation until the component model stabilizes

## 7. Template-owned section audit

### Home

Healthy:

- clear template-owned registry/defaults/admin/public structure
- small MVP surface: `hero`, `image_link_text`
- public and admin sections are physically close to Home ownership

Inconsistent / cleanup candidates:

- `home/sections/types.ts` is light and may be redundant until real content types are added
- Home default only seeds a hero section, while registry supports `image_link_text`; this is fine but should be intentional
- Home `image_link_text` shares a global-looking type name with Content

Should wait:

- any major field/type strengthening should wait for the component/token phase
- any visual redesign should wait

### Content

Healthy:

- Content now has a complete v1 path
- supports `content_hero`, `rich_text`, and `image_link_text`
- public template entrypoint is now thin and easy to understand

Inconsistent / cleanup candidates:

- `image_link_text` overlaps with Home by name, relying on `(template, type)` dispatch
- Content defaults duplicate action/image helpers that are very close to Home defaults
- the old notion of page header is now effectively represented by `content_hero`, but backend metadata/descriptions still mention old flexible content page semantics

Should wait:

- deduping default image/action helpers should probably wait until the component-system phase unless it becomes annoying immediately
- richer typed content contracts should wait

### Contact

Healthy:

- Contact has clear MVP section types: `contact_intro`, `contact_details`, `contact_form_block`
- Contact-owned public/admin components mirror the intended pattern
- old Contact normalizer and demo route have been removed

Inconsistent / cleanup candidates:

- Contact's layout helper is local inside `registry.ts`, while Home/Content inline layout arrays directly. This is not wrong, just inconsistent.
- Contact form is still static UI only, with no submit behavior. This was already part of MVP scope, but should remain explicit.

Should wait:

- real form submission behavior should be a separate product/API job
- tokenized form/control design should wait for the component/token phase

## 8. Recommended cleanup before merge to main

Minimal cleanup worth considering before merge:

1. Align backend Home/Content/Contact default content with `page.sections.v1`, or at least make backend `get_default_content()` return safe v1 defaults for these templates.
   - Reason: direct API/backend-created pages with `content: null` can still get old-shape JSON that the frontend no longer treats as first-class.
   - Scope: backend template defaults only; no schema redesign needed.

2. Replace `Content media` copy in the shared dynamic image-picker HTML with generic `Page media`.
   - Reason: small confusing copy leak in shared section engine.
   - Scope: one string in `pageSectionsEditorClient.ts`.

3. Optionally remove or fill empty/light `sections/types.ts` files.
   - Reason: they imply stronger typing than currently exists.
   - Recommendation: only do this if it stays tiny; otherwise leave for component phase.

4. Add a tiny documented note near the section registry/types that section type identity is template-scoped.
   - Reason: avoid future confusion around `image_link_text` being used by both Home and Content.
   - Scope: documentation/comment only, if desired.

Not recommended before merge:

- rewriting `PageSectionsRenderer` into a full plugin system
- rewriting `SectionEditorShell` dispatch
- redesigning `pageSectionsEditorClient.ts`
- moving Media into the section system
- changing backend schema/API shape

## 9. Recommended work that should wait

These are better handled during the future component/token/building-block phase:

1. Component-driven section rendering/editing
   - Move away from hard-coded renderer/editor dispatch in shared files.
   - Consider template-owned modules exporting renderer/editor maps.
   - Avoid overbuilding a plugin system until requirements are clearer.

2. Registry-owned field definitions
   - Today the registry owns labels/layouts/defaults/summaries, but not field schemas.
   - A component-system phase could let fields drive both server-rendered editors and client-added section editors.

3. Stronger section content typing
   - Replace broad `Record<string, unknown>` / `Record<string, any>` usage with section-specific content contracts once the section catalog stabilizes.

4. Better client editor rendering
   - Remove HTML-string duplication from `pageSectionsEditorClient.ts`.
   - Either render generic fields from registry metadata or use a more maintainable client-side component boundary.

5. Tokenized visual consistency
   - Button/input/card styles inside section editors/renderers should align with the coming token/component system.

6. Contact form behavior
   - The Contact form block is currently presentational. Real submission/storage/email behavior should be handled separately.

7. Media page migration
   - Media remains intentionally separate and should not be mixed into this cleanup unless explicitly scoped.

8. Root fallback retirement
   - `frontend/src/pages/index.astro` can be simplified only after deployments guarantee a CMS Home page exists.

## 10. Merge readiness

Recommendation: `page-rebuild` is close to merge-ready after a small cleanup pass, with one meaningful caveat.

The frontend Pages system now has a coherent active shape:

- Home/Content/Contact creation seeds `page.sections.v1`.
- Home/Content/Contact admin editing uses `PageSectionsEditor`.
- Home/Content/Contact public rendering uses `PageSectionsRenderer`.
- Old frontend legacy template stacks and `pageBlocks` are removed.
- Media remains intentionally separate.

Main caveat before merge:

- backend Home/Content/Contact defaults still return old-shape JSON if backend normalization is asked to create defaults for null content.

If the team only creates pages through the frontend admin flow, this is unlikely to surface immediately. If API/direct backend creation matters, align backend defaults to v1 before merging.

Suggested verdict:

- Ready to merge after a small backend-default alignment and tiny copy/documentation cleanup.
- No large architecture blocker remains.
- Deeper dispatch/typing/editor-client cleanup should wait for the component/token/building-block phase.

## Evidence reviewed

Key paths reviewed for this audit:

```text
orion/workflows/page-rebuild-plan.md
orion/workflows/page-legacy-audit.md
frontend/src/features/pages/sections/core/types.ts
frontend/src/features/pages/sections/core/normalize.ts
frontend/src/features/pages/sections/admin/PageSectionsEditor.astro
frontend/src/features/pages/sections/admin/SectionLibraryShell.astro
frontend/src/features/pages/sections/admin/SectionEditorShell.astro
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
frontend/src/features/pages/sections/public/PageSectionsRenderer.astro
frontend/src/features/pages/templates/home/public/template.astro
frontend/src/features/pages/templates/home/sections/*
frontend/src/features/pages/templates/content/public/template.astro
frontend/src/features/pages/templates/content/sections/*
frontend/src/features/pages/templates/contact/public/template.astro
frontend/src/features/pages/templates/contact/sections/*
frontend/src/features/pages/admin/components/editPage/EditPage.astro
frontend/src/features/pages/admin/components/editPage/PageContentSection.astro
frontend/src/pages/admin/action/pages/add.ts
frontend/src/pages/admin/action/pages/update.ts
frontend/src/features/pages/public/registry.ts
frontend/src/features/pages/public/components/CmsPageRenderer.astro
frontend/src/pages/index.astro
backend/app/cms/templates/home.py
backend/app/cms/templates/content.py
backend/app/cms/templates/contact.py
backend/app/services/cms_pages/_templates.py
```
