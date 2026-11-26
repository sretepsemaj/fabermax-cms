---
kind: reference
domain: none
status: current
---

# Media Storage + Thumbnail Grid Audit

Branch: `public-section-components`

This is an audit/planning pass only. No backend refactor, frontend behavior change, media file migration, commit, or push was performed.

## Read-first context

Inspected/requested docs:

- `orion/workflows/component-system-plan.md`
- `orion/workflows/site-config-logo-media-audit.md`
- `orion/workflows/header-nav-logo-investigation.md`

Also checked the current source after the recent media path purpose-routing merge on `main`.

Important context:

- Shared systems should own reusable mechanics.
- Feature/template domains should own active references and render decisions.
- Media owns upload processing, generated variants, stored paths, metadata, and delete mechanics.
- Site Config owns active logo selection; Header/Footer consume resolved render paths only.
- Page sections own their section payloads and should not need to know filesystem details beyond selected media paths.

## Current answer: why Thumbnail Grid still renders webp paths

The backend and picker already create/receive both a full webp and a thumb:

```text
Media.file_path  -> /media/images/<purpose>/webp/<file_key>.webp
Media.thumb_path -> /media/images/<purpose>/thumbs/<file_key>.webp
```

But the shared `ImagePathPicker` still stores only the selected/uploaded `webp_path` into its hidden input:

```text
frontend/src/features/media/images/admin/components/ImagePathPicker.astro
- choose existing: setValue(root, item.webp_path)
- upload: setValue(pickerRoot, uploaded.webp_path)
```

The Thumbnail Grid section then serializes only that one path:

```text
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
- content.thumbnails[].image.path = input value from data-image-path-input
```

And the public Thumbnail Grid renderer uses only that saved path:

```text
frontend/src/features/pages/templates/content/sections/public/ThumbnailGridSection.astro
- src = resolveCmsImageSrc(String(image.path || ''))
```

So the issue is not that the backend fails to generate thumbnails. It is that section payloads currently do not retain `thumb_path`, and Thumbnail Grid cannot render a thumb it never saved.

Recommended fix direction for the next coding pass:

- keep the picker as the shared upload/select engine
- extend picker/section serialization so thumbnail grid stores both:

```json
{
  "image": {
    "source": "path",
    "path": "/media/images/content/webp/example.webp",
    "thumb_path": "/media/images/content/thumbs/example.webp",
    "alt": "..."
  }
}
```

- public Thumbnail Grid should render `image.thumb_path || image.path`
- larger public sections should continue rendering `image.path`

This gives the exact behavior we want: one upload creates both variants, and the public component chooses the right variant for its display context.

## Current backend storage ownership chain

### Config/static mount

Files:

```text
backend/app/core/config.py
backend/app/main.py
backend/app/services/media/_storage.py
```

Ownership:

- `MEDIA_DIR` is the filesystem root for media files.
- `MEDIA_URL_PREFIX` is the public/static URL prefix, defaulting to `/media`.
- FastAPI mounts `MEDIA_URL_PREFIX` to `MEDIA_DIR`.
- `media_url_to_path()` maps stored `/media/...` URLs back under `MEDIA_DIR` safely.

### Current purpose-aware storage helper

Current code has already moved beyond the old one-folder-only model.

File:

```text
backend/app/services/media/_storage.py
```

Current allowed image purposes:

```text
logo
home
content
contact
library
general
```

Current filesystem target shape:

```text
backend/data/media/images/<purpose>/webp/<file_key>.webp
backend/data/media/images/<purpose>/thumbs/<file_key>.webp
```

Current public URL shape:

```text
/media/images/<purpose>/webp/<file_key>.webp
/media/images/<purpose>/thumbs/<file_key>.webp
```

Role-to-purpose mapping currently lives in `get_image_media_storage_for_role()`:

```text
site_logo     -> images/logo
home_image    -> images/home
content_image -> images/content
contact_image -> images/contact
media_image   -> images/library
fallback      -> images/general
```

This is the preferred direction. The old `/media/media/images/...` shape should remain readable for existing rows, but new uploads can now use the cleaner purpose paths.

### Where file_path/thumb_path are decided

New uploads:

```text
backend/app/services/media/images/uploads.py
```

- validates content type/size
- opens image with Pillow
- derives `file_base`
- calls `get_image_media_storage_for_role(media_role)`
- saves full webp
- saves generated thumb
- writes `Media.file_path`
- writes `Media.thumb_path`

Replacement uploads:

```text
backend/app/services/media/commands.py
```

- reads target/current `media_role`
- when replacing a file, calls `get_image_media_storage_for_role(target_media_role)`
- rewrites `row.file_path` and `row.thumb_path`

Serialization:

```text
backend/app/services/media/_serializers.py
```

- returns stored `file_path` and `thumb_path` directly
- does not derive paths during serialization

Delete:

```text
backend/app/services/media/commands.py
backend/app/services/media/_storage.py
```

- delete uses stored `row.file_path` and `row.thumb_path`
- `media_url_to_path()` is path-shape agnostic under the `/media` static root, so old and new shapes can coexist.

## Current classification strength

The `Media` model already has useful classification fields:

```text
media_type
media_role
status
is_featured
file_path
thumb_path
preview_path
collection
category
tags_json
sort_order
metadata_json
```

The strongest field for folder routing right now is `media_role`, because it already maps to intended usage:

```text
home_image
content_image
contact_image
media_image
site_logo
```

`collection` and `category` are still useful for gallery/library organization and public inventory routing, but they should not be the primary folder strategy unless constrained. They are more user/content-facing and can change over time.

Recommendation:

- keep `media_role` as the role/purpose routing input for now
- keep DB fields as source of truth for classification
- treat folder paths as operational storage organization, not canonical taxonomy

## Current frontend upload caller ownership

### Shared image picker

File:

```text
frontend/src/features/media/images/admin/components/ImagePathPicker.astro
```

Current behavior:

- accepts optional `mediaRole`
- sets `data-image-media-role`
- passes that role to `uploadAdminContentMedia()`
- uses `thumb_path || webp_path` for picker library previews
- stores only `webp_path` into the hidden selected value

This is the right shared engine for section uploads, but it needs a second selected-value channel if a consumer needs both full and thumb paths.

### Frontend API helper

File:

```text
frontend/src/features/media/admin/api.ts
```

Relevant functions:

- `uploadAdminContentMedia(file, { title, media_role, collection, category })`
- returns simplified item with:
  - `file_key`
  - `webp_path`
  - `thumb_path`
- defaults path-picker uploads to `media_image` if no role is provided

### Home section upload callers

Current Home section editor calls pass:

```text
mediaRole="home_image"
```

Example:

```text
frontend/src/features/pages/templates/home/sections/admin/HeroSectionEditor.astro
```

Dynamic section insertion also maps template `home` to `home_image` in:

```text
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

New Home picker uploads should route to:

```text
/media/images/home/webp/...
/media/images/home/thumbs/...
```

### Content section upload callers

Current Content section editors pass:

```text
mediaRole="content_image"
```

Examples:

```text
frontend/src/features/pages/templates/content/sections/admin/ContentHeroSectionEditor.astro
frontend/src/features/pages/templates/content/sections/admin/ImageLinkTextSectionEditor.astro
frontend/src/features/pages/templates/content/sections/admin/ThumbnailGridSectionEditor.astro
```

Dynamic section insertion also maps template `content` to `content_image`.

New Content picker uploads, including Thumbnail Grid uploads, should route to:

```text
/media/images/content/webp/...
/media/images/content/thumbs/...
```

### Contact section upload callers

Current Contact template sections audited here do not have image upload fields yet. The backend already supports:

```text
contact_image -> /media/images/contact/...
```

When Contact image sections are added, callers should pass:

```text
mediaRole="contact_image"
```

### Site Config logo caller

File:

```text
frontend/src/features/siteConfig/admin/components/SiteBrandingSection.astro
```

Current behavior:

- uploads via `uploadAdminContentMedia()` with:
  - `media_role: site_logo`
  - `collection: branding`
  - `category: logo`
- stores active Site Config fields:
  - `logo_media_key`
  - `logo_path` / full webp path
  - `logo_thumb_path` / thumb path for admin preview
- picker preview uses thumb path when available

New logo uploads should route to:

```text
/media/images/logo/webp/...
/media/images/logo/thumbs/...
```

### Media/gallery/library caller

Files:

```text
frontend/src/features/media/images/admin/components/ImageMediaPage.astro
frontend/src/pages/admin/action/media/upload.ts
```

Current behavior:

- media manager exposes `media_role`, `collection`, `category`, and inventory-ish metadata
- default role is `media_image`
- `media_image` routes to `images/library`

New gallery/library uploads should route to:

```text
/media/images/library/webp/...
/media/images/library/thumbs/...
```

## Proposed storage model

### Option A: one folder plus better names

Example:

```text
/media/images/webp/home-<file_key>.webp
/media/images/thumbs/home-<file_key>.webp
```

Pros:

- smallest conceptual change
- easy to query with one folder

Cons:

- folder remains crowded
- purpose is embedded in filenames
- future videos/files become messier
- domain ownership is harder to see in storage

Assessment: not recommended.

### Option B: image purpose folders

Example:

```text
/media/images/home/webp/...
/media/images/home/thumbs/...
/media/images/content/webp/...
/media/images/content/thumbs/...
```

Pros:

- clean for the immediate image problem
- matches current backend direction
- easy to debug
- keeps webp/thumb pairs grouped by domain

Cons:

- only addresses images unless generalized carefully

Assessment: good immediate shape.

### Option C: type-first extensible model

General form:

```text
/media/<media_type>/<purpose>/<variant>/<file_key>.<ext>
```

Image implementation:

```text
/media/images/home/webp/...
/media/images/home/thumbs/...
/media/images/content/webp/...
/media/images/content/thumbs/...
/media/images/contact/webp/...
/media/images/contact/thumbs/...
/media/images/logo/webp/...
/media/images/logo/thumbs/...
/media/images/library/webp/...
/media/images/library/thumbs/...
```

Future examples:

```text
/media/videos/library/original/<file_key>.mp4
/media/videos/library/posters/<file_key>.webp
/media/files/content/original/<file_key>.pdf
```

Recommendation: Option C, implemented first as Option B for images.

This gives the right future shape without overbuilding videos/files now.

## Proposed ownership model

### Shared upload engine owns

- content-type validation
- max upload size
- image opening/normalization
- webp generation
- thumbnail generation
- path strategy
- `file_path` and `thumb_path` persistence
- media deletion by stored paths
- backward-compatible path support

### Template/domain-managed assets own

Home, Content, Contact, and Logo decide which asset is active in that domain.

They should not own processing or path construction. They should pass intent into the shared picker/upload engine:

```text
Home    -> home_image
Content -> content_image
Contact -> contact_image
Logo    -> site_logo
```

### Gallery/library owns

The media manager should primarily own reusable gallery/inventory/library assets:

```text
media_image -> library
```

Library assets are the main thing that should appear in the media manager by default.

### Should domain assets appear in the media library by default?

Recommendation: no, not in the default inventory/gallery view.

Reason:

- Home/Content/Contact/Logo uploads are domain-managed support assets.
- They may be useful to inspect/filter, but they should not clutter the gallery/library inventory by default.
- The media manager should still allow role filters/tabs so admins can find domain assets if needed.

### True source of classification

The DB row remains canonical:

```text
media_type
media_role
collection
category
status
file_key
file_path
thumb_path
```

Folders should mirror role/purpose for operational clarity, but should not replace DB metadata.

## Thumbnail Grid-specific recommendation

Use the same shared ImagePathPicker engine.

Do not create a separate upload mechanism for Thumbnail Grid.

Instead, extend the picker/section contract so a consumer can preserve both selected paths:

```text
selected webp_path
selected thumb_path
selected file_key, optionally
```

For Thumbnail Grid section content, recommended stored shape:

```json
{
  "thumbnails": [
    {
      "image": {
        "source": "path",
        "path": "/media/images/content/webp/example.webp",
        "thumb_path": "/media/images/content/thumbs/example.webp",
        "alt": "Example"
      },
      "link": {
        "target_type": "external_url",
        "href": "/gallery"
      }
    }
  ]
}
```

Render rule:

```text
Thumbnail Grid public src = image.thumb_path || image.path
```

Admin picker preview rule:

```text
preview src = thumb_path || webp_path
```

Large public section render rule:

```text
Hero/Image sections src = image.path
```

This avoids storing thumb as the only canonical path and keeps enough data for future lightbox/detail uses.

## Backward compatibility / migration

### Old paths must remain valid

Existing rows and saved page JSON may still contain:

```text
/media/media/images/webp/...
/media/media/images/thumbs/...
```

Those paths should remain valid. Do not break them.

### Support both path shapes

The current static mount and `media_url_to_path()` can support both:

```text
/media/media/images/...
/media/images/<purpose>/...
```

as long as old files remain on disk and new files stay under `MEDIA_DIR`.

### Migration strategy

Recommended migration stance now: no migration yet.

Smallest safe approach:

1. Preserve old paths.
2. Route new uploads by `media_role` using the current purpose-aware backend helper.
3. Update consumers like Thumbnail Grid to store/use `thumb_path` where appropriate.
4. Only later consider a reference-aware migration.

Avoid one-time file migration until there is a scanner for:

- Media rows
- Site Config JSON
- page section JSON
- header/footer/logo references
- any public content references

A lazy migration could be considered later when editing/replacing media, but should not be mixed into the Thumbnail Grid fix.

## Recommended implementation order

### Pass 1: Thumbnail Grid full/thumb contract

Goal:

- keep shared upload engine
- keep picker generating webp/thumb through backend
- make Thumbnail Grid store and render thumb paths

Likely changes:

- `ImagePathPicker.astro`: expose selected `thumb_path`, probably through optional hidden input/data attributes or a richer custom event
- `ThumbnailGridSectionEditor.astro`: include the thumb value for each thumbnail slot
- `pageSectionsEditorClient.ts`: serialize `image.thumb_path`
- `ThumbnailGridSection.astro`: render `image.thumb_path || image.path`
- `PageSectionImage` type: optionally add `thumb_path?: string`

Verification:

- upload/select image in Thumbnail Grid
- saved section JSON contains both paths
- public page requests `/thumbs/` for Thumbnail Grid images
- Hero/Image sections still request `/webp/`

### Pass 2: role-filter picker library

Goal:

- when picker has `mediaRole`, default `Choose existing` to that role
- Content picker shows content images first
- Home picker shows home images first
- Logo picker already prefers `site_logo`

Keep fallback to broader library if a role has no items.

### Pass 3: Contact image callers when needed

When Contact gains image sections, pass:

```text
mediaRole="contact_image"
```

### Pass 4: media manager default-library ownership

Make the default media manager view emphasize:

```text
media_image / library
```

Keep role filters for domain assets.

### Pass 5: optional reference-aware migration

Only after stable path strategy and reference scanning exist:

- migrate selected old rows to new `/media/images/<purpose>/...` paths
- update `Media.file_path` and `Media.thumb_path`
- update Site Config/page JSON references if needed
- or keep old paths indefinitely if migration risk is not worth it

## Risks / things to avoid

- Do not store only `thumb_path` as Thumbnail Grid canonical image path; keep full `path` too.
- Do not make Header Nav/Footer know storage rules.
- Do not derive storage folders from arbitrary `collection`/`category` without validation.
- Do not migrate existing `/media/media/images/...` files in the same pass as picker/Thumbnail Grid changes.
- Do not make all domain assets appear in the gallery inventory by default.
- Do not break existing saved section JSON that only has `image.path`.
- Do not create a one-off Thumbnail Grid uploader separate from `ImagePathPicker`.

## Final recommendation

The uploader should continue using the shared image picker and backend media upload engine.

The backend already generates both full webp and thumb variants and now routes new files by role/purpose.

For Thumbnail Grid specifically, the missing contract is saving the returned `thumb_path` alongside `webp_path`. Once that is stored, the public Thumbnail Grid can simply render `thumb_path || path`, while larger image sections continue rendering the full webp path.
