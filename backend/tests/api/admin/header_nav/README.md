# Header Nav API Tests

## Purpose

This singleton domain proves the admin header navigation settings can be read,
updated, reflected through the public API, and restored to their original values.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_get_header_nav.py` | `GET /api/admin/v1/header-nav` | `admin.header_nav` / `get` |
| `01_put_update_header_nav.py` | `PUT /api/admin/v1/header-nav` | `admin.header_nav` / `update` |
| `02_get_header_nav_after_update.py` | `GET /api/admin/v1/header-nav` | `admin.header_nav` / `get` |
| `header_nav_public_flow.py` | `GET /api/public/v1/header-nav` | `public.header_nav` / `get` |
| `03_restore_header_nav.py` | `PUT /api/admin/v1/header-nav` | `admin.header_nav` / `update` |

## Response Shape

Header navigation responses return the header nav object directly in `data`.

The contract checks layout, sticky behavior, sizing, font settings, colors,
spacing, border settings, text direction, and `updated_at`.

## State And Side Effects

`00_get_header_nav.py` writes `.header_nav_state.json` with the original
singleton value. The update step writes the expected updated value. The restore
step reapplies the original value and removes the state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.header_nav.header_nav_flow
```

Run the full flow when possible so the singleton is restored.
