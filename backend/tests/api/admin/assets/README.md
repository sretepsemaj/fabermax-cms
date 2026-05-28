# Assets API Tests

## Purpose

This domain proves the image asset lifecycle: upload a fixture image, verify
admin reads, publish and feature it, verify public visibility, then delete the
asset and generated media files.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_post_upload_image.py` | `POST /api/admin/v1/assets/upload` | `admin.assets` / `create` |
| `01_get_list_images.py` | `GET /api/admin/v1/assets` | `admin.assets` / `list` |
| `02_get_image.py` | `GET /api/admin/v1/assets/{file_key}` | `admin.assets` / `get` |
| `03_post_update_image.py` | `POST /api/admin/v1/assets/{file_key}/save` | `admin.assets` / `update` |
| `assets_public_flow.py` | `GET /api/public/v1/assets` | `public.assets` / `list` |
| `assets_public_flow.py` | `GET /api/public/v1/assets/featured` | `public.assets` / `list` |
| `04_delete_image.py` | `DELETE /api/admin/v1/assets/{file_key}` | `admin.assets` / `delete` |

## Response Shape

Admin create/get/update responses return `data.asset`. Admin and public list
responses return `data.items` and `meta.count`.

The asset contract includes `file_key`, media paths, status, featured state,
collection/category, tags/materials, and deleted state.

## State And Fixtures

`00_post_upload_image.py` uploads
`backend/tests/fixtures/assets/images/test_image.png` and writes
`.assets_state.json` with the generated `file_key` and media paths.

`04_delete_image.py` removes the state file after it verifies that the DB row is
soft-deleted and the generated webp/thumb files return `404`.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.assets.assets_flow
```

Run the upload step first if testing individual steps by hand.
