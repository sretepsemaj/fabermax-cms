# Media Storage Audit

Branch: `media-storage-audit`

This is an audit/planning pass only. No backend/frontend refactor, file migration, commit, or push was performed.

## Read-first context

Requested docs inspected:

- `orion/workflows/component-system-plan.md`
- `orion/workflows/site-config-logo-media-audit.md`
- `orion/workflows/header-nav-logo-investigation.md`

Requested but not present in this checkout:

- `orion/workflows/public-section-component-audit.md`

Relevant guidance carried forward:

- Shared systems should own reusable mechanics, not domain decisions.
- Home/Content/Contact sections should remain template/domain-owned feature assemblies.
- Site Config owns active branding/logo identity; Header Nav/Footer consume resolved render paths only.
- Media owns upload processing, storage paths, metadata, deletion, and library/gallery asset management.
- Existing `/media/media/images/...` paths are a real stored/public contract and should not be broken during cleanup.

## Current system summary

The current image media system has one shared backend upload/processing path. All image uploads, regardless of caller or role, are written into the same image folders:

```text
backend/data/media/media/images/webp/<file_key>.webp
backend/data/media/media/images/thumbs/<file_key>.webp
```

With `MEDIA_URL_PREFIX = /media`, those become public/stored paths:

```text
/media/media/images/webp/<file_key>.webp
/media/media/images/thumbs/<file_key>.webp
```

The doubled `media/media` is not produced by the frontend. It comes from:

- the static mount URL prefix `/media`
- plus an inner storage namespace `media/images/...` created by backend media storage code

Current uploads already carry classification fields:

- `media_type`
- `media_role`
- `collection`
- `category`
- `status`
- `is_featured`
- `tags`
- `materials`

However, these fields classify DB rows and API filtering only. They do not currently drive folder selection.

## 1. Backend storage ownership chain

### Config and static mount

Files:

```text
backend/app/core/config.py
backend/app/main.py
backend/app/services/media/_storage.py
```

Ownership:

- `MEDIA_DIR` is the filesystem root for media files.
- `MEDIA_URL_PREFIX` is the public/static URL mount prefix, defaulting to `/media`.
- FastAPI mounts `MEDIA_URL_PREFIX` to `MEDIA_DIR`.
- `media_url_to_path()` maps any stored `/media/...` URL back under `MEDIA_DIR` safely and is already broad enough to support both old and future path shapes under the same static root.

### Where `media/media/images/...` is created

File:

```text
backend/app/services/media/_storage.py
```

Current code:

```python
def get_media_media_dirs(media_type: str) -> tuple[Path, Path]:
    media_root = get_media_root()
    media_root = ensure_dir(media_root / "media" / media_type)
    webp_root = ensure_dir(media_root / "webp")
    thumb_root = ensure_dir(media_root / "thumbs")
```

For `media_type = "images"`, this creates:

```text
MEDIA_DIR/media/images/webp
MEDIA_DIR/media/images/thumbs
```

File:

```text
backend/app/services/media/images/uploads.py
```

Current code stores paths as:

```python
file_path=f"{MEDIA_URL_PREFIX}/media/images/webp/{file_path.name}"
thumb_path=f"{MEDIA_URL_PREFIX}/media/images/thumbs/{thumb_path.name}"
```

With `MEDIA_URL_PREFIX = /media`, this writes:

```text
/media/media/images/webp/<file_key>.webp
/media/media/images/thumbs/<file_key>.webp
```

### Who decides `file_path` and `thumb_path`

Upload creation:

```text
backend/app/services/media/images/uploads.py
```

- module-level `FILE_DIR, THUMB_DIR = get_media_media_dirs("images")`
- `new_file_base(title)` creates `<slugified-title>-<uuidhex>`
- `process_upload_db()` writes full webp and thumb files
- `process_upload_db()` creates the `Media` row
- `process_upload_db()` sets `row.file_path` and `row.thumb_path`

Replacement/edit save:

```text
backend/app/services/media/commands.py
```

- module-level `FILE_DIR, THUMB_DIR = get_media_media_dirs("images")`
- `save_admin_media_db()` reuses the existing `file_key`
- when replacing a file, it overwrites:
  - `FILE_DIR / f"{key}.webp"`
  - `THUMB_DIR / f"{key}.webp"`
- it resets `row.file_path` and `row.thumb_path` to the same `/media/media/images/...` shape

Serialization:

```text
backend/app/services/media/_serializers.py
```

- `row_to_media_item()` returns stored `row.file_path` and `row.thumb_path` directly.
- It does not derive or reinterpret storage paths.

Delete:

```text
backend/app/services/media/commands.py
backend/app/services/media/_storage.py
```

- `delete_admin_media_db()` deletes `row.file_path` and `row.thumb_path` via `delete_media_file()`.
- `delete_media_file()` uses `media_url_to_path()`, which maps any URL under `MEDIA_URL_PREFIX` to a filesystem path under `MEDIA_DIR`.
- This is useful for compatibility because deletion does not require the old hardcoded `media/images` shape.

### Media role / collection / category strength

Current model/schema fields:

```text
backend/app/models/media.py
backend/app/schemas/media.py
```

The fields are strong enough for classification and filtering:

- `Media.media_type` defaults to `image`
- `Media.media_role` defaults to `media_image`
- `Media.collection` and `Media.category` are nullable string fields
- admin/public list queries filter by `media_role`
- public list queries can filter by `media_role`, `collection`, and `category`

Vocabulary support:

```text
backend/app/services/site_profile/_vocabulary.py
```

Allowed/default media roles now include:

```text
home_image
content_image
contact_image
media_image
site_logo
```

Conclusion: `media_role`, `collection`, and `category` are strong enough to be DB/API classification sources. They are not yet strong enough by themselves to drive storage folders because callers are inconsistent and the backend upload service does not currently translate them into a storage purpose.

The future folder selection should use an explicit normalized storage purpose, probably derived from caller input with backend validation, not from arbitrary free-form `collection` or `category` alone.

## 2. Frontend upload caller ownership

### Shared path picker for page/template sections

File:

```text
frontend/src/features/media/images/admin/components/ImagePathPicker.astro
```

Current behavior:

- used by page/template section editors
- stores selected image as a path string, not a media id/key
- selects `item.webp_path`
- uploads through `uploadAdminContentMedia(file, { title })`
- does not pass `media_role`, `collection`, `category`, or purpose
- lists library images with `listAdminContentMedia({ limit: 24, offset: 0 })` and no role filter

Current effective upload metadata:

```text
media_type = image
media_role = media_image
status = published
title = file basename
collection = undefined
category = undefined
```

Backend then normalizes missing collection/category to `general` for slug generation, while the DB fields can remain `None` or normalized values depending on the service path.

### Home upload callers

Files:

```text
frontend/src/features/pages/templates/home/sections/admin/HeroSectionEditor.astro
frontend/src/features/pages/templates/home/sections/admin/ImageLinkTextEditor.astro
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

Current behavior:

- Home section editors use `ImagePathPicker`.
- Section content stores image data under `content.image` with `source: 'path'`, `path`, `alt`, and optional link fields.
- Home callers do not pass `home`, `home_image`, `collection`, or `category` to the media upload helper.

Future need:

- Home callers should pass a purpose such as `home` or a role such as `home_image`.
- Best small contract: `ImagePathPicker` accepts props/data attributes for purpose/role, and Home section editors pass `purpose="home"` or `mediaRole="home_image"`.

### Content upload callers

Files:

```text
frontend/src/features/pages/templates/content/sections/admin/ContentHeroSectionEditor.astro
frontend/src/features/pages/templates/content/sections/admin/ImageLinkTextSectionEditor.astro
frontend/src/features/pages/sections/admin/pageSectionsEditorClient.ts
```

Current behavior:

- Content section editors use `ImagePathPicker`.
- They store path-based section image references in page section JSON.
- They do not pass `content`, `content_image`, `collection`, or `category` to the upload helper.

Future need:

- Content callers should pass `purpose="content"` or `mediaRole="content_image"`.
- If a content page later has finer collections/categories, those should remain DB metadata, not become arbitrary folder names by default.

### Contact upload callers

Files inspected:

```text
frontend/src/features/pages/templates/contact/sections/*
```

Current behavior:

- Current Contact section registry/editors do not use `ImagePathPicker` and do not appear to have active image upload fields.
- There is a `contact_image` media role in vocabulary, but no current Contact section upload caller uses it.

Future need:

- If Contact gains image sections or branding/contact-photo upload fields, those callers should pass `purpose="contact"` or `mediaRole="contact_image"` from the start.
- The absence of a current caller means Contact can be introduced cleanly without old path-picker behavior, but any generic structured-field route should still support `contact` where appropriate.

### Site Config logo upload/select flow

Files:

```text
frontend/src/features/siteConfig/admin/components/SiteBrandingSection.astro
frontend/src/features/siteConfig/admin/forms/siteConfigForm.ts
frontend/src/features/siteConfig/core/types.ts
backend/app/schemas/site_config.py
backend/app/services/site_config/_serializers.py
```

Current behavior:

- Site Config now supports media-backed logo fields:
  - `logo_path`
  - `logo_media_key`
  - `logo_thumb_path`
  - `logo_alt_text`
- Branding upload uses `uploadAdminContentMedia()` with explicit metadata:
  - `media_role: 'site_logo'`
  - `collection: 'branding'`
  - `category: 'logo'`
- Choose-existing first lists `media_role: 'site_logo'`, then falls back to all media if none are found.
- Site Config stores the active logo identity/path; Header Nav/Footer should only consume resolved `logo_path`.

Future need:

- Logo is the clearest first caller for a purpose-routed folder because it already passes strong purpose metadata.
- It should route to `images/logo`, not be treated as generic gallery/library inventory.

### Media/gallery/library upload flow

Files:

```text
frontend/src/pages/admin/media/images/index.astro
frontend/src/features/media/images/admin/components/ImageMediaPage.astro
frontend/src/pages/admin/action/media/upload.ts
frontend/src/features/media/admin/api.ts
```

Current behavior:

- The image library page owns gallery/inventory uploads.
- The upload form lets admins select `media_role`, `collection`, and `category`.
- Role options come from Site Profile vocabulary, defaulting to known roles if profile data is absent.
- The route posts to the same shared backend `/admin/v1/media/upload` endpoint.

Future need:

- Library/gallery-owned uploads should default to `purpose="library"` and `media_role="media_image"`.
- Collection/category should continue to represent business taxonomy such as paintings/jewelry/sculpture, not filesystem ownership.

## 3. Proposed storage model

### Option A: keep one folder + better names

Shape:

```text
/media/media/images/webp/<purpose>-<slug>-<uuid>.webp
/media/media/images/thumbs/<purpose>-<slug>-<uuid>.webp
```

Pros:

- smallest code change
- no new folder routing logic
- easiest to keep old delete/preview assumptions

Cons:

- keeps the confusing doubled `/media/media` public shape
- ownership is only embedded in names, not directory structure
- harder to scan/debug by domain
- does not extend cleanly to videos/files
- library/gallery and domain-managed assets remain physically mixed

Assessment: acceptable as an interim naming improvement, but not the preferred target.

### Option B: image purpose folders

Shape:

```text
/media/images/home/webp/<file_key>.webp
/media/images/home/thumbs/<file_key>.webp
/media/images/content/webp/<file_key>.webp
/media/images/content/thumbs/<file_key>.webp
/media/images/contact/webp/<file_key>.webp
/media/images/contact/thumbs/<file_key>.webp
/media/images/logo/webp/<file_key>.webp
/media/images/logo/thumbs/<file_key>.webp
/media/images/library/webp/<file_key>.webp
/media/images/library/thumbs/<file_key>.webp
```

Filesystem under the existing static root:

```text
backend/data/media/images/<purpose>/webp/<file_key>.webp
backend/data/media/images/<purpose>/thumbs/<file_key>.webp
```

Pros:

- simple to understand
- removes the extra `media` namespace for new uploads
- easy to debug by domain
- lets different callers route assets intentionally
- low migration risk if old paths remain valid

Cons:

- image-specific if implemented literally
- needs explicit backend path strategy support
- callers need to start passing purpose/role intentionally

Assessment: good next step for images, as long as it is implemented through a type-first abstraction rather than hardcoded only for images.

### Option C: type-first extensible model

Conceptual shape:

```text
/media/<media_type>/<purpose>/<variant>/<file_key>.<ext>
```

Image examples:

```text
/media/images/home/webp/<file_key>.webp
/media/images/home/thumbs/<file_key>.webp
/media/images/logo/webp/<file_key>.webp
/media/images/logo/thumbs/<file_key>.webp
/media/images/library/webp/<file_key>.webp
/media/images/library/thumbs/<file_key>.webp
```

Future video/file examples:

```text
/media/videos/library/original/<file_key>.mp4
/media/videos/library/posters/<file_key>.webp
/media/files/library/original/<file_key>.pdf
/media/files/content/original/<file_key>.pdf
```

Pros:

- keeps media type first, which matches future images/videos/files requirements
- preserves domain ownership through purpose
- works for image variants now and future variants later
- easy to reason about and inspect on disk
- does not force gallery/library ownership over domain-managed uploads

Cons:

- requires a small path strategy layer now
- requires deciding allowed purposes and variants
- requires old-path compatibility indefinitely or until migration is complete

Recommendation: choose Option C, implemented first for images only.

Practical first implementation should expose image paths exactly like Option B, but the helper names/data model should be type-first so videos/files can be added later without another storage rethink.

Recommended first allowed image purposes:

```text
home
content
contact
logo
library
general   # fallback only, not preferred for intentional callers
```

Recommended first image variants:

```text
webp
thumbs
```

## 4. Proposed ownership model

### Shared upload engine owns

- content-type validation
- file size validation
- image processing
- webp generation
- thumb generation
- file naming
- safe filesystem path creation
- `file_path` / `thumb_path` persistence
- old/new path compatibility
- delete-by-stored-path behavior
- normalized allowed storage purposes

The shared engine should accept caller intent, but it should not infer broad product ownership from arbitrary text fields.

Recommended backend upload input extension:

```text
media_type = image
media_role = site_logo | home_image | content_image | contact_image | media_image
storage_purpose = logo | home | content | contact | library | general
collection = business taxonomy / optional grouping
category = business taxonomy / optional grouping
```

If `storage_purpose` is not supplied, backend can map known roles:

```text
site_logo     -> logo
home_image    -> home
content_image -> content
contact_image -> contact
media_image   -> library
```

But explicit caller purpose is cleaner for new code.

### Template/domain-managed assets own

Home, Content, Contact, and Logo should own the domain references that make assets active in those domains:

- Home owns which image path/media key appears in a Home section.
- Content owns which image path/media key appears in a Content section.
- Contact owns which image path/media key appears in a Contact section when those fields exist.
- Site Config owns which logo media key/path is the active site logo.

These domains can use the shared upload engine, but media library UI should not become the source of truth for whether an asset is active in Home/Content/Contact/Logo.

### Gallery/library-managed assets own

The media manager should primarily own reusable gallery/library/inventory assets:

- upload inventory/gallery images
- edit media metadata
- classify by collection/category/tags/materials
- publish/draft/feature library assets
- delete/soft-delete library assets

The library can still display domain-managed assets if useful, but it should not imply ownership over active domain references.

### Should Home/Content/Contact/Logo appear in media library by default?

Recommendation: not as the default main library inventory view.

Better behavior:

- Default media manager view: `media_role = media_image` / `purpose = library`.
- Provide filters/tabs for domain roles if needed:
  - Home images
  - Content images
  - Contact images
  - Logo/branding assets
- Logo/branding assets should be visible when filtering/searching, but not mixed into gallery inventory by default.
- Domain-managed assets should not be public gallery inventory unless intentionally copied/tagged/changed to library ownership.

### Should library assets be the main thing the media manager owns?

Yes. The media manager should primarily own reusable library/gallery/inventory assets. It should be able to inspect and maintain all media rows eventually, but its core product ownership is library inventory, not every template/domain reference.

### True source of classification

Folders improve debugging and operational clarity, but DB fields remain canonical:

- `Media.media_type` is the canonical media type.
- `Media.media_role` is the canonical domain/library role.
- `Media.collection` and `Media.category` are canonical business taxonomy fields.
- Site Config `identity.logo_media_key` is canonical for the active logo when media-backed.
- Page section JSON is canonical for which section image is active today.
- Future section media keys, if added, should become canonical over bare paths.

Do not make folder names the only source of classification. Folders are storage organization, not product truth.

## 5. Backward compatibility and migration

### Old path validity

Old paths must remain valid:

```text
/media/media/images/webp/...
/media/media/images/thumbs/...
```

Reasons:

- Existing `Media.file_path` and `Media.thumb_path` rows point there.
- Existing Site Config logo paths can point there.
- Existing page section JSON can store those paths directly.
- Frontend preview helpers understand `/media/media/images/...` and should keep doing so.

### Support both old and new shapes

Yes. During transition, the system should support both:

Old:

```text
/media/media/images/webp/<file_key>.webp
/media/media/images/thumbs/<file_key>.webp
```

New:

```text
/media/images/<purpose>/webp/<file_key>.webp
/media/images/<purpose>/thumbs/<file_key>.webp
```

The current `media_url_to_path()` already supports any URL under `/media/...` mapping to `MEDIA_DIR/...`, so delete/file resolution can remain path-driven instead of hardcoding either shape.

### Migration recommendation

Recommended now: no migration yet.

Reasons:

- The current cleanup goal can be achieved for new uploads first.
- Existing path strings are spread across media rows, Site Config, and page section JSON.
- Some paths are path-only references, not media-key references.
- A one-time migration would need reference scanning and rollback coverage.

Recommended transition strategy:

1. Add backend support for new path strategy.
2. Keep writing old shape unless caller purpose is supplied or role mapping is enabled.
3. Switch one low-risk caller to the new path shape.
4. Preserve old paths indefinitely during rollout.
5. Consider lazy or scripted migration only after new uploads are stable.

Migration options:

- None yet: recommended first step.
- Lazy migration: possible later when a media row is edited/replaced, but avoid surprising path changes for path-only consumers.
- One-time script: only after reference scanning exists for Media rows, Site Config, and page section JSON.
- Alias-based: useful if public URL cleanup is desired without moving files; keep it as a safety net, not the first implementation.

Smallest safe rollout:

- Add new image storage helper and path strategy.
- Make only new `site_logo` uploads write to `/media/images/logo/...`.
- Keep all existing `/media/media/images/...` paths valid.
- Do not migrate old files or update existing DB rows in the first pass.

## 6. Recommended implementation order

### Pass 1: backend path strategy support

Goal: enable old and new path shapes without changing caller behavior by default.

Likely files:

```text
backend/app/services/media/_storage.py
backend/app/services/media/images/uploads.py
backend/app/services/media/commands.py
backend/app/services/media/_serializers.py if exposing path metadata becomes useful
backend/app/schemas/media.py if adding upload fields/contracts
backend/app/api/endpoints/admin/media.py if accepting storage_purpose
```

Work:

- Add a helper like `get_media_dirs(media_type, purpose, variants)`.
- Keep `get_media_media_dirs()` or a compatibility wrapper for old shape.
- Add allowed image storage purposes: `home`, `content`, `contact`, `logo`, `library`, `general`.
- Add a deterministic role-to-purpose map.
- Accept optional `storage_purpose` in upload request, or derive from `media_role` for known roles.
- Keep delete using stored paths through `media_url_to_path()`.
- Do not migrate old files.

### Pass 2: logo uploader uses `images/logo`

Goal: prove the new path strategy with the most explicit domain caller.

Work:

- Site Config Branding already sends `media_role = site_logo`, `collection = branding`, `category = logo`.
- Route `site_logo` uploads to `media/images/logo/webp` and `media/images/logo/thumbs`.
- Keep Site Config storing `logo_media_key` and resolved `logo_path`.
- Header Nav/Footer remain unchanged.

### Pass 3: Home uploader uses `images/home`

Goal: make Home section uploads domain-managed.

Work:

- Extend `ImagePathPicker` to accept purpose/role props.
- Home section editors pass `purpose="home"` or `mediaRole="home_image"`.
- Uploads route to `media/images/home/...`.
- Existing Home image paths remain untouched.

### Pass 4: Content and Contact

Goal: move other template/domain upload callers.

Work:

- Content section editors pass `content` / `content_image`.
- Contact image callers should pass `contact` / `contact_image` when they exist.
- If Contact still has no image upload fields, document that the route is ready but unused.

### Pass 5: library/gallery path cleanup

Goal: make media manager uploads use the library folder by default.

Work:

- Media image library uploads with `media_role = media_image` route to `media/images/library/...`.
- Collection/category remain metadata/taxonomy, not folder names.
- Default media manager view stays focused on `media_image` / library assets.

### Pass 6: optional old-path migration

Only after new uploads are stable.

Possible work:

- read-only report of old-path rows and references
- one-time script for selected rows
- update `Media.file_path` / `thumb_path`
- update Site Config logo references where `logo_media_key` proves ownership
- update page section JSON only when a reliable media key/reference can be established
- keep old URL aliases or files until confidence is high

## Risks / things to avoid

1. Do not break existing `/media/media/images/...` URLs.
2. Do not migrate files in the same pass as adding path strategy.
3. Do not derive folder names from arbitrary user-entered `collection` or `category`.
4. Do not make the media library the owner of active Home/Content/Contact/Logo references.
5. Do not hide domain-specific ownership in generic shared components.
6. Do not teach Header Nav/Footer media storage rules; they should consume resolved paths only.
7. Do not delete domain-managed assets from the media manager without reference checks/warnings.
8. Do not store thumbnails as canonical public paths for logo/domain rendering.
9. Do not let role vocabulary drift between Site Profile, frontend options, and backend behavior.
10. Do not overbuild video/file support now; design the path helper so those types fit later.

## Final recommendation summary

Recommended folder structure for new image uploads:

```text
/media/images/home/webp/<file_key>.webp
/media/images/home/thumbs/<file_key>.webp
/media/images/content/webp/<file_key>.webp
/media/images/content/thumbs/<file_key>.webp
/media/images/contact/webp/<file_key>.webp
/media/images/contact/thumbs/<file_key>.webp
/media/images/logo/webp/<file_key>.webp
/media/images/logo/thumbs/<file_key>.webp
/media/images/library/webp/<file_key>.webp
/media/images/library/thumbs/<file_key>.webp
```

Recommended conceptual model:

```text
/media/<media_type>/<purpose>/<variant>/<file_key>.<ext>
```

Recommended ownership split:

- Shared upload engine owns processing, path strategy, stored paths, deletion mechanics, and compatibility.
- Home/Content/Contact/Site Config own active domain references.
- Media manager owns reusable library/gallery/inventory assets by default.
- DB fields remain the canonical classification source; folders are operational organization.

Smallest safe rollout path:

1. Add backend path strategy support while preserving old behavior.
2. Route only new `site_logo` uploads to `/media/images/logo/...`.
3. Route Home uploads to `/media/images/home/...` after `ImagePathPicker` accepts purpose/role props.
4. Route Content/Contact uploads similarly.
5. Route media manager uploads to `/media/images/library/...`.
6. Consider optional migration only after reference scanning and rollback planning.

## Verification

Run after this doc was created:

```text
cd /opt/fabermax/repos/cms && git diff --check
```
