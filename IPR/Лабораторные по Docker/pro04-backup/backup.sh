#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p backups
file="backups/mydb-$(date -u +%Y%m%dT%H%M%SZ).dump"
docker exec "${DB_CONTAINER:-hse-pro03-db-1}" pg_dump -U postgres -d mydb -Fc > "$file.tmp"
mv "$file.tmp" "$file"
printf '%s\n' "$file"
