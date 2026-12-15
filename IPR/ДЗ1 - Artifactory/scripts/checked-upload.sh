#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FILE="$ROOT/build/myapp-1.0.1.tar.gz"
[[ -f "$FILE" ]] || { echo "Run scripts/build.sh first" >&2; exit 1; }
MODE="${1:-good}"
case "$MODE" in
  good) SUM="$(sha256sum "$FILE" | cut -d' ' -f1)"; DEST="1.0.1-checked" ;;
  bad) SUM="0000"; DEST="1.0.1-checked-bad" ;;
  *) echo "Usage: $0 [good|bad]" >&2; exit 2 ;;
esac
# A separate -bad destination avoids confusing a previous accepted upload
# with the rejected request. HTTP 409 is expected in bad mode.
curl --fail-with-body --silent --show-error --user "${ART_USER:-admin}" \
  -H "X-Checksum-Sha256: $SUM" -T "$FILE" \
  -w '\nHTTP: %{http_code}\n' \
  "${ART_URL:-http://localhost:8081/artifactory}/myapp-local/myapp/$DEST/myapp-1.0.1.tar.gz"
