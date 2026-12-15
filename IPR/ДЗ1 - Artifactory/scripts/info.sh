#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent --show-error --user "${ART_USER:-admin}" \
  "${ART_URL:-http://localhost:8081/artifactory}/api/storage/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz" \
  | grep '"sha256"' | cut -d'"' -f4 | sort -u
