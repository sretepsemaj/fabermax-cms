# Site Config API Tests

## Purpose

This singleton domain proves the admin site config can be read, updated,
reflected through the public API, and restored to its original values.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_get_site_config.py` | `GET /api/admin/v2/site-config` | `admin.site_config` / `get` |
| `01_post_update_site_config.py` | `PUT /api/admin/v2/site-config` | `admin.site_config` / `update` |
| `02_get_site_config_after_update.py` | `GET /api/admin/v2/site-config` | `admin.site_config` / `get` |
| `site_config_public_flow.py` | `GET /api/public/v2/site-config` | `public.site_config` / `get` |
| `03_restore_site_config.py` | `PUT /api/admin/v2/site-config` | `admin.site_config` / `update` |

## Response Shape

Site config responses return the grouped site config object directly in `data`.

The contract checks `identity`, `brand`, `theme`, `seo_defaults`, and `updated_at`.

## State And Side Effects

`00_get_site_config.py` writes `.site_config_state.json` with the original
singleton value. The update step writes the expected updated value. The restore
step reapplies the original value and removes the state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.site_config.site_config_flow
```

Run the full flow when possible so the singleton is restored.
