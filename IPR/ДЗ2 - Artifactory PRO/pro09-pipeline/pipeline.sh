#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="${1:?Usage: pipeline.sh VERSION}"
bash "$ROOT/pro02-publish/publish.sh" "$VERSION"
bash "$ROOT/pro03-deploy/deploy.sh"
DEPLOYED="$(tr -d '\r\n' < "$ROOT/deploy/VERSION")"
if [[ "$VERSION" != "$DEPLOYED" ]]; then
  echo "Ошибка: ожидалась $VERSION, развернута $DEPLOYED" >&2
  exit 1
fi
echo "В продуктиве версия $VERSION"
