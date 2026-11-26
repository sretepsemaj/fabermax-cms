---
kind: reference
domain: none
status: current
---

# Media render investigation

Branch: `media-render-investigation`
Date: 2026-07-13

## Scope

Investigate why images uploaded through the Media Manager are not rendering on the public Media page.

No code changes, refactors, commits, or pushes were made. This is an investigation-only workflow note.

## Summary

Likely root cause: role mismatch.

The public Media template currently queries only rows whose `media_role` matches the page content source. The current saved Media page (`/work`) uses `source.media_role = "media_image"`. The newest uploaded rows in the local DB are mostly `media_role = "content_image"`, so they are intentionally filtered out by the public media query even though they are `published`.

The observed local DB state does not point to a collection mismatch, status mismatch, public query bug, or collection/status normalization bug for the latest uploaded rows:

- The Media page source mode is `all`, so no collection filter is sent.
- The latest uploaded rows are `published` and `is_deleted = 0`.
- The backend public query applies the same role/status filters that the template asks for.
- Upload collection/category are slugified to lowercase, but collection is not part of the current `/work` query.

## Exact query chain

### Public Media page template

File: `frontend/src/features/pages/templates/media/public/template.astro`

Relevant chain:

```ts
const content = normalizeImageTemplateContent(page.content);
const source = content.source;
const collection = source.mode === 'filtered' && source.collection ? source.collection : undefined;

const media = await getMedia({
  apiBaseUrl,
  media_role: source.media_role,
  collection,
  limit: 24,
  sort: 'sort_order',
});
```

For the current saved `/work` Media page, this becomes:

```txt
GET /public/v1/media?limit=24&media_role=media_image&sort=sort_order
```

No `collection` parameter is included because `source.mode` is `all` and `source.collection` is empty.

### Frontend public API helper

File: `frontend/src/features/media/public/api.ts`

`getMedia()` builds query params from:

- `limit`
- `offset`
- `media_role`
- `collection`
- `category`
- `featured`
- `sort`

For this page it sends:

- `media_role = source.media_role`
- `collection = undefined` unless `source.mode === "filtered"` and `source.collection` is non-empty
- `limit = 24`
- `sort = "sort_order"`

### Backend public endpoint

File: `backend/app/api/endpoints/public/media.py`

`GET /public/v1/media` passes these values into `list_public_media_db()`:

```py
media = list_public_media_db(
    db,
    limit=limit,
    offset=offset,
    media_role=media_role,
    collection=collection,
    category=category,
    featured=featured,
    sort=sort,
)
```

### Backend query

File: `backend/app/services/media/queries.py`

`list_public_media_db()` always filters public media to:

```py
Media.is_deleted.is_(False)
Media.status == "published"
```

Then it conditionally adds:

```py
if media_role:
    Media.media_role == str(media_role).strip().lower()

if collection:
    Media.collection == str(collection).strip().lower()

if category:
    Media.category == str(category).strip().lower()

if featured is not None:
    Media.is_featured.is_(bool(featured))
```

Sort behavior:

- `sort = "newest"`: `Media.id.desc()`
- `sort = "title"`: `Media.title.asc(), Media.id.desc()`
- default / `sort = "sort_order"`: `Media.sort_order.asc(), Media.id.desc()`

So the current `/work` page effectively queries:

```sql
select *
from media
where is_deleted = 0
  and status = 'published'
  and media_role = 'media_image'
order by sort_order asc, id desc
limit 24 offset 0;
```

## Media page saved config

Local DB: `backend/data/app.db`

Current media page row:

```json
{
  "id": 4,
  "title": "Work",
  "path": "/work",
  "template": "media",
  "published": 1,
  "content_json": {
    "show_page_header": true,
    "page_header": {
      "eyebrow": "",
      "heading": "Gallery",
      "intro": ""
    },
    "source": {
      "mode": "all",
      "media_role": "media_image",
      "collection": ""
    },
    "display": {
      "layout_variant": "grid",
      "show_title": true,
      "show_description": false,
      "show_price": true,
      "show_collection": false,
      "show_materials": false
    },
    "links": []
  }
}
```

Current query contract from this saved config:

- `source.mode = "all"`
- `source.media_role = "media_image"`
- `source.collection = ""`
- Query includes `media_role=media_image`
- Query does not include `collection`
- Query includes `limit=24`
- Query includes `sort=sort_order`
- Backend also requires `status=published` and `is_deleted=false`

Template/content defaults agree on this shape:

- Frontend default: `frontend/src/features/pages/templates/media/schema/content.ts`
  - `source.mode = "all"`
  - `source.media_role = "media_image"`
  - `source.collection = ""`
- Backend default: `backend/app/cms/templates/media.py`
  - `source.mode = "all"`
  - `source.media_role = "media_image"`
  - `source.collection = ""`

## Exact upload metadata chain

### Admin Media upload page

File: `frontend/src/pages/admin/media/images/index.astro`

The admin page chooses the active upload/list role as:

```ts
const requestedMediaRole = Astro.url.searchParams.get('media_role')?.trim() ?? '';
const defaultMediaRole = siteProfile?.media_vocabulary.roles[0] || 'media_image';
const mediaRole = requestedMediaRole || defaultMediaRole;
```

Current active site profile vocabulary from the local DB:

```json
{
  "roles": [
    "home_image",
    "content_image",
    "contact_image",
    "media_image",
    "site_logo"
  ],
  "collections": []
}
```

That means the Media Manager page defaults to the first profile role (`home_image`) unless the URL provides `?media_role=...`. The observed latest uploads are `content_image`, which implies the admin was likely on `/admin/media/images?media_role=content_image` or otherwise selected that role before upload.

### Upload form fields

File: `frontend/src/features/media/images/admin/components/ImageMediaPage.astro`

Form action:

```html
<form method="POST" enctype="multipart/form-data" action="/admin/action/media/upload">
```

Important fields:

- `name="media_role"` selected from profile media roles, current `mediaRole` selected
- `name="collection"` selected from profile collections; empty option means no collection
- `name="category"` free text
- `name="isPublished"`, checked by default
- `name="isFeatured"`, unchecked by default

### Astro upload action

File: `frontend/src/pages/admin/action/media/upload.ts`

Defaults and mapping:

```ts
const mediaRole = readTrimmed(form, 'media_role') ?? 'media_image';

await uploadAdminImageMedia(file, {
  media_type: 'image',
  media_role: mediaRole,
  status: form.has('isPublished') ? 'published' : 'draft',
  is_featured: form.has('isFeatured'),
  collection: readTrimmed(form, 'collection') ?? readTrimmed(form, 'section'),
  category: readTrimmed(form, 'category'),
  ...
});
```

So upload defaults are:

- `media_role`: submitted form value, else `media_image`
- `collection`: submitted `collection`, else submitted legacy `section`, else omitted
- `category`: submitted `category`, else omitted
- `status`: `published` if `isPublished` checkbox is present, otherwise `draft`

Because the upload form checks Published by default, normal uploads should be `published` unless the admin unchecked it.

### Frontend admin API helper

File: `frontend/src/features/media/admin/api.ts`

`uploadAdminMedia()` appends the form fields into `FormData` and posts:

```txt
POST /admin/v1/media/upload
```

### Backend admin upload endpoint

File: `backend/app/api/endpoints/admin/media.py`

Endpoint defaults:

```py
collection: str | None = Form(None)
category: str | None = Form(None)
status: str | None = Form("draft")
is_featured: str | None = Form(None)
media_role: str | None = Form("media_image")
```

Then:

```py
process_upload_db(
    collection=collection,
    category=category,
    status=status or "draft",
    is_featured=parsed_is_featured,
    media_role=media_role or "media_image",
)
```

### Backend upload persistence

File: `backend/app/services/media/images/uploads.py`

Persistence defaults/normalization:

```py
normalized_collection = slugify(collection or "general")
normalized_category = slugify(category or "general")
normalized_status = normalize_status(status)

row = Media(
    media_type="image",
    media_role=media_role or "media_image",
    status=normalized_status,
    is_featured=normalized_is_featured,
    collection=normalized_collection,
    category=normalized_category,
    ...
)
```

Upload DB defaults are:

- `media_role`: supplied `media_role`, else `media_image`
- `collection`: `slugify(collection or "general")`
- `category`: `slugify(category or "general")`
- `status`: normalized submitted status; frontend upload sends `published` by default
- `is_featured`: false unless submitted truthy and status remains `published`

Storage path follows role via `backend/app/services/media/_storage.py`:

- `media_image` -> `/media/images/library/...`
- `content_image` -> `/media/images/content/...`
- `home_image` -> `/media/images/home/...`
- `contact_image` -> `/media/images/contact/...`
- `site_logo` -> `/media/images/logo/...`

## Real row comparison

Current `/work` Media page expects:

```txt
source.mode: all
source.media_role: media_image
source.collection: empty / no collection filter
backend-required status: published
backend-required is_deleted: false
```

A latest uploaded row in the local DB:

```json
{
  "id": 36,
  "file_key": "hope-dies-last-42x42-mm-24f92a293a6c4fc883c09a7cfe086f09",
  "title": "Hope_Dies_Last-42x42-mm",
  "media_role": "content_image",
  "status": "published",
  "collection": "general",
  "category": "general",
  "is_deleted": 0,
  "sort_order": 0,
  "file_path": "/media/images/content/webp/hope-dies-last-42x42-mm-24f92a293a6c4fc883c09a7cfe086f09.webp"
}
```

Comparison:

- Role: mismatch (`content_image` row vs `media_image` page query)
- Status: match (`published`)
- Collection: not relevant for current query because page mode is `all`
- Deleted visibility: match (`is_deleted = 0`)
- Sort/limit: not the blocker; row would be included by id-desc tie-break if role matched

Simulated local DB query for current `/work` contract returned 3 rows:

```txt
media_role=media_image, status=published, is_deleted=0, no collection filter, sort_order asc/id desc, limit 24
```

Those rows were ids 20, 4, and 3.

Simulated same query with `media_role=content_image` returned 24 rows from a larger set of 31 matching rows; latest ids began 36, 35, 34, 33, 32.

## Mismatch analysis

### Role mismatch

Likely.

Evidence:

- Media page saved source is `media_image`.
- Latest uploaded rows are `content_image`.
- Public query filters exact role equality after lowercasing the query value.
- The admin Media Manager can default/select roles independently from the Media page source.

### Collection mismatch

Unlikely for the current `/work` page.

Evidence:

- `source.mode = "all"`.
- `source.collection = ""`.
- `template.astro` only sends collection when `source.mode === "filtered" && source.collection`.
- Current query therefore has no collection filter.

Collection could become a future mismatch if the page is changed to `filtered` and profile collection labels do not match upload-normalized slugs, but that is not the observed blocker here.

### Status/visibility mismatch

Unlikely for the latest uploaded rows inspected.

Evidence:

- Public query requires `status = "published"` and `is_deleted = false`.
- Latest uploaded rows inspected are `published` and `is_deleted = 0`.
- Upload form defaults Published to checked, so the Astro action sends `status: "published"` by default.

### Query bug

Unlikely.

The public template asks for `media_role = source.media_role`, and backend returns published, non-deleted rows for that role. The query returned existing `media_image` rows in the local DB. The behavior matches the saved page config.

### Normalization bug

Not the likely blocker for the current page.

Observed upload normalizations:

- `collection` and `category` are slugified and default to `general`.
- Public query lowercases role/collection/category filter values.
- The current page has no collection/category filter.

Potential minor hardening note: upload persistence stores `media_role=media_role or "media_image"` without lowercasing, while public queries compare to `str(media_role).strip().lower()`. Current UI/profile values are already lowercase, so this is not the observed issue. If admins could submit mixed-case role strings, rows could become invisible to lowercase public role queries.

## Smallest safe fix

Pick one product contract and make the admin defaults/page defaults align.

Smallest data/config fix for the current site:

1. If the `/work` Media page should show the newly uploaded artwork rows, update the Media page source role from `media_image` to `content_image` in the page editor, or update the uploaded rows to `media_image` if they are intended to be gallery/library media.
2. Keep `source.mode = "all"` unless the page should intentionally filter by collection.

Smallest code fix if the desired behavior is “Media Manager uploads should feed Media pages by default”:

- Change the Media Manager default role selection so `/admin/media/images` defaults to `media_image`, not `siteProfile.media_vocabulary.roles[0]`.
- Keep profile roles as selectable options, but prefer `media_image` when present.

Candidate narrow change location:

```ts
// frontend/src/pages/admin/media/images/index.astro
const defaultMediaRole = siteProfile?.media_vocabulary.roles.includes('media_image')
  ? 'media_image'
  : siteProfile?.media_vocabulary.roles[0] || 'media_image';
```

That avoids broad refactors and aligns the generic Media Manager upload default with the Media page default/query contract.

If the intended domain model is different — for example, `content_image` is meant to be the public artwork/gallery role — then instead change the Media template/site-profile starter default and existing Media page content source to `content_image`. Do not make both roles equivalent without a larger design decision, because roles currently drive storage purpose and page filtering.

## Verification

Performed:

```bash
cd /opt/fabermax/repos/cms && git diff --check
```

Result: passed with exit code 0.
