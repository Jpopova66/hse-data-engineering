#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/build"
for VERSION in 1.0.0 1.0.1; do
  tar -czf "$ROOT/build/myapp-$VERSION.tar.gz" -C "$ROOT/app/v$VERSION" .
  tar -tzf "$ROOT/build/myapp-$VERSION.tar.gz"
done
