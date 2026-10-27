#!/usr/bin/env bash
# Daily backup of the live CMS, run as the fabermax user by
# fabermax-cms-backup.timer, or by hand before a deploy (ops/deploy.sh).
# Keeps 14 days in /var/backups/fabermax-cms: the database, and the data
# folder (media and deploy keys; export builds are left out, they are made
# again from the database).
set -euo pipefail
umask 077

dest=/var/backups/fabermax-cms
keep_days=14
stamp=$(date -u +%Y%m%dT%H%M%SZ)
database=${DATABASE_URL##*/}

pg_dump --format=custom --file="$dest/db-$stamp.dump" "$database"
tar --create --gzip --file="$dest/data-$stamp.tar.gz" \
    --directory=/srv/fabermax-cms --exclude='data/exports' data secrets

find "$dest" -maxdepth 1 -type f \( -name 'db-*.dump' -o -name 'data-*.tar.gz' \) -mtime +"$keep_days" -delete
echo "Backed up $database and the data folder as $stamp"
