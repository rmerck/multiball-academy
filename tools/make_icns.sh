#!/bin/sh
# Compiles the designer's Icon Composer file, packaging/AppIcon.icon, into
# what the macOS bundle carries: packaging/macos/Assets.car (the layered
# icon of macOS 26) and packaging/macos/AppIcon.icns (older systems). The
# iOS build compiles the same file itself.
#
# Usage: tools/make_icns.sh [output-directory]
# macOS with Xcode 26 or newer. The results are committed, so a build does
# not need this script.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
output=${1:-"$repo/packaging/macos"}

fail() {
  echo "make_icns: $*" >&2
  exit 1
}

[ "$#" -le 1 ] || fail "usage: $0 [output-directory]"
command -v xcrun >/dev/null 2>&1 || fail "xcrun not found (macOS only)"

work=$(mktemp -d "${TMPDIR:-/tmp}/make_icns.XXXXXX")
trap 'rm -rf "$work"' EXIT

xcrun actool "$repo/packaging/AppIcon.icon" --compile "$work" --app-icon AppIcon \
  --platform macosx --minimum-deployment-target 11.0 \
  --output-partial-info-plist "$work/partial.plist" --errors --warnings >/dev/null
[ -s "$work/Assets.car" ] && [ -s "$work/AppIcon.icns" ] \
  || fail "actool made no icon (Xcode 26 or newer is needed)"
mv -f "$work/Assets.car" "$work/AppIcon.icns" "$output/"
echo "$output/Assets.car"
echo "$output/AppIcon.icns"
