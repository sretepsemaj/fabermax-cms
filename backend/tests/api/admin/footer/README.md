# Footer API Tests

## Purpose

This singleton domain proves the admin footer settings can be read, updated,
reflected through the public API, and restored to their original values.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_get_footer.py` | `GET /api/admin/v1/footer` | `admin.footer` / `get` |
| `01_put_update_footer.py` | `PUT /api/admin/v1/footer` | `admin.footer` / `update` |
| `02_get_footer_after_update.py` | `GET /api/admin/v1/footer` | `admin.footer` / `get` |
| `footer_public_flow.py` | `GET /api/public/v1/footer` | `public.footer` / `get` |
| `03_restore_footer.py` | `PUT /api/admin/v1/footer` | `admin.footer` / `update` |

## Response Shape

Footer responses return the footer object directly in `data`.

The contract checks layout, color, visibility, border, direction, and
`content_json` fields including tagline, custom links, social links, and
copyright.

## State And Side Effects

`00_get_footer.py` writes `.footer_state.json` with the original singleton value.
The update step writes the expected updated value. The restore step reapplies the
original value and removes the state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.footer.footer_flow
```

Run the full flow when possible so the singleton is restored.
