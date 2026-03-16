# JoyceRobins Deployment Guide

This document is the working deployment guide for the JoyceRobins SiteBox2.0 project.

It is written for future me so I can safely:

- develop locally
- push code to GitHub
- pull updates on JRServer
- preserve the database and media
- recover from mistakes
- later move to public HTTPS hosting

---

## Project Summary

This site runs on **JRServer** (Raspberry Pi) using Docker Compose.

### Stack

- **Caddy** reverse proxy
- **Astro SSR** frontend
- **FastAPI** backend
- **SQLite** database
- **media storage** in Docker volume

### Public LAN URL

Primary LAN URL:

- `http://jrserver.local`

Other hostnames may work if configured on the device:

- `http://joycerobins.jrserver`

### Important

The site is **no longer meant to be used on `:3000`** for normal access.

Do **not** use:

- `http://jrserver.local:3000`

Use:

- `http://jrserver.local`

Caddy is now the public entrypoint on port 80.

---

# Architecture

## Public request flow

Browser → Caddy → frontend/backend

### Routing

- `/api/*` → backend
- `/media/*` → backend
- everything else → frontend

### Internal container ports

- frontend: `3000`
- backend: `4000`

These are internal Docker ports.

---

# Repo Location

## Local Mac

```bash
/Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins
```

## JRServer (Raspberry Pi)

```bash
/data/sites/joycerobins
```

---

# Local Development (Mac)

Start dev (hot reload):

```bash
docker compose -f docker-compose.dev.yml up --build
```

URLs:

- `http://localhost:3000`
- `http://aaronmac.local:3000` (LAN)
- `http://<your-mac-ip>:3000` (LAN)

Stop:

```bash
docker compose -f docker-compose.dev.yml down
```

---

# Server Deployment (JRServer / LAN)

## 1 LAN hostname setup (client devices)

For easy access without ports, the device must resolve the hostname to the server IP.

Example `/etc/hosts` entry:

```
10.0.0.253 joycerobins.jrserver
```

Primary URL (recommended):

- `http://joycerobins.jrserver`

Alternate URL:

- `http://jrserver.local`

## 2 Required env files (do NOT commit)

Create/update on the server:

- `.env.prod`
- `frontend/.env.prod`

Minimums to verify:

- `.env.prod`:
  - `DATABASE_URL=sqlite:////app/data/app.db`
  - `CORS_ORIGINS=http://joycerobins.jrserver,http://jrserver.local,http://10.0.0.253`
- `frontend/.env.prod`:
  - `PUBLIC_SITE_URL=http://joycerobins.jrserver`
  - `PUBLIC_API_BASE_URL=/api`

## 3 First-time start

From the repo root on JRServer:

```bash
docker compose up --build -d
```

Verify:

- Frontend: `http://joycerobins.jrserver`
- Backend health (through Caddy): `http://joycerobins.jrserver/health`

---

# Updates (safe routine)

## Pre-update backup (recommended)

The DB + media live in the Docker volume `backend_data` (mounted at `/app/data`).

Before pulling new code, make a backup folder and copy out `/app/data`.

```bash
mkdir -p backups
docker compose exec backend sh -lc 'ls -la /app/data'
docker compose exec backend sh -lc 'cp -a /app/data/. /tmp/app_data_backup'
docker cp joycerobins-backend:/tmp/app_data_backup ./backups/app_data_backup_$(date +%Y%m%d_%H%M%S)
```

## Update code + restart

```bash
git pull
docker compose up --build -d
```

---

# Rollback

If a deploy breaks the site:

- Roll back code: `git reset --hard <known-good-commit>`
- Restart: `docker compose up --build -d`

If you need to restore DB/media, copy your backup back into `/app/data` (volume) before restarting.