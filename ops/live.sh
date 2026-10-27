#!/usr/bin/env bash
# Run one of the backend's scripts against the live installation, as the
# fabermax user with the live settings. From the repository root:
#
#   ops/live.sh admin_access.py create-site "Some Site"
#   ops/live.sh create_admin_invite.py --email someone@example.com --site-name "Their Business"
#   ops/live.sh migrate.py
#
# Passwords still come from ADMIN_NEW_PASSWORD or are generated, never typed
# as arguments.
set -euo pipefail
script=$1
shift
current=/srv/fabermax-cms/current
exec sudo --preserve-env=ADMIN_NEW_PASSWORD -u fabermax bash -c \
    'set -a; . /etc/fabermax-cms/live.env; set +a; exec "$0" "$@"' \
    "$current/.venv/bin/python" "$current/backend/app/utils/scripts/$script" "$@"
