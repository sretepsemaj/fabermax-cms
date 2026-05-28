# Admin Auth API Tests

## Purpose

This domain proves the admin session contract: login creates an authenticated
cookie, `/me` reads that cookie, logout invalidates it, and unauthorized calls
return the standard API error envelope.

## Endpoints Covered

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_post_login.py` | `POST /api/admin/v1/auth/login` | `admin.auth` / `login` |
| `01_get_me.py` | `GET /api/admin/v1/auth/me` | `admin.auth` / `get` |
| `02_post_logout.py` | `POST /api/admin/v1/auth/logout` | `admin.auth` / `logout` |
| `03_get_me_after_logout.py` | `GET /api/admin/v1/auth/me` | `admin.auth` / `get` error |
| `04_post_bad_login.py` | `POST /api/admin/v1/auth/login` | `admin.auth` / `login` error |

## Response Shape

Login and `/me` return `data.user` with `id`, `username`, `is_active`, and
`last_login_at`.

Logout returns `data.logged_out = true`.

Unauthenticated `/me` and bad login return `ADMIN_AUTH_UNAUTHORIZED`.

## State

`00_post_login.py` writes `.admin_auth_state.json` with the session cookie needed
by the following steps. `03_get_me_after_logout.py` removes that state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.admin_auth.admin_auth_flow
```

Run `00_post_login.py` first if testing individual steps by hand.
