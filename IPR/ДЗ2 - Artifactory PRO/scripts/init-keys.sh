#!/usr/bin/env bash
set -euo pipefail
# Only for the new hse-artifactory-pro lab volume. Existing nonempty keys are preserved.
docker compose -p hse-artifactory-pro exec -T -u 0 artifactory sh -c '
  umask 077
  DIR=/var/opt/jfrog/artifactory/etc/security
  mkdir -p "$DIR"
  test -s "$DIR/master.key" || openssl rand -hex 32 > "$DIR/master.key"
  test -s "$DIR/join.key" || openssl rand -hex 32 > "$DIR/join.key"
  chown artifactory:artifactory "$DIR/master.key" "$DIR/join.key"
'
