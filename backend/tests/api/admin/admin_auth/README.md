# Admin Auth API Tests

## Purpose

This domain proves the admin session contract: login creates an authenticated
cookie, `/me` reads that cookie, logout invalidates it, and unauthorized calls
return the standard API error envelope.

## Endpoints Covered

Legacy admin auth flow:

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `00_post_login.py` | `POST /api/admin/v1/auth/login` | `admin.auth` / `login` |
| `01_get_me.py` | `GET /api/admin/v1/auth/me` | `admin.auth` / `get` |
| `02_post_logout.py` | `POST /api/admin/v1/auth/logout` | `admin.auth` / `logout` |
| `03_get_me_after_logout.py` | `GET /api/admin/v1/auth/me` | `admin.auth` / `get` error |
| `04_post_bad_login.py` | `POST /api/admin/v1/auth/login` | `admin.auth` / `login` error |

Invite signup flow:

| Script | Endpoint | Expected resource/action |
| --- | --- | --- |
| `05_post_signup.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` |
| `06_get_me_after_signup.py` | `GET /api/admin/v1/auth/me`; `POST /api/admin/v1/auth/login` | `admin.auth` / `get`, `login` |
| `07_post_signup_bad_invite.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` error |
| `08_post_signup_duplicate_account.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` error |
| `09_post_signup_weak_password.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` error |
| `10_post_signup_email_mismatch.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` error |
| `11_post_signup_accepted_invite_reuse.py` | `POST /api/admin/v1/auth/signup` | `admin.auth` / `signup` error |

## Response Shape

Legacy login and `/me` return `data.user` with `id`, `username`, `is_active`,
and `last_login_at`. Signup-created users return those keys plus `email`.

Logout returns `data.logged_out = true`.

Unauthenticated `/me` and bad login return `ADMIN_AUTH_UNAUTHORIZED`.

## State

`00_post_login.py` writes `.admin_auth_state.json` with the session cookie needed
by the following steps. `03_get_me_after_logout.py` removes that state file.

## Run

From `backend/`:

```bash
python3 -m tests.api.admin.admin_auth.admin_auth_flow
python3 -m tests.api.admin.admin_auth.admin_signup_flow
```

Run `00_post_login.py` first if testing legacy auth steps individually by hand.
Run `05_post_signup.py` first if testing signup steps individually by hand.
