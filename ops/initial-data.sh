#!/usr/bin/env bash
# One time, before the first start: copy the development data into the live
# installation. Run as aaron from the repository root, with the development
# backend stopped so nothing changes during the copy.
#
#   ops/initial-data.sh
#
# Copies the fabermax_cms database into the empty fabermax_cms_live, the
# media folder and the sites' deploy keys. The development copies stay as
# they are. Refuses when the live database already has data.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077

source_db=fabermax_cms
live_db=fabermax_cms_live
live=/srv/fabermax-cms

if sudo -u fabermax psql -d "$live_db" -Atc "select to_regclass('public.sites')" | grep -q sites; then
    echo "$live_db already has tables; nothing was copied." >&2
    exit 1
fi

dump=$(mktemp --suffix=.dump)
trap 'rm -f "$dump"' EXIT
pg_dump --format=custom --no-owner --no-privileges --file="$dump" "$source_db"
chmod 644 "$dump"
sudo -u fabermax pg_restore --no-owner --no-privileges --exit-on-error --dbname="$live_db" "$dump"

sudo rsync -a --chown=fabermax:fabermax backend/data/media/ "$live/data/media/"
sudo rsync -a --chown=fabermax:fabermax --chmod=D700,F600 /opt/fabermax/secrets/ssh/sites/ "$live/secrets/ssh/sites/"

for table in sites cms_pages media admin_users site_memberships; do
    dev=$(psql -d "$source_db" -Atc "select count(*) from $table")
    copied=$(sudo -u fabermax psql -d "$live_db" -Atc "select count(*) from $table")
    echo "$table: $dev in development, $copied live"
    [ "$dev" = "$copied" ] || { echo "Counts differ for $table" >&2; exit 1; }
done
echo "Copied. Sessions from development no longer work live, so everyone logs in again."
