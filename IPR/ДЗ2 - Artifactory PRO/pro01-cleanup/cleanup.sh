#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../scripts/common.sh"
KEEP=2
VERSIONS="$(versions)"
TOTAL="$(printf '%s\n' "$VERSIONS" | sed '/^$/d' | wc -l)"
echo "До очистки:"
printf '%s\n' "$VERSIONS"
if (( TOTAL > KEEP )); then
  while IFS= read -r VERSION; do
    echo "Удаляю $VERSION"
    api -X DELETE "$ART_URL/$REPO/myapp/$VERSION/" >/dev/null
  done < <(printf '%s\n' "$VERSIONS" | head -n "$((TOTAL-KEEP))")
fi
echo "После очистки:"
versions
