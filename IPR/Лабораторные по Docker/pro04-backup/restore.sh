#!/bin/sh
set -eu
test "$#" -eq 1 || { echo "Usage: $0 backup.dump" >&2; exit 2; }
test -s "$1"
docker exec -i "${DB_CONTAINER:-hse-pro03-db-1}" pg_restore -U postgres -d mydb --clean --if-exists --exit-on-error < "$1"
