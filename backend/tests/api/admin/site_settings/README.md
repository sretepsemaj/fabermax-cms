# Site Settings API Tests

## Purpose

This singleton domain proves the admin site settings can be read, updated,
reflected through the public API, and restored to their original values.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_get_site_settings.py` | `GET /api/admin/v1/site` | `admin.site` / `get` |
| `01_post_update_site_settings.py` | `POST /api/admin/v1/site` | `admin.site` / `update` |
| `02_get_site_settings_after_update.py` | `GET /api/admin/v1/site` | `admin.site` / `get` |
| `site_settings_public_flow.py` | `GET /api/public/v1/site` | `public.site` / `get` |
| `03_restore_site_settings.py` | `POST /api/admin/v1/site` | `admin.site` / `update` |

## Response Shape

Site settings responses return the site object directly in `data`.

The contract checks `site_name`, logo/font fields, theme, default SEO fields,
and `updated_at`.

## State And Side Effects

`00_get_site_settings.py` writes `.site_settings_state.json` with the original
singleton value. The update step writes the expected updated value. The restore
step reapplies the original value and removes the state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.site_settings.site_settings_flow
```

Run the full flow when possible so the singleton is restored.
