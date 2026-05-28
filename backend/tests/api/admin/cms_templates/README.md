# CMS Templates API Tests

## Purpose

This read-only domain proves the admin page-template catalog can be listed and
that a real template can be fetched by value.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_get_list_page_templates.py` | `GET /api/admin/v1/page-templates` | `admin.page_templates` / `list` |
| `01_get_page_template.py` | `GET /api/admin/v1/page-templates/{value}` | `admin.page_templates` / `get` |

## Response Shape

List responses return `data.items` and `meta.count`.

Get responses return `data.template`.

Each template includes `value`, `label`, `description`, and
`structured_fields`.

## State And Side Effects

This flow is read-only. It does not create a state file or mutate the test DB.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.cms_templates.cms_templates_flow
```
