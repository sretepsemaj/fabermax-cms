---
kind: reference
domain: none
status: current
---

# Media `/work` query investigation

Branch: `media-manager-default-role`
Date: 2026-07-13

## Scope

Investigate why a newly uploaded Media Manager image still does not appear on the `/work` Media page after the Media Manager default role fix to `media_image`.

Investigation only. No refactor, commit, or push.

Note: the branch already had an unrelated pending implementation edit in `frontend/src/pages/admin/media/images/index.astro` from the Media Manager default-role pass. This investigation added only this workflow document.

## Short answer

The newly uploaded row is now classified correctly for the `/work` Media page query:

- `media_role = media_image`
- `status = published`
- `is_deleted = 0`
- stored under `/media/images/library/...`

The backend/public query contract should include it. A direct SQLite simulation of the public query returns the new row first.

The likely real cause is a frontend image-normalization bug after the query returns data:

```ts
// frontend/src/features/media/images/core/normalize.ts
function isImageMedia(item: MediaItem | null | undefined): item is MediaItem {
  return Boolean(item && item.Media_type === 'image');
}
```

`MediaItem` has `media_type`, not `Media_type`. The public API normalizer writes `media_type: 'image'`. Because `item.Media_type` is undefined, `toImageMediaViewItems()` filters out every fetched media row before `ImageGrid.astro` receives `items`.

So this is not a role/status/collection issue for the new upload. It is a frontend normalization/casing bug in the public image view adapter.

## `/work` saved page config

Local DB: `backend/data/app.db`

Row inspected:

```json
{
  "id": 4,
  "title": "Work",
  "path": "/work",
  "template": "media",
  "published": 1,
  "updated_at": "2026-07-12 01:56:38.998908",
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

Confirmed `/work` source contract:

- `source.mode = "all"`
- `source.media_role = "media_image"`
- `source.collection = ""`
- display layout variant is `grid`
- display settings are not filtering rows; they only control metadata visibility after rows become items

## Exact `/work` query contract

Public template:

File: `frontend/src/features/pages/templates/media/public/template.astro`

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

const items = toImageMediaViewItems(media);
```

Given the saved `/work` config, `collection` resolves to `undefined` because `source.mode` is `all` and `source.collection` is empty.

Effective frontend request:

```txt
GET /public/v1/media?limit=24&media_role=media_image&sort=sort_order
```

Backend endpoint:

File: `backend/app/api/endpoints/public/media.py`

`GET /public/v1/media` accepts:

- `limit`, default `24`
- `offset`, default `0`
- `media_role`, optional
- `collection`, optional
- `category`, optional
- `featured`, optional
- `sort`, default `sort_order`

It passes those values directly to `list_public_media_db()`.

Backend query:

File: `backend/app/services/media/queries.py`

Base public filters:

```py
filters = [
    Media.is_deleted.is_(False),
    Media.status == "published",
]
```

Conditional filters:

```py
if media_role:
    filters.append(Media.media_role == str(media_role).strip().lower())

if collection:
    filters.append(Media.collection == str(collection).strip().lower())

if category:
    filters.append(Media.category == str(category).strip().lower())

if featured is not None:
    filters.append(Media.is_featured.is_(bool(featured)))
```

Sort behavior:

```py
if normalized_sort == "newest":
    order_by = (Media.id.desc(),)
elif normalized_sort == "title":
    order_by = (Media.title.asc(), Media.id.desc())
else:
    order_by = (Media.sort_order.asc(), Media.id.desc())
```

Effective SQL shape for `/work`:

```sql
select *
from media
where is_deleted = 0
  and status = 'published'
  and media_role = 'media_image'
order by sort_order asc, id desc
limit 24 offset 0;
```

No additional hidden query conditions were found beyond `is_deleted`, `status`, optional `media_role`, optional `collection`, optional `category`, optional `featured`, sort, limit, and offset.

## Newly uploaded row metadata

Latest media row inspected:

```json
{
  "id": 37,
  "file_key": "embers-in-the-wind-8b04419e418b4c52ade21d454c094cda",
  "title": "Embers in the Wind",
  "media_role": "media_image",
  "status": "published",
  "is_deleted": 0,
  "collection": "general",
  "category": "botanicals",
  "file_path": "/media/images/library/webp/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp",
  "thumb_path": "/media/images/library/thumbs/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp",
  "sort_order": 0,
  "created_at": "2026-07-13 13:40:17.598479",
  "updated_at": "2026-07-13 13:40:49.824390"
}
```

File existence was checked:

```txt
/media/images/library/webp/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp
-> backend/data/media/images/library/webp/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp
exists: true
size: 78150

/media/images/library/thumbs/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp
-> backend/data/media/images/library/thumbs/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp
exists: true
size: 20226
```

This row matches the `/work` query contract.

## Public query simulation

Simulated locally against `backend/data/app.db`:

```sql
select id,file_key,title,media_role,status,is_deleted,collection,category,file_path,thumb_path,sort_order,created_at,updated_at
from media
where is_deleted=0 and status='published' and media_role='media_image'
order by sort_order asc, id desc
limit 24;
```

Returned 4 rows. First row was the new upload:

```json
{
  "id": 37,
  "file_key": "embers-in-the-wind-8b04419e418b4c52ade21d454c094cda",
  "title": "Embers in the Wind",
  "media_role": "media_image",
  "status": "published",
  "is_deleted": 0,
  "collection": "general",
  "category": "botanicals",
  "file_path": "/media/images/library/webp/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp",
  "thumb_path": "/media/images/library/thumbs/embers-in-the-wind-8b04419e418b4c52ade21d454c094cda.webp",
  "sort_order": 0
}
```

Other matching rows included:

```json
{
  "id": 20,
  "file_key": "winds-of-change9x24-580-dc8757d4703e4719a0fb8e68f25e1063",
  "title": "Winds of Change",
  "media_role": "media_image",
  "status": "published",
  "is_deleted": 0,
  "collection": "general",
  "category": "botanicals",
  "file_path": "/media/images/content/webp/winds-of-change9x24-580-dc8757d4703e4719a0fb8e68f25e1063.webp",
  "thumb_path": "/media/images/content/thumbs/winds-of-change9x24-580-dc8757d4703e4719a0fb8e68f25e1063.webp",
  "sort_order": 0
}
```

Rows ids 4 and 3 also matched as `media_image`, `published`, `is_deleted = 0`.

## Comparison: should-show row vs existing matching row

### New row that should show

`id=37`, `Embers in the Wind`:

- role: `media_image`
- status: `published`
- deleted: `0`
- collection: `general`
- category: `botanicals`
- sort_order: `0`
- file path: `/media/images/library/webp/...`
- thumb path: `/media/images/library/thumbs/...`
- query result position: first among `/work` rows due `sort_order asc, id desc`

### Existing matching row

`id=20`, `Winds of Change`:

- role: `media_image`
- status: `published`
- deleted: `0`
- collection: `general`
- category: `botanicals`
- sort_order: `0`
- file path: `/media/images/content/webp/...`
- thumb path: `/media/images/content/thumbs/...`
- query result position: second among `/work` rows

Both rows satisfy the backend query. The new row has the cleaner expected library path; the older row still matches because the public query is DB-role based, not folder based.

## Post-query frontend adapter bug

The public Media template does not pass raw API media directly to the grid. It runs:

```ts
const items = toImageMediaViewItems(media);
```

File: `frontend/src/features/media/images/core/normalize.ts`

Current code:

```ts
function isImageMedia(item: MediaItem | null | undefined): item is MediaItem {
  return Boolean(item && item.Media_type === 'image');
}

export function toImageMediaViewItem(item: MediaItem): ImageMediaViewItem | null {
  if (!isImageMedia(item)) return null;
  // ...
}

export function toImageMediaViewItems(items: MediaItem[]): ImageMediaViewItem[] {
  return (Array.isArray(items) ? items : [])
    .map((item) => toImageMediaViewItem(item))
    .filter((item): item is ImageMediaViewItem => Boolean(item));
}
```

But `MediaItem` is typed as:

File: `frontend/src/features/media/core/types.ts`

```ts
export type MediaItem = {
  id: string | null;
  file_key: string;
  media_type: string;
  media_role: string;
  // ...
};
```

And normalized as:

File: `frontend/src/features/media/core/normalize.ts`

```ts
media_type: asString(data.media_type) || 'image',
```

So `item.Media_type` is never populated. The image adapter rejects every valid media item. This explains why a correctly returned `media_image` row can still fail to appear on the Media page.

Adjacent suspicious type:

File: `frontend/src/features/media/images/core/types.ts`

```ts
export type ImageMediaSourceItem = MediaItem & { Media_type: 'image' | string };
```

This appears to encode the same incorrect capitalized field name.

## Cause classification

### Wrong role

No, not for the new upload.

The new row has `media_role = media_image`, matching `/work`.

### Wrong status

No.

The new row has `status = published`.

### Unexpected collection filter

No.

The page has `source.mode = all` and `source.collection = ""`, so `template.astro` sends no collection filter.

### Public query bug

Unlikely in the backend query.

The backend query returns the new row under the exact `/work` contract.

### Sort/filter issue

No.

The new row has `sort_order = 0`, like other rows, and the default tie-breaker is `id desc`; it should appear first.

### Stale saved page config

No.

The saved `/work` page config still queries `media_image`, which is now correct for the new row.

### Normalization bug

Yes, likely root cause.

The frontend image adapter checks `Media_type` instead of `media_type`, so valid media rows are filtered out after the public query returns them.

## Smallest safe fix

Narrow fix:

1. In `frontend/src/features/media/images/core/normalize.ts`, change the type guard from capitalized `Media_type` to canonical `media_type`:

```ts
function isImageMedia(item: MediaItem | null | undefined): item is MediaItem {
  return Boolean(item && item.media_type === 'image');
}
```

2. In `frontend/src/features/media/images/core/types.ts`, remove or correct the stale `ImageMediaSourceItem` capitalized field type if it is unused or misleading:

```ts
export type ImageMediaSourceItem = MediaItem & { media_type: 'image' | string };
```

or delete it if no callers use it.

Do not change:

- Media Manager default-role behavior
- Media page public query behavior
- backend role/status filters
- storage path routing
- collection/category semantics

## Verification performed

```bash
cd /opt/fabermax/repos/cms && git diff --check
```

Result: passed with exit code 0.
