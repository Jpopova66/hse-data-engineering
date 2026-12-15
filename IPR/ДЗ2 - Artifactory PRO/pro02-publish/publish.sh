#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../scripts/common.sh"
VERSION="${1:?Usage: publish.sh VERSION}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Неверная версия" >&2; exit 1; }
SRC="$ROOT/pro02-publish/myapp"
[[ -f "$SRC/main.py" && -f "$SRC/VERSION" ]] || { echo "Нет исходников myapp" >&2; exit 1; }
SOURCE_VERSION="$(tr -d '\r\n' < "$SRC/VERSION")"
[[ "$SOURCE_VERSION" == "$VERSION" ]] || { echo "Нет подготовленного релиза $VERSION: myapp/VERSION=$SOURCE_VERSION" >&2; exit 1; }
mkdir -p "$ROOT/build"
FILE="$ROOT/build/myapp-$VERSION.tar.gz"
tar -czf "$FILE" -C "$SRC" .
SUM="$(sha256sum "$FILE" | cut -d' ' -f1)"
TMP="$(mktemp -d)"
trap 'rm -rf -- "$TMP"' EXIT
CODE="$(curl --silent --show-error --user "$ART_USER:$ART_PASSWORD" \
  -H "X-Checksum-Sha256: $SUM" -T "$FILE" -o "$TMP/response.json" -w '%{http_code}' \
  "$ART_URL/$REPO/myapp/$VERSION/myapp-$VERSION.tar.gz")" || { echo "Ошибка соединения" >&2; exit 1; }
if [[ "$CODE" != 201 ]]; then
  cat "$TMP/response.json" >&2
  echo "Публикация не удалась: HTTP $CODE" >&2
  exit 1
fi
api -o "$TMP/download.tar.gz" "$ART_URL/$REPO/myapp/$VERSION/myapp-$VERSION.tar.gz"
DOWNLOADED_SUM="$(sha256sum "$TMP/download.tar.gz" | cut -d' ' -f1)"
[[ "$SUM" == "$DOWNLOADED_SUM" ]] || { echo "SHA-256 не совпадает" >&2; exit 1; }
echo "Опубликовано $VERSION: HTTP $CODE"
echo "SHA-256 upload=$SUM download=$DOWNLOADED_SUM"
