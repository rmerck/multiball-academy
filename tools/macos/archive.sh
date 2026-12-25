#!/bin/bash
# Builds the Mac App Store package of the macOS application: configure,
# archive, debug symbols, export, checks. Uploads nothing: at the end it
# prints the one command that sends the export to App Store Connect, for the
# account holder to run. The macOS counterpart of tools/ios/archive.sh.
#
# Usage: PINBALL_MAS_TEAM_ID=XXXXXXXXXX tools/macos/archive.sh [options]
#   --source <dir>         the checkout to build (default: the one this
#                          script is in), e.g. a worktree at origin/main
#   --build <dir>          build directory (default: build-mas, relative to
#                          the current directory): new, empty, or a Mac App
#                          Store build directory made before
#   --build-number <n>     bundle version (default: 1); must be higher than
#                          the last macOS upload's for the same version
#   --allow-dirty          build even if the working tree has changes or
#                          untracked files (a trial only: no upload options
#                          are written and no upload command is printed)
#
# The team id is read from the environment and goes to CMake on the command
# line, so it lives in the build directory alone and is never committed.
# Signing is Xcode's automatic signing with -allowProvisioningUpdates: the
# Apple account signed in to Xcode creates or reuses the certificates (Apple
# Distribution, Mac Installer Distribution) and the Mac App Store profile.
#
# Steps:
#   1. configure (cmake/MacAppStore.cmake: universal, sandboxed, Xcode-signed)
#   2. xcodebuild archive, Release, generic macOS
#   3. the .dSYM into the archive, checked against every architecture's UUID
#   4. xcodebuild -exportArchive with packaging/macos/ExportOptions.plist:
#      an installer package (.pkg)
#   5. the application inside the package: both architectures, the assets
#      identical to the source, the privacy manifest, the Info.plist
#   6. the signatures: the application's (an Apple Distribution certificate
#      of this team, the App Sandbox and nothing more, a Mac App Store
#      profile embedded) and the package's (a Mac installer certificate)
#   7. an upload variant of the export options, and the command that uses it
# A failed run leaves no archive, export or upload options behind.
#
# macOS with Xcode only. The first configure takes several minutes (SDL's
# configuration checks each run xcodebuild).
set -euo pipefail

fail() {
  echo "archive: $*" >&2
  exit 1
}
step() {
  echo
  echo "archive: == $* =="
}

[ "$(uname -s)" = Darwin ] || fail "macOS only"

build="build-mas"
source_dir=
build_number=1
allow_dirty=no
while [ "$#" -gt 0 ]; do
  case $1 in
    --build) [ "$#" -ge 2 ] || fail "--build needs a directory"; build=$2; shift 2 ;;
    --source) [ "$#" -ge 2 ] || fail "--source needs a directory"; source_dir=$2; shift 2 ;;
    --build-number) [ "$#" -ge 2 ] || fail "--build-number needs a number"; build_number=$2; shift 2 ;;
    --allow-dirty) allow_dirty=yes; shift ;;
    *) fail "unknown argument: $1 (see the usage at the top of $0)" ;;
  esac
done

team=${PINBALL_MAS_TEAM_ID:-}
[ -n "$team" ] || fail "set PINBALL_MAS_TEAM_ID to the Apple developer team id"
[[ $team =~ ^[A-Z0-9]{10}$ ]] || fail "PINBALL_MAS_TEAM_ID must be ten capital letters and digits"
[[ $build_number =~ ^[1-9][0-9]{0,8}$ ]] || fail "--build-number must be a whole number from 1 to 999999999"
case $build in
  ""|/|-*) fail "not a usable build directory: '$build'" ;;
esac

if [ -z "${DEVELOPER_DIR:-}" ]; then
  selected=$(xcode-select -p 2>/dev/null || true)
  if [[ $selected != *.app/Contents/Developer ]] && [ -d /Applications/Xcode.app/Contents/Developer ]; then
    export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
  fi
fi
for tool in cmake xcodebuild codesign plutil security pkgutil lipo cmp git; do
  command -v "$tool" >/dev/null || fail "not found: $tool"
done
xcode_version=$(xcodebuild -version)
echo "archive: ${xcode_version//$'\n'/, }"

here=$(cd "$(dirname "$0")" && pwd -P)
repo=$(cd "${source_dir:-$here/../..}" && pwd -P) || fail "no such directory: $source_dir"
[ -f "$repo/cmake/MacAppStore.cmake" ] || fail "not a checkout of the game: $repo"
if [ -e "$build" ]; then
  [ -d "$build" ] || fail "not a directory: $build"
  if [ -n "$(ls -A "$build")" ]; then
    [ -f "$build/CMakeCache.txt" ] \
      || fail "$build is neither empty nor a build directory (no CMakeCache.txt)"
    grep -q -x 'PINBALL_MAS_TEAM_ID:STRING=[A-Z0-9]*' "$build/CMakeCache.txt" \
      || fail "$build is a build directory, but not a Mac App Store one"
  fi
fi
mkdir -p "$build"
build=$(cd "$build" && pwd -P)
[ "$build" != "$repo" ] || fail "the build directory must not be the repository itself"
cd "$repo"
commit=$(git rev-parse HEAD)
changes=$(git status --porcelain --untracked-files=normal)
if [ -n "$changes" ]; then
  if [ "$allow_dirty" = yes ]; then
    echo "archive: WARNING: building commit $commit with local changes:"
    echo "$changes"
  else
    fail "the working tree has changes; commit them, or pass --allow-dirty for a trial:
$changes"
  fi
fi
echo "archive: source $repo at $commit, team $team, build number $build_number"

archive=$build/MultiballAcademy.xcarchive
unchecked=$build/MultiballAcademy.unchecked.xcarchive
export_dir=$build/export
unpacked=$build/pkg
upload_options=$build/ExportOptions-upload.plist
log_dir=$build/logs
mkdir -p "$log_dir"
rm -rf "$archive" "$unchecked" "$export_dir" "$unpacked" "$upload_options" "$build/upload"
finished=no
clean_up() {
  if [ "$finished" != yes ]; then
    rm -rf "$archive" "$unchecked" "$export_dir" "$unpacked" "$upload_options"
  fi
}
trap clean_up EXIT
trap 'exit 1' HUP INT TERM

step "1/7 configure"
cmake -S "$repo" -B "$build" -G Xcode -DPINBALL_FETCH_DEPS=ON -DPINBALL_WERROR=ON \
  -DPINBALL_MAS_TEAM_ID="$team" -DPINBALL_BUILD_NUMBER="$build_number" \
  > "$log_dir/configure.log" 2>&1 \
  || { tail -n 30 "$log_dir/configure.log" >&2; fail "configure failed (log: $log_dir/configure.log)"; }
product=$build/product.env
[ -f "$product" ] || fail "configure wrote no $product"
product_value() {
  sh "$repo/tools/product_value.sh" "$product" "$1"
}
name=$(product_value PINBALL_APP_NAME)
bundle_id=$(product_value PINBALL_BUNDLE_ID)
version=$(product_value PINBALL_VERSION)
min_macos=$(product_value PINBALL_DEPLOYMENT_TARGET)
[ "$(product_value PINBALL_BUILD_NUMBER)" = "$build_number" ] || fail "product.env has another build number"
[ "$(product_value PINBALL_MAS)" = ON ] || fail "product.env is not a Mac App Store build"
project=$(find "$build" -maxdepth 1 -name '*.xcodeproj' -print -quit)
[ -n "$project" ] || fail "no Xcode project in $build"
echo "archive: $name $version ($build_number), $bundle_id, macOS $min_macos+, project $(basename "$project")"

step "2/7 archive"
xcodebuild archive -project "$project" -scheme pinball -configuration Release \
  -destination 'generic/platform=macOS' -archivePath "$unchecked" -allowProvisioningUpdates \
  > "$log_dir/archive.log" 2>&1 \
  || { grep -E 'error:|warning:|BUILD|ARCHIVE' "$log_dir/archive.log" | tail -n 30 >&2 || true
       fail "archive failed (log: $log_dir/archive.log)"; }
products=$(cd "$unchecked/Products" && find . -mindepth 2 -maxdepth 2 | LC_ALL=C sort)
[ "$products" = "./Applications/$name.app" ] \
  || fail "the archive must hold the application alone, it holds:
$products"
[ "$(plutil -extract ApplicationProperties.CFBundleIdentifier raw -o - "$unchecked/Info.plist")" = "$bundle_id" ] \
  || fail "the archive is not $bundle_id"
echo "archive: $unchecked"

step "3/7 debug symbols"
archived_exe="$unchecked/Products/Applications/$name.app/Contents/MacOS/$name"
dsym=$build/Release/$name.app.dSYM
[ -d "$dsym" ] || fail "no debug symbols at $dsym"
exe_uuids=$(xcrun dwarfdump --uuid "$archived_exe" | awk '{print $2, $3}' | LC_ALL=C sort)
dsym_uuids=$(xcrun dwarfdump --uuid "$dsym" | awk '{print $2, $3}' | LC_ALL=C sort)
[ -n "$exe_uuids" ] || fail "the archived executable has no UUID"
[ "$exe_uuids" = "$dsym_uuids" ] || fail "$dsym does not belong to the archived executable: archive again"
mkdir -p "$unchecked/dSYMs"
[ -e "$unchecked/dSYMs/$name.app.dSYM" ] || cp -R "$dsym" "$unchecked/dSYMs/"
echo "archive: symbols: ${exe_uuids//$'\n'/, }"

step "4/7 export"
xcodebuild -exportArchive -archivePath "$unchecked" \
  -exportOptionsPlist "$repo/packaging/macos/ExportOptions.plist" \
  -exportPath "$export_dir" -allowProvisioningUpdates > "$log_dir/export.log" 2>&1 \
  || { tail -n 30 "$log_dir/export.log" >&2; fail "export failed (log: $log_dir/export.log)"; }
pkg=$export_dir/$name.pkg
[ -f "$pkg" ] || fail "the export wrote no $pkg"
echo "archive: $pkg ($(stat -f %z "$pkg") bytes)"

step "5/7 the application in the package"
pkgutil --expand-full "$pkg" "$unpacked" >/dev/null
app=$(find "$unpacked" -maxdepth 4 -type d -name "$name.app" -print -quit)
[ -n "$app" ] || fail "no $name.app in the package"
exe=$app/Contents/MacOS/$name
archs=$(lipo -archs "$exe")
[[ " $archs " == *" arm64 "* && " $archs " == *" x86_64 "* ]] || fail "not universal: $archs"
[ "$(ls "$app/Contents/MacOS")" = "$name" ] || fail "Contents/MacOS holds more than the game"
info=$app/Contents/Info.plist
[ "$(plutil -extract CFBundleIdentifier raw -o - "$info")" = "$bundle_id" ] || fail "Info.plist: identifier"
[ "$(plutil -extract CFBundleShortVersionString raw -o - "$info")" = "$version" ] || fail "Info.plist: version"
[ "$(plutil -extract CFBundleVersion raw -o - "$info")" = "$build_number" ] || fail "Info.plist: build number"
[ "$(plutil -extract LSMinimumSystemVersion raw -o - "$info")" = "$min_macos" ] || fail "Info.plist: minimum macOS"
[ "$(plutil -extract LSApplicationCategoryType raw -o - "$info")" = public.app-category.arcade-games ] \
  || fail "Info.plist: category"
[ "$(plutil -extract ITSAppUsesNonExemptEncryption raw -o - "$info")" = false ] || fail "Info.plist: encryption"
[ -f "$app/Contents/Resources/AppIcon.icns" ] || fail "no icon"
[ -f "$app/Contents/Resources/Assets.car" ] || fail "no layered icon (Assets.car)"
cmp -s "$repo/packaging/macos/PrivacyInfo.xcprivacy" "$app/Contents/Resources/PrivacyInfo.xcprivacy" \
  || fail "the privacy manifest is missing or differs"
diff -r "$repo/assets" "$app/Contents/Resources/assets" >/dev/null \
  || fail "the assets in the bundle differ from the source"
# Stripped: no debug map is left in the symbol table (as tools/ios/check_bundle.sh).
if nm -a "$exe" 2>/dev/null | grep -q -E ' (OSO|SO|SOL) '; then
  fail "the executable still has its debug map"
fi
if strings -a "$exe" | grep -q -F "$repo"; then
  fail "the executable names the source directory"
fi
echo "archive: $archs, $(find "$app/Contents/Resources/assets" -type f | wc -l | tr -d ' ') assets, Info.plist and manifest as expected"

step "6/7 signatures"
codesign --verify --deep --strict --verbose=2 "$app" 2>&1
details=$(codesign -dvv "$app" 2>&1)
authority=$(sed -n 's/^Authority=//p' <<<"$details" | head -n 1)
signed_team=$(sed -n 's/^TeamIdentifier=//p' <<<"$details")
[ "$signed_team" = "$team" ] || fail "signed for team '$signed_team', not $team"
[[ $authority == "Apple Distribution: "* || $authority == "3rd Party Mac Developer Application: "* ]] \
  || fail "not a Mac App Store signature (first authority: '${authority%%:*}')"
entitlements=$(codesign -d --entitlements - --xml "$app" 2>/dev/null)
keys=$(plutil -convert json -o - - <<<"$entitlements" \
  | python3 -I -c 'import json, sys; print("\n".join(sorted(json.load(sys.stdin))))')
echo "archive: entitlements: ${keys//$'\n'/, }"
while IFS= read -r key; do
  case $key in
    com.apple.security.app-sandbox|com.apple.application-identifier|com.apple.developer.team-identifier) ;;
    *) fail "unexpected entitlement: $key (the game needs the sandbox and nothing else)" ;;
  esac
done <<<"$keys"
[ "$(plutil -extract com\\.apple\\.security\\.app-sandbox raw -o - - <<<"$entitlements")" = true ] \
  || fail "the App Sandbox is not on"
[ "$(plutil -extract com\\.apple\\.application-identifier raw -o - - <<<"$entitlements")" = "$team.$bundle_id" ] \
  || fail "the application identifier is not $team.$bundle_id"
profile=$app/Contents/embedded.provisionprofile
[ -f "$profile" ] || fail "no embedded provisioning profile"
profile_xml=$(security cms -D -i "$profile" 2>/dev/null)
profile_app_id=$(plutil -extract Entitlements.com\\.apple\\.application-identifier raw -o - - <<<"$profile_xml")
[ "$profile_app_id" = "$team.$bundle_id" ] || fail "the profile is for '$profile_app_id'"
if plutil -extract ProvisionedDevices raw -o - - <<<"$profile_xml" >/dev/null 2>&1; then
  fail "the embedded profile lists devices: it is not a Mac App Store profile"
fi
echo "archive: application: $authority, profile '$(plutil -extract Name raw -o - - <<<"$profile_xml")'"
pkg_sig=$(pkgutil --check-signature "$pkg")
grep -q -E '(3rd Party Mac Developer Installer|Mac Installer Distribution): .*\('"$team"'\)' <<<"$pkg_sig" \
  || fail "the package is not signed with this team's Mac installer certificate:
$pkg_sig"
echo "archive: package: $(grep -m1 -E 'Installer' <<<"$pkg_sig" | sed 's/^ *[0-9]*\. *//')"

step "7/7 upload command"
mv "$unchecked" "$archive"
rm -rf "$unpacked"
developer_dir=${DEVELOPER_DIR:-$(xcode-select -p)}
if [ "$allow_dirty" = yes ]; then
  finished=yes
  cat <<EOF

archive: done, as a trial. $name $version ($build_number) from $commit with local changes:
  archive  $archive
  package  $pkg
This build is not from a committed state, so no upload options were written and no upload
command is given. Build again from a clean checkout to upload.
EOF
  exit 0
fi
cp "$repo/packaging/macos/ExportOptions.plist" "$upload_options"
plutil -replace destination -string upload "$upload_options"
upload_command=$(printf '%q ' env "DEVELOPER_DIR=$developer_dir" xcodebuild -exportArchive \
  -archivePath "$archive" -exportOptionsPlist "$upload_options" -exportPath "$build/upload" \
  -allowProvisioningUpdates)
finished=yes

cat <<EOF

archive: done. $name $version ($build_number) for macOS from $commit:
  archive  $archive
  package  $pkg
  symbols  $archive/dSYMs/$name.app.dSYM
Nothing has been uploaded. To send this build to App Store Connect, run (one line; it uses the
Apple account signed in to Xcode):

${upload_command% }

EOF
