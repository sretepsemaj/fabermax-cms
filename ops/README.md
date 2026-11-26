---
kind: reference
domain: none
status: current
---

# Running the live CMS

The live CMS runs on this VPS next to the development copy, apart from it:

| | Development | Live |
| --- | --- | --- |
| Code | `/opt/fabermax/repos/fabermax-cms` | `/srv/fabermax-cms/current`, a release folder |
| Runs as | `aaron`, in terminals | system user `fabermax` (no login, no sudo), as services |
| Database | `fabermax_cms` | `fabermax_cms_live`, socket only, no password |
| Data | `backend/data` | `/srv/fabermax-cms/data` |
| Settings | `.env.local`, `.env.keys` | `/etc/fabermax-cms/live.env` (root:fabermax, 640) |
| Ports | 3000 / 4000 | 3200 / 4200, behind Caddy on 80 / 443 |
| Migrations | on start | only in `ops/deploy.sh`, after a backup |
| Default site | the first one (Wendy's) | `fabermax`, at `cms.fabermax.com` |

Caddy (`ops/Caddyfile`) serves `cms.fabermax.com` and `*.cms.fabermax.com`
and gets an HTTPS certificate per address on first visit, after asking the
backend that the address belongs to a site. Backups run daily at 03:30 UTC
into `/var/backups/fabermax-cms`, kept 14 days.
The home Pi copies the whole VPS every night, these backups included
(see the `fabermax-vps-backups` repo).

## First installation

Run from `/opt/fabermax/repos/fabermax-cms` as `aaron`. Each step can be checked
before the next.

1. **DNS** in Hostinger hPanel, for `fabermax.com`, add two A records:
   `cms` → `2.25.73.223` and `*.cms` → `2.25.73.223`. Check after a few
   minutes: `getent hosts cms.fabermax.com x.cms.fabermax.com` shows the
   address twice. If hPanel has a VPS firewall switched on, allow ports 80
   and 443 there too.

2. **Caddy, and Node for the services** (the same Node as development,
   copied out of the home folder the services cannot read):
   ```
   sudo apt install -y caddy rsync python3.12-venv
   sudo mkdir -p /usr/local/lib/nodejs
   sudo cp -a ~/.nvm/versions/node/v22.23.1 /usr/local/lib/nodejs/
   sudo chown -R root:root /usr/local/lib/nodejs/v22.23.1
   sudo ln -sfn /usr/local/lib/nodejs/v22.23.1 /usr/local/lib/nodejs/current
   ```

3. **The fabermax user and its folders:**
   ```
   sudo adduser --system --group --home /srv/fabermax-cms --shell /usr/sbin/nologin fabermax
   sudo install -d -o fabermax -g fabermax -m 750 /srv/fabermax-cms /srv/fabermax-cms/releases /srv/fabermax-cms/data /srv/fabermax-cms/logs
   sudo install -d -o fabermax -g fabermax -m 700 /srv/fabermax-cms/secrets /srv/fabermax-cms/secrets/ssh /var/backups/fabermax-cms
   ```

4. **Its database:**
   ```
   sudo -u postgres createuser fabermax
   sudo -u postgres createdb --owner fabermax fabermax_cms_live
   ```

5. **Settings**, with a new random pepper written in without being shown:
   ```
   sudo install -d -o root -g fabermax -m 750 /etc/fabermax-cms
   sudo install -o root -g fabermax -m 640 ops/live.env.example /etc/fabermax-cms/live.env
   sudo sed -i "s/^ADMIN_SESSION_PEPPER=$/ADMIN_SESSION_PEPPER=$(openssl rand -hex 32)/" /etc/fabermax-cms/live.env
   sudo nano /etc/fabermax-cms/live.env    # only if Orion should run live: OPENAI_API_KEY and ORION_*
   ```

6. **The services** (not started yet):
   ```
   sudo cp ops/systemd/fabermax-cms-* /etc/systemd/system/
   sudo systemctl daemon-reload
   ```

7. **The data**: stop the development backend (Ctrl+C), then
   ```
   ops/initial-data.sh
   ```
   It copies the development database, media and deploy keys and compares
   the counts. Development keeps its own copies.

8. **The first release**, then switch everything on:
   ```
   ops/deploy.sh
   sudo systemctl enable --now fabermax-cms-backend fabermax-cms-frontend fabermax-cms-backup.timer
   ```

9. **Caddy:**
   ```
   sudo cp ops/Caddyfile /etc/caddy/Caddyfile
   sudo systemctl reload caddy
   ```

10. **Firewall**, SSH first so the connection stays open:
    ```
    sudo ufw allow OpenSSH
    sudo ufw allow 80,443/tcp
    sudo ufw enable
    sudo ufw status
    ```

11. **Check** in the browser: `https://cms.fabermax.com/login`, then log in
    and open Wendy's site. The first visit of each address takes a few
    seconds while its certificate is issued.

12. **Hostinger snapshots**: switch on the VPS's automatic backups in hPanel.

## Every day

- **Deploy** a commit: `git pull`, then `ops/deploy.sh main`. It
  builds a new release, backs up, migrates, switches and checks; when the
  new release does not answer it points back to the previous one. It
  refuses to start while this copy of `main` differs from GitHub's.
- **Accounts, sites, invites** on the live database:
  `ops/live.sh admin_access.py ...`, `ops/live.sh create_admin_invite.py ...`.
  Invite links start with `https://cms.fabermax.com`.
- **Logs**: `journalctl -u fabermax-cms-backend -f` (and `-frontend`,
  `caddy`). Orion's log: `/srv/fabermax-cms/logs/runtime/orion/sites/<site id>/`.
- **Backup now**: `sudo systemctl start fabermax-cms-backup.service`.
- **FaberMax's own site** (pages, theme, settings) lives in
  `ops/sites/fabermax.json`. After a deploy, back up, check, then apply:
  `ops/live.sh apply_site_content.py fabermax --dry-run`, then without
  `--dry-run`. Pages not in the file are removed.

## Undoing

- **A release**: point `current` back and restart:
  ```
  ls /srv/fabermax-cms/releases
  sudo -u fabermax ln -sfn /srv/fabermax-cms/releases/<previous> /srv/fabermax-cms/current
  sudo systemctl restart fabermax-cms-backend fabermax-cms-frontend
  ```
  Migrations only add, so the previous release runs on the migrated
  database. If one ever removes something, restore the database too.
- **The database**, from the backup taken before a deploy:
  ```
  sudo systemctl stop fabermax-cms-backend
  sudo -u fabermax pg_restore --clean --if-exists --no-owner -d fabermax_cms_live /var/backups/fabermax-cms/db-<stamp>.dump
  sudo systemctl start fabermax-cms-backend
  ```
- **Media**: unpack `data-<stamp>.tar.gz` into `/srv/fabermax-cms` as fabermax.
