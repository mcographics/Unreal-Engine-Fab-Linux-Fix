#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$root/dist}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
archive="unreal-engine-fab-linux-fix-0.1.0-alpha"
# Explicitly list the public-ready original files; do not package git metadata,
# local logs, build output, caches, or any installed Unreal Engine files.
tar --sort=name --mtime='UTC 2026-12-25' --owner=0 --group=0 --numeric-owner \
  --exclude='__pycache__' --exclude='*.pyc' \
  --transform="s,^,$archive/," -C "$root" -cf - \
  README.md LICENSE CHANGELOG.md SECURITY.md .gitignore install.sh uninstall.sh diagnose.sh \
  launcher packaging docs tests .github | gzip -n > "$out/$archive.tar.gz"
echo "$out/$archive.tar.gz"
