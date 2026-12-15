#!/usr/bin/env bash
set -euo pipefail
VERSION="${1:-1.0.0}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FILE="$ROOT/build/myapp-$VERSION.tar.gz"
[[ -f "$FILE" ]] || { echo "Run scripts/build.sh first" >&2; exit 1; }
# curl prompts for the password; no credentials are stored in the repository.
curl --fail-with-body --silent --show-error --user "${ART_USER:-admin}" \
  -T "$FILE" "${ART_URL:-http://localhost:8081/artifactory}/myapp-local/myapp/$VERSION/myapp-$VERSION.tar.gz"
