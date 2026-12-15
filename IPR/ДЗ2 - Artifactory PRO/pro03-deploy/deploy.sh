#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../scripts/common.sh"
VERSION="$(versions | tail -n 1)"
[[ -n "$VERSION" ]] || { echo "Нет версий для деплоя" >&2; exit 1; }
TMP="$(mktemp -d)"
trap 'rm -rf -- "$TMP"' EXIT
api -o "$TMP/artifact.tar.gz" "$ART_URL/$REPO/myapp/$VERSION/myapp-$VERSION.tar.gz"
SUM="$(api "$ART_URL/api/storage/$REPO/myapp/$VERSION/myapp-$VERSION.tar.gz" | python3 -c 'import json,sys; print(json.load(sys.stdin)["checksums"]["sha256"])')"
ACTUAL="$(sha256sum "$TMP/artifact.tar.gz" | cut -d' ' -f1)"
[[ "$SUM" == "$ACTUAL" ]] || { echo "SHA-256 не совпадает" >&2; exit 1; }
mkdir -p "$ROOT/deploy"
tar -xzf "$TMP/artifact.tar.gz" -C "$ROOT/deploy"
DEPLOYED="$(tr -d '\r\n' < "$ROOT/deploy/VERSION")"
[[ "$DEPLOYED" == "$VERSION" ]] || { echo "VERSION в архиве не совпадает" >&2; exit 1; }
echo "Развернута версия $VERSION"
cat "$ROOT/deploy/VERSION"
python3 "$ROOT/deploy/main.py"
