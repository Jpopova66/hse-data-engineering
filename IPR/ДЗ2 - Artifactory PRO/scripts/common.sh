#!/usr/bin/env bash
set -euo pipefail
ART_URL="${ART_URL:-http://localhost:8081/artifactory}"
ART_URL="${ART_URL%/}"
ART_USER="${ART_USER:-admin}"
: "${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"
REPO="${ART_REPO:-myapp-local}"
[[ "$REPO" =~ ^[a-zA-Z0-9._-]+$ ]] || { echo "Invalid repository" >&2; exit 1; }
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
api() { curl --fail-with-body --silent --show-error --user "$ART_USER:$ART_PASSWORD" "$@"; }
versions() {
  api "$ART_URL/api/storage/$REPO/myapp/" |
    python3 -c 'import json,re,sys; print("\n".join(x["uri"].lstrip("/") for x in json.load(sys.stdin)["children"] if x.get("folder") and re.fullmatch(r"/[0-9]+\.[0-9]+\.[0-9]+",x["uri"])))' |
    sed '/^$/d' | sort -V
}
