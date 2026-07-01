# Page Rebuild Plan

This doc defines the next Pages rebuild direction.

The goal is to turn Pages into a section-based CMS foundation that can still work with the current app and later compile cleanly into static pages during deploy.

Related docs:

- `orion/workflows/page-edit-contract.md`
- `orion/workflows/site-config-card-apply-system.md`
- `orion/workflows/language.md`

## Product Goal

Pages should become the place where the admin builds actual page content from reusable sections.

The admin should be able to:

- create a page from a starter template
- edit page settings
- see a list/viewer of current sections
- add a section
- choose section type and layout
- edit section fields, images, media sources, links, and actions
- reorder sections
- delete sections
- edit SEO
- save the page

The public site should render the saved sections from the same section registry the admin used.

The future deploy/compiler should be able to render the same page and section data into static output.

## First Scope

Start with the simplest real page:

- Home page only
- two section types only
- one page family only

The first rebuild pass should target the home page container and prove the section system before we generalize it across every page template.

Recommended first two section types:

- `hero`
- `image_link_text`

For this first pass, the home page only needs:

- a hero section
- a picture + link + text section

That gives us enough to prove:

- section list/viewer
- section add/edit/save
- image selection
- page linking
- public rendering from section data

## Core Mental Model

A page is a route and metadata container.

A section is the main content unit.

A template is a starter preset, not the long-term owner of the whole editing experience.

```text
Page
  title
  path
  published
  nav settings
  SEO
  content_json
    schema: page.sections.v1
    sections: ordered section records
```

## Current State

The backend already stores flexible page content:

```text
backend/app/models/cms_pages.py
backend/app/schemas/cms_pages.py
backend/app/services/cms_pages/commands.py
```

The key field is:

```text
CmsPage.content_json
```

The current frontend already has section-like systems, but they are scattered by template:

```text
frontend/src/features/pages/templates/home/admin/sections/*
frontend/src/features/pages/templates/content/admin/sections/*
frontend/src/features/pages/templates/contact/admin/sections/*
frontend/src/features/pages/templates/media/admin/*
```

There is also a small early page blocks experiment:

```text
frontend/src/features/pages/pageBlocks/core/types.ts
frontend/src/features/pages/pageBlocks/public/PageBlockRenderer.astro
```

The rebuild should consolidate the scattered template-specific editors into one stronger system.

But it should not force every template family into one giant universal section catalog too early.

Recommended direction:

- shared section engine
- template-owned section registries
- template-owned section defaults
- template-owned admin/public section implementations

## Shared Engine, Template-Owned Sections

The strongest near-term structure is a hybrid:

- shared section infrastructure
- template-scoped section logic

That means:

- the editor shell is shared
- the section JSON contract is shared
- add/move/delete/save behavior is shared
- common field helpers can be shared
- but each template family decides which section types and layouts it supports

This is better than a fully global registry right now because:

- home can move first without waiting on every other template
- contact/media/content can evolve at their own pace
- we avoid creating a fake universal section model too early
- public rendering can still share a common renderer entrypoint

## Proposed Content Contract

Use a normalized JSON shape inside `content_json`.

Start with:

```json
{
  "schema": "page.sections.v1",
  "sections": [
    {
      "id": "sec_abc123",
      "type": "hero",
      "layout": "hero.centered",
      "content": {
        "eyebrow": "",
        "headline": "",
        "body": "",
        "image_path": "",
        "primary_action_label": "",
        "primary_action_href": ""
      }
    }
  ]
}
```

Section record fields:

- `id`: stable local section id for editing/reorder/delete
- `type`: broad section type, for example `hero`, `text`, `media_gallery`, `contact`
- `layout`: exact render/admin layout variant, for example `hero.centered`, `text.image_left`
- `content`: section-owned field values
- `settings`: optional section behavior/display settings later

Keep this JSON static-friendly:

- no functions
- no class names as source of truth
- no admin-only objects
- no transient UI state

## Home Route Rule

The home page should move toward the CMS page system.

Current state:

- `frontend/src/pages/index.astro` still exists as a fallback shell
- it checks whether a CMS page exists at `/`
- if the CMS home page exists, it delegates to `CmsPageRenderer`
- otherwise it renders the old hard-coded fallback

Recommended rule:

- keep `frontend/src/pages/index.astro` for now
- keep it only as a fallback bridge
- treat the CMS page at `/` as the real home page when present
- once the new home section system is stable, reduce `index.astro` to a thin CMS-home fallback wrapper or retire the old hard-coded fallback entirely

So we do not need to delete `frontend/src/pages/index.astro` first.

We should instead make the CMS home page the primary owner of `/`.

## Admin Page Flow

After a page is created and the admin lands on:

```text
/admin/pages/{id}
```

The editor should show these areas.

### Page Settings

Fields:

- title
- path
- published
- nav label
- nav order

Ownership:

- Page settings belong to `CmsPage` fields.
- Header Nav can display navigation, but Pages owns which pages are nav candidates.

### Sections

The Sections area is the heart of the rebuild.

It should include:

- current section list/viewer
- add section button
- section type/layout picker
- section editor for selected section fields
- image/media picker fields where relevant
- action/link fields where relevant
- reorder controls
- delete controls

The section list/viewer should help the admin understand what they already have.

Each section list item should show:

- section type label
- layout label
- short preview text, usually headline/title/body excerpt
- image/media indicator if the section uses media
- action/link indicator if the section has buttons or links
- reorder/delete controls

For media sections, the viewer should show what the section is pulling from:

- direct image path or media id when using a specific image
- media role/collection/filter when using a media-driven section
- count/preview can be added later if cheap

### Add Section

The add flow should be visual and plain-language.

Admin chooses:

1. section type
2. layout variant
3. starting/default content

Examples:

- Hero
- Text
- Text + Image
- Media Gallery
- Contact CTA
- Service List
- Feature Cards

For MVP, keep the first pass small:

- Hero
- Text
- Text + Image
- Media Gallery

### Edit Section Fields

Each section owns its field contract.

Examples:

Hero fields:

- eyebrow
- headline
- body
- image path/media id
- primary action label
- primary action href
- secondary action label
- secondary action href

Text fields:

- heading
- body
- optional image
- optional action label/href

Media Gallery fields:

- source mode
- media role
- collection
- display options
- optional links/actions

The important rule:

A section definition should own both its admin fields and its public renderer contract.

## Linking And Media Ownership

This is the most important rule for keeping the section system sane.

### Page Linking

Content-style sections should usually link to CMS pages, not to raw media files.

Use page-aware actions:

```json
{
  "label": "View Gallery",
  "target_type": "cms_page",
  "page_id": 9,
  "href": "/gallery"
}
```

Meaning:

- `page_id` is the durable link target
- `href` is a resolved/cached render value
- if a page path changes later, the system can still resolve from `page_id`

Allowed action target types should be:

- `cms_page`
- `external_url`
- `anchor`

For MVP, `cms_page` and `external_url` are enough.

### Content Sections

Content sections may use supporting images, but they do not own galleries.

Examples:

- hero with one image
- text + image section
- CTA with a button to another page

These sections should use a simple section image reference plus page actions.

### Media Pages

Media-heavy display should belong to media pages or media-driven sections.

A content section can link to a media page.

A media page should own:

- which media to show
- how media is filtered or selected
- gallery layout
- whether items link anywhere

This keeps the split clean:

- content pages explain or direct
- media pages display media collections

### Section Image Reference

For direct section images, use a simple image reference shape that can grow later:

```json
{
  "source": "path",
  "path": "/uploads/example.jpg",
  "alt": "Example image"
}
```

Later this can grow to support `media_id`.

### Media Section Source

For media-driven sections, use a source contract instead of stuffing many images into content by hand.

Example:

```json
{
  "mode": "filtered",
  "media_role": "portfolio_image",
  "collection": "paintings",
  "limit": 12
}
```

Or:

```json
{
  "mode": "manual",
  "media_ids": [12, 18, 22]
}
```

For the first home-page pass, we do not need to build the full media-source system yet.

We only need:

- one direct section image
- one page link picker

### SEO

SEO stays page-owned.

Fields:

- SEO title
- SEO description

### Save

`SAVE` remains the durable persistence boundary.

For now the page update action can continue to send `content_json`.

Current route:

```text
frontend/src/pages/admin/action/pages/update.ts
```

Current backend persistence:

```text
backend/app/services/cms_pages/commands.py
```

## Proposed Frontend Structure

Create a shared section engine:

```text
frontend/src/features/pages/sections/
  core/
    types.ts
    normalize.ts
  admin/
    PageSectionsEditor.astro
    SectionListViewer.astro
    SectionLibraryShell.astro
    SectionEditorShell.astro
    SectionActions.astro
    fields/
      TextField.astro
      TextAreaField.astro
      ImageField.astro
      LinkFields.astro
      MediaSourceFields.astro
  public/
    PageSectionsRenderer.astro
```

Then let each template family own its own section registry and implementations.

For the first pass:

```text
frontend/src/features/pages/templates/home/sections/
  types.ts
  registry.ts
  defaults.ts
  admin/
    HeroSectionEditor.astro
    ImageLinkTextEditor.astro
  public/
    HeroSection.astro
    ImageLinkTextSection.astro
```

Later:

```text
frontend/src/features/pages/templates/content/sections/
frontend/src/features/pages/templates/contact/sections/
frontend/src/features/pages/templates/media/sections/
```

So the rule becomes:

- shared engine
- template-owned section logic

## Section Registry

Each template family should expose its own section registry.

Example shape:

```ts
export type PageSectionDefinition = {
  type: string;
  label: string;
  description: string;
  layouts: PageSectionLayoutDefinition[];
  defaultContent: () => Record<string, unknown>;
  summarize: (section: PageSection) => string;
};
```

For example:

```text
homeSectionRegistry
contentSectionRegistry
contactSectionRegistry
mediaSectionRegistry
```

Each layout should describe:

- layout key
- label
- description
- preview metadata for admin picker
- required/optional fields

Each template registry should be the source of truth for:

- add-section picker
- admin section viewer labels
- admin section editor field rendering
- public renderer selection
- Orion section suggestions later

The shared engine should accept a registry, not hard-code one.

## Public Rendering

Public rendering should use the same section registry concepts.

The current public page renderer is:

```text
frontend/src/features/pages/public/components/CmsPageRenderer.astro
frontend/src/features/pages/public/registry.ts
```

Add a shared section renderer entrypoint:

```text
frontend/src/features/pages/sections/public/PageSectionsRenderer.astro
```

Then each template can progressively switch to:

```text
if content.schema === "page.sections.v1":
  render PageSectionsRenderer with that template's registry
else:
  render legacy template renderer
```

This gives us a safe migration path.

## Template Presets

Templates should become starter section presets.

Current page templates:

- home
- content
- contact
- media

Future behavior:

- selecting `home` creates a page with home-style starter sections
- selecting `content` creates a page with content-style starter sections
- selecting `contact` creates contact sections
- selecting `media` creates media-gallery sections

After creation, editing is section-based.

Suggested preset files:

```text
frontend/src/features/pages/templates/home/sectionPresets.ts
frontend/src/features/pages/templates/content/sectionPresets.ts
frontend/src/features/pages/templates/contact/sectionPresets.ts
frontend/src/features/pages/templates/media/sectionPresets.ts
```

These presets should stay close to the template family that owns them.

## Backend Plan

Do not start with a heavy backend rebuild.

The backend already supports `content_json` as a top-level object.

First backend step should be small:

- document `page.sections.v1`
- validate that `content` remains a dict/object
- optionally normalize section ids if missing
- keep route/path/template validation intact

Potential future backend helpers:

```text
backend/app/services/cms_pages/_sections.py
```

Responsibilities later:

- normalize section content shape
- ensure section ids
- validate known section types if we choose backend validation
- preserve unknown section types carefully for forward compatibility

Do not force the backend to know every visual layout yet unless needed.

## Home MVP Recommendation

The first implementation should not try to rebuild every existing page template.

Instead:

1. make the home page the test container
2. create a new home-oriented section schema using `page.sections.v1`
3. support only two section types
4. render them publicly
5. edit them in `/admin/pages/{id}`

Recommended first section types:

### `hero`

Fields:

- eyebrow
- headline
- body
- image
- primary action
- secondary action

### `image_link_text`

Fields:

- heading
- body
- image
- one action/link

This second section is intentionally simple and practical. It proves:

- image selection
- page linking
- supporting text

without needing a full gallery system yet.

Both of these first sections should live under the home template family, not in a global catch-all catalog.

## Orion Direction

Pages will need a different Orion pattern than Site Config.

Orion should be able to:

- explain page settings
- explain sections
- suggest section plans
- suggest section content drafts
- help choose a section type/layout
- explain image/media fields
- remind admin that page editor and SAVE own final truth

Orion should not:

- secretly save pages
- create pages without admin confirmation
- own final section content outside the editor
- bypass the page update action

Likely first Orion mode:

- helper/explainer mode, like Header Nav
- later section suggestion cards, once the section registry is stable

## Static Deploy Compatibility

The section system should be friendly to static compilation.

Rules:

- saved page JSON should contain all content needed to render the page
- section renderers should be deterministic Astro components
- media references should be stable ids/paths/filters
- public rendering should not depend on browser-only admin scripts
- section registry should be importable by a future compiler/build step

For media-driven sections, saved JSON should store the query/filter intent, not fetched media blobs.

Example:

```json
{
  "type": "media_gallery",
  "layout": "media.grid",
  "content": {
    "source_mode": "filtered",
    "media_role": "project_image",
    "collection": "portfolio",
    "limit": 12
  }
}
```

The deploy compiler can resolve that source into static output later.

## Migration Strategy

Do not rip out all legacy template editors at once.

Use a bridge:

1. Add shared section types and engine shell.
2. Add shared public `PageSectionsRenderer`.
3. Add shared admin `PageSectionsEditor`.
4. Let one template family, now `home`, support `page.sections.v1` first.
5. Keep legacy content rendering as fallback.
6. Change page creation for `home` to seed `page.sections.v1`.
7. After that works, migrate `content`, then `contact`, then `media`.

This avoids breaking existing pages while letting new pages use the stronger system.

## First Coding Pass Recommendation

Start with `home` template because it is the simplest real container.

Build only:

- `page.sections.v1` types
- shared section engine shell
- home section registry skeleton
- `hero` section
- `image_link_text` section
- shared public renderer
- shared admin section list/editor MVP
- home template support for the new schema
- home page creation seeds the new schema

Defer:

- drag-and-drop reorder
- advanced media gallery queries
- full Orion section suggestions
- backend deep validation
- migrating every template

## Acceptance Criteria For First Pass

1. New home pages can be created with `page.sections.v1` content.
2. `/admin/pages/{id}` shows page settings, sections, SEO, and save.
3. Sections area shows current section list/viewer.
4. Admin can add a section.
5. Admin can choose at least hero/image_link_text section layouts.
6. Admin can edit section fields.
7. Admin can reorder or at least move sections up/down.
8. Admin can delete sections.
9. Public home page renders from `page.sections.v1`.
10. Legacy home rendering still works through fallback.
11. Build passes.
12. Page save still goes through existing page update action.

## Open Design Decisions

Before building too far, decide:

- Should section ids be generated client-side only, or also normalized backend-side?
- Should images use `image_path`, media id, or both?
- Should section layouts be globally reusable or scoped under section type?
- Should contact forms be a section type or remain contact-template-only for MVP?
- Should media gallery be a page section type immediately or after basic hero/text works?
- Should Pages own nav visibility/order exactly as now, or should Header Nav eventually own nav ordering separately?
