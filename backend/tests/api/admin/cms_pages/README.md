# CMS Pages API Tests

## Purpose

This domain proves the CMS page lifecycle: create pages through the admin API,
read them back, update visibility, verify public filtering, then delete the
created pages.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_post_create_pages.py` | `POST /api/admin/v1/pages` | `admin.pages` / `create` |
| `01_get_list_pages.py` | `GET /api/admin/v1/pages` | `admin.pages` / `list` |
| `02_get_page.py` | `GET /api/admin/v1/pages/{id}` | `admin.pages` / `get` |
| `03_patch_update_page.py` | `PATCH /api/admin/v1/pages/{id}` | `admin.pages` / `update` |
| `cms_pages_public_flow.py` | `GET /api/public/v1/pages` and page lookups | `public.pages` |
| `04_delete_pages.py` | `DELETE /api/admin/v1/pages/{id}` | `admin.pages` / `delete` |

## Response Shape

Admin create/get/update responses return `data.page`. Admin and public list
responses return `data.items` and `meta.count`.

The page contract checks IDs, title/path/template, publish/nav flags, SEO
fields, content object, and timestamps.

## State And Side Effects

`00_post_create_pages.py` creates one published page and one second page used for
visibility updates. It writes `.cms_pages_state.json` with their IDs and paths.

`03_patch_update_page.py` makes the second page unpublished so public tests can
verify that unpublished pages stay hidden.

`04_delete_pages.py` deletes the created pages and removes the state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.cms_pages.cms_pages_flow
```

Run the create step first if testing individual steps by hand.
