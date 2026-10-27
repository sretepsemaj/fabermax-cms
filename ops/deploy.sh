#!/usr/bin/env bash
# Deploy a commit of this repository to the live CMS. Run as aaron; it uses
# sudo for the fabermax user and the services. aaron cannot look inside
# /srv/fabermax-cms, so every look in there runs as fabermax too.
#
#   ops/deploy.sh [git-ref]      # default: HEAD
#
# Each deploy is a new release folder; `current` points at the live one, so
# a bad release is undone by pointing it back (see ops/README.md). Steps:
# build the release, back up, migrate, switch, restart, check, prune.
set -euo pipefail
cd "$(dirname "$0")/.."

ref=${1:-HEAD}
root=/srv/fabermax-cms
node_bin=/usr/local/lib/nodejs/current/bin
# Its own home, so npm and pip keep their caches there.
as_app() { sudo -u fabermax env HOME="$root" PATH="$node_bin:/usr/bin:/bin" "$@"; }

# main is merged on GitHub, then deployed from this copy. A copy that is behind
# GitHub (no `git pull` yet) or ahead of it (commits not pushed) would ship the
# wrong code, so a branch that GitHub also has must match it first.
if [ "$ref" != HEAD ] && git show-ref --verify --quiet "refs/remotes/origin/$ref"; then
    git fetch --quiet origin "$ref"
    if [ "$(git rev-parse "$ref")" != "$(git rev-parse "origin/$ref")" ]; then
        echo "This copy of $ref is not the same as GitHub's. Run 'git pull' (and push any local commits), then deploy again." >&2
        exit 1
    fi
fi

commit=$(git rev-parse --short "$ref")
release="$root/releases/$(date -u +%Y%m%dT%H%M%SZ)-$commit"
echo "Deploying $commit to $release"

# 1. The release: the code at that commit, its Python and Node packages, and
#    the frontend built for the live addresses (Astro builds them in).
as_app mkdir -p "$release"
git archive "$ref" | as_app tar --extract --directory="$release"
as_app python3 -m venv "$release/.venv"
as_app "$release/.venv/bin/pip" install --quiet -r "$release/backend/app/requirements.txt"
as_app npm ci --prefix "$release/frontend" --no-audit --no-fund --silent
as_app sh -c "cd '$release/frontend' && ASTRO_TELEMETRY_DISABLED=1 ASTRO_ALLOWED_HOSTS=cms.fabermax.com,.cms.fabermax.com npx astro build"

# 2. A backup (from the second deploy on: the backup runs from the live
#    release), then the database to the new revision.
if as_app test -e "$root/current"; then
    sudo systemctl start fabermax-cms-backup.service
fi
sudo -u fabermax bash -c "set -a; . /etc/fabermax-cms/live.env; set +a; \
    '$release/.venv/bin/python' '$release/backend/app/utils/scripts/migrate.py' --apply"

# 3. Switch and restart.
previous=$(as_app readlink -f "$root/current" 2>/dev/null || true)
as_app ln -sfn "$release" "$root/current"
sudo systemctl restart fabermax-cms-backend.service fabermax-cms-frontend.service

# 4. Check both answer; on failure point back to the previous release.
healthy=false
for _ in $(seq 1 30); do
    if curl -fs --max-time 2 -o /dev/null http://127.0.0.1:4200/health \
        && curl -fs --max-time 2 -o /dev/null http://127.0.0.1:3200/admin/auth; then
        healthy=true
        break
    fi
    sleep 1
done
if [ "$healthy" != true ]; then
    echo "The new release did not answer within 30 seconds." >&2
    if [ -n "$previous" ]; then
        as_app ln -sfn "$previous" "$root/current"
        sudo systemctl restart fabermax-cms-backend.service fabermax-cms-frontend.service
        echo "Pointed back to $previous. The database stays migrated; see ops/README.md." >&2
    fi
    exit 1
fi

# 5. Keep the three newest releases, never the live one.
live=$(as_app readlink -f "$root/current")
as_app find "$root/releases" -mindepth 1 -maxdepth 1 -type d | sort | head -n -3 | while read -r old; do
    [ "$old" = "$live" ] || as_app rm -rf "$old"
done
echo "Live: $commit"
