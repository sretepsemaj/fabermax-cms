---
kind: reference
domain: none
status: current
---

# Site Config Logo + Media System Audit

Branch: `site-config-logo-audit`

This is an audit/planning pass only. It maps the current Site Config branding/logo flow and the current media upload/path-picker system so a future implementation can upload, store, select, and delete the site logo safely.

No code, backend, frontend, schema, or behavior changes are made by this document.

## Implementation note: first MVP bridge

The first media-backed logo implementation pass now uses `identity.logo_media_key` as the optional managed-media identity. `identity.logo_path` remains the render/fallback path for manual/static compatibility, and `identity.logo_thumb_path` is an admin preview convenience.

Site Config serialization resolves `logo_path` and `logo_thumb_path` from `logo_media_key` when the media key points to a valid, non-deleted media row. If the key is absent or invalid, the serializer preserves the stored/manual `logo_path` fallback.

The Branding card now previews the current logo, can upload a logo through the media backend using `media_role = site_logo`, can choose an existing image, and has a clear-only `Remove logo` action. Remove clears the active Site Config logo fields only; it does not delete media rows or files.

## Read first / related workflow docs

Inspected workflow context:

- `orion/workflows/component-system-plan.md`
- `orion/workflows/admin-ui-ownership-plan.md`
- `orion/workflows/site-config-theme-system.md`
- `orion/workflows/site-config-card-apply-system.md`
- related component/admin cleanup notes that mention Site Config, media, branding, uploads, or component ownership

Relevant ownership direction from those docs:

- Site Config owns site identity, theme, fonts, and shared brand settings.
- Header Nav/Footer consume Site Config identity/logo/theme, but should not own logo storage.
- Media owns uploaded assets, file processing, metadata, storage paths, and deletion.
- Admin pages should stay feature-owned and should not hide cross-feature responsibilities in generic shared components too early.

## 1. Current logo ownership map

### Current Site Config fields

Current frontend type:

- `frontend/src/features/siteConfig/core/types.ts`
  - `SiteIdentity.site_name: string`
  - `SiteIdentity.logo_path?: string | null`
  - `SiteIdentity.logo_alt_text?: string | null`

Current backend schema:

- `backend/app/schemas/site_config.py`
  - `SiteIdentity.logo_path: str | None`
  - `SiteIdentity.logo_alt_text: str | None`

Current backend model:

- `backend/app/models/site_config.py`
  - stores identity as JSON in `site_config.identity_json`
  - there is no first-class `logo_media_id` column or typed relationship

Current backend defaults:

- `backend/app/services/site_config/_defaults.py`
  - `identity.logo_path = None`
  - `identity.logo_alt_text = None`

Current frontend fallback:

- `frontend/src/layouts/BaseLayout.astro`
  - local `defaultSiteConfig.identity.logo_path = null`
  - local `defaultSiteConfig.identity.logo_alt_text = null`

### Current admin editing path

Current Branding card:

- `frontend/src/pages/admin/site.astro`
  - loads admin Site Config via `getAdminSiteConfig`
  - renders `SitePage`
- `frontend/src/features/siteConfig/admin/components/SitePage.astro`
  - renders the form `#site_form`
  - wraps Branding with `SiteBrandingSection`
  - submits to `/admin/action/site/save`
- `frontend/src/features/siteConfig/admin/components/SiteBrandingSection.astro`
  - renders `site_name` text input
  - renders `logo_path` text input
  - renders `logo_alt_text` text input
  - help text currently says: `Use a path under /public, like /logo.svg.`
  - no inline upload, no media picker, no preview, no delete button
- `frontend/src/features/siteConfig/admin/forms/siteConfigForm.ts`
  - `parseSiteConfigForm()` reads:
    - `site_name`
    - `logo_path`
    - `logo_alt_text`
  - empty `logo_path` becomes `null`
  - empty `logo_alt_text` falls back to `siteName`
- `frontend/src/pages/admin/action/site/save.ts`
  - sends full PUT payload to `/admin/v2/site-config`

### Current backend save path

Backend routes:

- `backend/app/api/endpoints/admin/site_config.py`
  - `GET /admin/v2/site-config`
  - `PUT /admin/v2/site-config`
  - `PATCH /admin/v2/site-config`

Backend service:

- `backend/app/services/site_config/commands.py`
  - `update_site_config()` writes `payload.identity.model_dump()` directly into `row.identity_json`
  - `patch_site_config()` deep-merges `identity` patches into existing `identity_json`

Serializer:

- `backend/app/services/site_config/_serializers.py`
  - `serialize_site_config()` validates `identity_json` into `SiteIdentity`
  - no media lookup is performed
  - `logo_path` is passed through as stored text

### Current public render path

Public layout config loading:

- `frontend/src/layouts/BaseLayout.astro`
  - for public pages, calls `loadPublicLayoutConfig()` from `frontend/src/layouts/public/ssr.ts`
  - for admin pages, calls `loadAdminLayoutConfig()` from `frontend/src/layouts/admin/ssr.ts`
  - receives `siteConfig`, `headerNav`, `footer`, and `navItems`

Public Site Config API:

- `backend/app/api/endpoints/public/site_config.py`
  - `GET /public/v2/site-config`
  - returns `SiteConfigRead`, including `identity.logo_path`

Header/Footer consumption:

- `BaseLayout.astro` passes:
  - `siteName={siteConfig.identity.site_name}`
  - `logoPath={siteConfig.identity.logo_path ?? ''}`
  - to `HeaderNav`
- `BaseLayout.astro` also passes the same logo path to `CmsFooter`

Header Nav does not read Site Config directly. The public layout layer passes normalized Site Config identity into Header Nav. Header Nav only receives a string prop named `logoPath`.

### Current logo behavior summary

Current logo is path-only:

- Site Config stores `identity.logo_path` as text in JSON.
- Admin edits it manually as a string.
- Backend validates only as optional string through Pydantic.
- Public render uses the stored path directly as `<img src>` in Header Nav/Footer.
- There is no media identity, no ownership relation, no automatic cleanup, and no way to know whether the path points at a managed media asset or a manually placed public/static asset.

## 2. Current media upload/path-picker map

### Media admin pages

Routes discovered:

- `frontend/src/pages/admin/media/index.astro`
  - media landing page
- `frontend/src/pages/admin/media/images/index.astro`
  - image library page
- `frontend/src/pages/admin/media/images/edit.astro`
  - image edit page

The user-specified old paths are not current files:

- `frontend/src/pages/admin/media.astro` does not exist
- `frontend/src/pages/admin/media/[id].astro` does not exist

### Image library upload form

Image library page:

- `frontend/src/features/media/images/admin/components/ImageMediaPage.astro`

Upload form:

- `method="POST"`
- `enctype="multipart/form-data"`
- `action="/admin/action/media/upload"`
- file field accepts `image/jpeg,image/png`
- metadata fields include:
  - `media_role`
  - `collection`
  - `category`
  - `title`
  - `description`
  - `price`
  - `tags`
  - `materials`
  - `isPublished`
  - `isFeatured`

Frontend action route:

- `frontend/src/pages/admin/action/media/upload.ts`
  - reads file and form metadata
  - calls `uploadAdminImageMedia()`
  - defaults `media_role` to `media_image`
  - redirects back to `/admin/media/images?media_role=...`

Frontend API:

- `frontend/src/features/media/images/admin/api.ts`
  - re-exports media admin API helpers
- `frontend/src/features/media/admin/api.ts`
  - `uploadAdminMedia(file, input)` posts to `/admin/v1/media/upload`
  - `uploadAdminContentMedia(file, input)` is a narrower helper for path-picker uploads

Backend route:

- `backend/app/api/endpoints/admin/media.py`
  - `POST /admin/v1/media/upload`
  - accepts file plus metadata fields
  - defaults `status` to `draft`
  - defaults `media_role` to `media_image`
  - calls `process_upload_db()`

Backend service:

- `backend/app/services/media/images/uploads.py`
  - validates content type and size
  - opens image via Pillow
  - generates webp and thumbnail files
  - creates a `Media` row
  - returns a serialized media item

### Image edit/delete flow

Edit page:

- `frontend/src/features/media/images/admin/components/EditImageMediaPage.astro`
  - displays current image
  - can replace file on save
  - can update media metadata
  - includes `Delete media` form

Save action:

- `frontend/src/pages/admin/action/media/save.ts`
  - calls `saveAdminImageMedia()`
  - endpoint: `/admin/v1/media/{file_key}/save`

Delete action:

- `frontend/src/pages/admin/action/media/delete.ts`
  - calls `deleteAdminImageMedia(fileKey)`
  - endpoint: `DELETE /admin/v1/media/{file_key}`

Backend delete:

- `backend/app/services/media/commands.py`
  - `delete_admin_media_db()`
  - deletes `row.file_path` and `row.thumb_path` from storage
  - sets `status = archived`
  - sets `is_featured = False`
  - sets `is_deleted = True`
  - sets `deleted_at`
  - leaves the DB row as a soft-deleted audit/history record

### Current image path picker

Path picker component:

- `frontend/src/features/media/images/admin/components/ImagePathPicker.astro`

Current consumers include page/section/template editors, not Site Config Branding:

- home hero image editor
- home image/link/text editor
- content hero image editor
- content image/link/text editor
- generic structured field renderer for `image_path`
- page sections editor bootstrap area

Picker state:

- hidden input stores a string path
- it writes `item.webp_path` from the selected media item
- upload writes `uploaded.webp_path`
- clear sets the hidden input to an empty string

Picker upload helper:

- `uploadAdminContentMedia(file, { title })`
  - media type: `image`
  - media role: `media_image`
  - status: `published`
  - title: file basename
  - returns `webp_path` and `thumb_path`

Picker library helper:

- `listAdminContentMedia({ limit: 24, offset: 0 })`
  - calls `/admin/v1/media?...`
  - does not filter by `media_role`
  - maps all returned media to simple list items

Picker preview path handling:

- `frontend/src/features/media/images/core/paths.ts`
  - absolute URLs pass through
  - leading `/...` paths pass through
  - `media/media/images/...` becomes `/media/media/images/...`
  - `media/images/...` becomes `/media/media/images/...`
  - bare filenames become `/media/media/images/<filename>`

### Path-based vs id-based selection

Current selection is path-based.

The picker and content editors store the selected image by public `webp_path`, not by media id or `file_key`.

Media objects do have stable identifiers:

- database `id`
- stable `file_key`
- public `file_path`
- `thumb_path`

But current picker contract returns/stores path strings, not ids.

## 3. Storage, naming, webp/thumb behavior

### Storage root and URL prefix

Backend config:

- `backend/app/core/config.py`
  - `DATA_DIR` defaults to `backend/app/data` via project root resolution unless overridden
  - `MEDIA_DIR = DATA_DIR / "media"`
  - `MEDIA_URL_PREFIX` defaults to `/media`
  - `MAX_UPLOAD_SIZE_MB = 10`
  - allowed image MIME types: `image/jpeg`, `image/png`, `image/webp`
  - `IMAGE_MAX_WIDTH = 1600`
  - `IMAGE_THUMB_WIDTH = 400`
  - `IMAGE_WEBP_QUALITY = 82`

FastAPI static mount:

- `backend/app/main.py`
  - mounts `MEDIA_URL_PREFIX` to `MEDIA_DIR`

Storage helper:

- `backend/app/services/media/_storage.py`
  - `get_media_media_dirs("images")` ensures:
    - `MEDIA_DIR / "media" / "images" / "webp"`
    - `MEDIA_DIR / "media" / "images" / "thumbs"`

Because `MEDIA_URL_PREFIX` defaults to `/media`, current image URLs are shaped like:

- full image: `/media/media/images/webp/<file_key>.webp`
- thumb: `/media/media/images/thumbs/<file_key>.webp`

The doubled `media/media` is current behavior from URL prefix `/media` plus storage subpath `media/images/...`.

### File naming

Upload naming:

- `backend/app/services/media/images/uploads.py`
  - `new_file_base(title)`
  - slugifies `title` or `media`
  - appends a UUID hex suffix
  - example shape: `<slugified-title>-<uuidhex>`

Saved file paths:

- webp: `<file_key>.webp`
- thumb: `<file_key>.webp`
- both are stored under separate folders

Replacement behavior:

- `backend/app/services/media/commands.py`
  - replacing an existing media file reuses the same `file_key`
  - overwrites webp/thumb files at the same derived file paths
  - updates `row.file_path` and `row.thumb_path`

Path normalization:

- `normalize_file_key()` strips `.json` or `.webp`
- rejects keys containing `/` or `\`

### Webp/thumb generation

Image processing:

- `backend/app/services/media/images/_processing.py`
  - opens upload with Pillow
  - converts to RGB
  - saves WEBP
  - if image width exceeds target max width, resizes proportionally
  - no crop behavior
  - no separate original-file preservation

Upload generation:

- full webp max width: `IMAGE_MAX_WIDTH` default 1600
- thumb webp max width: `IMAGE_THUMB_WIDTH` default 400

Current accepted upload MIME types:

- backend allows jpeg/png/webp
- image library form accepts jpeg/png
- path picker accepts jpeg/png/webp
- edit replacement accepts jpeg/png/webp

### Existing media role/category distinction

There is an existing `media_role` field in the `Media` model and API.

Current known role vocabulary from Site Profile defaults:

- `home_image`
- `content_image`
- `contact_image`
- `media_image`

At audit time there was no built-in `site_logo` role in Site Profile defaults/vocabulary. The first MVP bridge adds `site_logo` to the role vocabulary so inline Branding uploads can be tagged intentionally.

Admin image pages can display/filter roles from Site Profile vocabulary and current selected values. The backend does not enforce role vocabulary in the media upload endpoint; it stores the provided string.

Current Site Config Branding does not use media roles because it does not use the media backend at all.

## 4. Ownership recommendation

### Option A: `logo_path` only

Pros:

- smallest change
- matches current Site Config contract
- easiest to render publicly
- supports external/manual/static paths
- no media lookup needed in public layout

Cons:

- cannot reliably delete underlying media asset
- cannot know if path is managed by media library or manually typed
- can orphan files when logo is replaced
- can break if media path changes
- no stable identity for edit/replace/delete
- no easy way to show source metadata/title/alt beyond the copied path

Assessment:

- Acceptable as compatibility fallback.
- Not clean enough as the target ownership model.

### Option B: `logo_media_id` only

Pros:

- reliable identity
- allows safe backend relation/lookup
- delete/replace decisions can target the actual media row
- avoids path drift

Cons:

- public render still needs a resolved path
- public layout must either join Site Config to Media or make an extra request
- harder migration from current path-only config
- does not support static/external logo paths unless separate fallback exists
- using raw numeric DB id in frontend contracts may be less stable than `file_key`

Assessment:

- Better identity, but incomplete by itself for public rendering.
- If using a media identity field, consider whether `logo_media_id` should be numeric DB id or stable `file_key`. Current APIs often use `file_key` for routes and URLs.

### Option C: `logo_media_id` + resolved/public `logo_path`

Pros:

- best separation of concerns
- Site Config can own the logo choice
- Media can own the asset
- public consumers still receive a direct renderable path
- backend can resolve the path from media identity
- supports safe delete/replace decisions
- can keep path fallback for manually entered/static legacy logos

Cons:

- requires schema/serializer changes
- requires migration/backfill strategy for existing `logo_path`
- requires careful distinction between stored canonical identity and serialized convenience path
- requires delete UI to understand whether the active logo is media-backed or path-only

Assessment:

- Long-term-best option.
- Also the safest architecture if implemented incrementally with backward compatibility.

### Recommended model

MVP-best:

- Add a media-backed logo field while preserving current `logo_path` compatibility.
- Prefer storing `logo_media_id` or `logo_media_key` as canonical when selected/uploaded from media.
- Continue serializing a resolved `logo_path` for Header Nav/Footer/public render.
- Keep existing manual `logo_path` support as fallback until migration is complete.

Long-term-best:

- Canonical Site Config identity:
  - `logo_media_id` or `logo_media_key`: selected managed media asset
  - `logo_alt_text`: branding alt text override
  - optional `logo_path`: compatibility/manual fallback only
- Serializer output:
  - `logo_path`: resolved public image path for render
  - `logo_media_id`/`logo_media_key`: identity for admin/edit/delete
  - optional `logo_thumb_path`: preview convenience
- Header Nav/Footer continue to consume a render-ready `logoPath` string and do not know about media storage.

Important naming note:

- The user asked to evaluate `logo_media_id`. The current media admin routes are `file_key`-centric, while the model also has numeric `id`.
- If the codebase wants admin actions to avoid numeric id routing, `logo_media_key` may be more ergonomic than `logo_media_id`.
- If database referential integrity is desired later, `logo_media_id` can be the canonical relation and `file_key` can remain the route/public admin handle.

## 5. Delete behavior recommendation

There are two distinct actions that should not be conflated.

### Clear active logo reference only

Meaning:

- Site Config no longer uses this logo.
- Underlying media asset remains in the media library/storage.
- Header/Footer fall back to site name/no logo.

Recommended UI copy:

- `Remove logo from site`
- or `Clear current logo`

Backend behavior:

- set `identity.logo_media_id/logo_media_key = null`
- set resolved/stored `identity.logo_path = null` if it was media-backed or if user confirms clearing path
- keep media row and files unchanged

This should be the default/safest action for a Branding card `Remove` button.

### Delete underlying media asset too

Meaning:

- Site Config stops using this logo.
- Media service deletes webp/thumb files.
- Media row is soft-deleted/archived.

Recommended UI copy:

- `Delete logo asset from media library`
- require confirmation
- explain if the asset may be shared elsewhere

Backend behavior:

- verify the active logo is media-backed
- verify it is safe to delete or at least warn about shared usage
- clear Site Config reference first or transactionally with media deletion
- call existing media delete service

Current media delete already removes files and soft-deletes the row, but it does not know about Site Config references. A direct media delete today could leave `identity.logo_path` pointing at a missing file if that path was used manually.

### Recommended Branding card behavior for “Delete logo”

Use safer semantics:

- Primary action should clear/remove the active logo reference only.
- If the active logo was uploaded inline specifically for branding, offer a secondary confirmed option to also delete the underlying media asset.
- If the logo is selected from general media or its sharing status is unknown, default to clear-only and require explicit confirmation for asset deletion.

Practical MVP:

- Button label: `Remove logo`
- Behavior: clear active Site Config logo reference only.
- Add a separate small danger action only when media-backed: `Delete asset too` / `Delete from media library`.

## 6. Branding-card UX recommendation

Recommended Branding card UX:

1. Current logo preview
   - show current resolved logo image if present
   - show empty state otherwise
   - show source metadata if media-backed: title/file key/role

2. Upload logo inline
   - use media backend upload endpoint
   - default metadata:
     - `media_type = image`
     - `media_role = site_logo` or temporary `media_image` if role addition is deferred
     - `status = published` or a logo-specific public availability flag
     - `title = Logo` or file basename
     - `collection = branding` or empty, depending on the role strategy
   - after upload, update Site Config logo media identity and resolved path

3. Choose existing media asset
   - open/select from media library
   - preferably filter to image media and optionally `site_logo`/branding role first
   - allow choosing general media with clear source label

4. Remove / replace current logo
   - replace should upload/select a new asset and update Site Config
   - remove should clear Site Config reference only by default
   - asset deletion should be separate and confirmed

5. Alt text / label
   - preserve `logo_alt_text` as Site Config-owned branding text
   - default to site name
   - do not rely only on media `alt_text`, because the same image can be used with different context elsewhere
   - optionally seed media `alt_text` from logo alt text during upload, but keep Site Config override canonical for logo rendering

## 7. Media-role recommendation

Recommendation: add a dedicated role such as `site_logo`, but do it intentionally.

Why it is useful:

- makes branding uploads distinguishable from gallery/content images
- helps the picker filter/select relevant assets
- makes cleanup/migration safer
- lets the media library display branding assets separately
- avoids mixing a logo into public gallery/content inventory

MVP stance:

- Worth doing if the implementation already touches media upload metadata and Site Profile vocabulary.
- If keeping scope extremely small, upload with existing `media_image` but set `collection = branding` or title prefix and plan a follow-up to add `site_logo`.

Best MVP recommendation:

- Add `site_logo` to media role vocabulary and use it for inline Branding uploads.
- Do not overbuild a generic asset taxonomy yet.
- Keep the role as metadata, not as the primary ownership relation. Site Config still owns which logo is active.

Important current constraint:

- `ALLOWED_SITE_PROFILE_MEDIA_ROLES` currently does not include `site_logo`.
- Backend media upload does not enforce that list, but admin role dropdowns and profile-derived role options will not naturally surface `site_logo` until the vocabulary is updated.

## 8. Risks and migration strategy

### Biggest risks

1. Breaking current path-only Site Config behavior
   - existing sites may have manually typed `/logo.svg` or another public path
   - do not remove `logo_path` support immediately

2. Orphaning media files
   - replacing a path-only logo with a media-backed logo will not clean up old files unless the old path was known media-owned
   - inline uploads that are never saved into Site Config can leave unused assets

3. Deleting shared assets unexpectedly
   - the same media asset may be used in pages/sections/gallery and as logo
   - a Branding card delete action must not blindly delete shared media

4. Storing only paths and losing reliable identity
   - path-only references cannot safely distinguish media-owned files from static/manual paths
   - path-only references make delete/replace semantics ambiguous

5. Thumbnail/webp mismatch
   - public logo should likely use full `file_path`/webp, while admin preview can use thumb
   - do not accidentally store thumb as the canonical public logo path

6. Frontend/backend contract confusion
   - admin needs identity fields for editing/deleting
   - public render only needs a resolved image path
   - Header Nav/Footer should not be taught media ownership

7. Media delete can currently break references
   - existing media delete removes files and soft-deletes the media row
   - it does not scan or clear Site Config/page references

8. Role vocabulary drift
   - media backend can store arbitrary `media_role`
   - Site Profile vocabulary controls admin options
   - adding `site_logo` only in one layer will produce confusing UI

### Migration strategy

Safe sequence:

1. Contract addition, backwards-compatible
   - add optional `logo_media_id` or `logo_media_key` to Site Config identity schema/types/defaults
   - keep `logo_path`
   - update serializers to resolve `logo_path` from media identity when present, else preserve stored/manual path

2. Read-only admin display
   - Branding card shows current preview and whether it is path-only or media-backed
   - no destructive actions yet

3. Upload/select wiring
   - add inline upload using media backend
   - upload as `site_logo` if vocabulary is added
   - save media identity into Site Config
   - serialize resolved path for public render

4. Clear-only remove
   - implement `Remove logo` to clear active Site Config reference
   - do not delete media files in the first pass

5. Confirmed delete asset
   - add optional media deletion only after reference checks/warnings exist
   - clear Site Config reference before/with delete

6. Migration/cleanup
   - existing path-only values remain supported
   - optionally provide a one-time admin prompt to import/select a managed media asset
   - do not auto-delete files from path-only legacy values

## 9. Recommended next implementation pass

Safest next coding pass:

1. Add logo ownership contract fields only
   - backend schema/types/defaults for optional media identity
   - frontend Site Config types/normalizer/form parser support
   - serializer resolves public `logo_path` from media identity when available
   - preserve old path-only behavior

2. Add Branding card preview and clear-only behavior
   - preview current resolved logo
   - show current path/media source
   - `Remove logo` clears reference only
   - no media deletion yet

3. Add inline upload/select
   - reuse media backend upload
   - set role/category metadata intentionally
   - on successful upload/select, store media identity in Site Config
   - keep Header Nav/Footer unchanged; they continue consuming resolved `logoPath`

4. Add media role vocabulary support
   - add `site_logo` to allowed/default Site Profile vocabulary if using that role
   - filter Branding picker to relevant role while still allowing existing media selection

5. Add confirmed asset deletion later
   - only after shared-reference risks are handled
   - should be explicit and separate from clearing active logo

## 10. Current source map

### Site Config / Branding

- `frontend/src/pages/admin/site.astro`
- `frontend/src/features/siteConfig/admin/components/SitePage.astro`
- `frontend/src/features/siteConfig/admin/components/SiteBrandingSection.astro`
- `frontend/src/features/siteConfig/admin/forms/siteConfigForm.ts`
- `frontend/src/features/siteConfig/admin/api.ts`
- `frontend/src/features/siteConfig/core/types.ts`
- `frontend/src/features/siteConfig/core/normalize.ts`
- `frontend/src/pages/admin/action/site/save.ts`
- `backend/app/models/site_config.py`
- `backend/app/schemas/site_config.py`
- `backend/app/api/endpoints/admin/site_config.py`
- `backend/app/api/endpoints/public/site_config.py`
- `backend/app/services/site_config/commands.py`
- `backend/app/services/site_config/queries.py`
- `backend/app/services/site_config/_serializers.py`
- `backend/app/services/site_config/_defaults.py`

### Media upload/library/path picker

- `frontend/src/pages/admin/media/index.astro`
- `frontend/src/pages/admin/media/images/index.astro`
- `frontend/src/pages/admin/media/images/edit.astro`
- `frontend/src/pages/admin/action/media/upload.ts`
- `frontend/src/pages/admin/action/media/save.ts`
- `frontend/src/pages/admin/action/media/delete.ts`
- `frontend/src/features/media/images/admin/components/ImageMediaPage.astro`
- `frontend/src/features/media/images/admin/components/EditImageMediaPage.astro`
- `frontend/src/features/media/images/admin/components/ImagePathPicker.astro`
- `frontend/src/features/media/admin/api.ts`
- `frontend/src/features/media/core/types.ts`
- `frontend/src/features/media/images/core/paths.ts`
- `backend/app/models/media.py`
- `backend/app/schemas/media.py`
- `backend/app/api/endpoints/admin/media.py`
- `backend/app/api/endpoints/public/media.py`
- `backend/app/services/media/images/uploads.py`
- `backend/app/services/media/images/_processing.py`
- `backend/app/services/media/commands.py`
- `backend/app/services/media/queries.py`
- `backend/app/services/media/_storage.py`
- `backend/app/services/media/_paths.py`
- `backend/app/services/media/_serializers.py`

### Public header/footer usage

- `frontend/src/layouts/BaseLayout.astro`
- `frontend/src/layouts/public/ssr.ts`
- `frontend/src/layouts/admin/ssr.ts`
- `frontend/src/features/headerNav/public/components/HeaderNav.astro`
- `frontend/src/features/footer/public/components/CmsFooter.astro`

## Final recommendation summary

Current state:

- logo is a path-only Site Config identity field
- media is a separate managed asset system with ids/file keys/webp/thumb paths
- current path picker selects/stores paths, not media identity
- there is no current link between Site Config logo and Media rows

Recommended target:

- Site Config owns active logo selection
- Media owns asset storage/processing/deletion
- Header Nav/Footer consume a resolved public path only
- store media identity for managed logos and serialize a resolved `logo_path` for rendering
- keep path-only compatibility for legacy/static/manual paths
- make Branding card remove clear the active reference by default; destructive media deletion must be separate and confirmed
