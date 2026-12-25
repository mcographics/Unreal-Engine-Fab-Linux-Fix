#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
command -v rpmbuild >/dev/null || { echo "Install rpm-build first." >&2; exit 1; }
[[ "$(id -u)" != 0 ]] || { echo "Run as a normal user." >&2; exit 1; }
stage="$(mktemp -d)"
trap 'rm -rf -- "$stage"' EXIT
mkdir -p "$stage"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$root/dist"
"$root/packaging/make-source.sh" "$stage/SOURCES"
rpmbuild -ba --define "_topdir $stage" "$root/packaging/rpm/unreal-fab-linux-fix.spec"
find "$stage/RPMS" "$stage/SRPMS" -type f -name '*.rpm' -exec cp -p -- {} "$root/dist/" ';'
echo "RPM packages: $root/dist"
