#!/bin/bash
# The signed feed and the immutable, versioned DMG ship in the same release.
# Sparkle follows GitHub's /latest/download redirect for the feed only.
set -euo pipefail
cd "$(dirname "$0")/.."
bin=$PWD/.build/deps/sparkle/bin
app=dist/Pomodora.app/Contents/Info.plist
version=$(plutil -extract CFBundleShortVersionString raw -o - "$app")
account=$(plutil -extract CFBundleIdentifier raw -o - "$app")
pubkey=$(plutil -extract SUPublicEDKey raw -o - "$app")
[[ $("$bin/generate_keys" --account "$account" -p) == "$pubkey" ]] || {
    echo "This Mac does not have the matching Sparkle key for $account." >&2; exit 1;
}
work=$(mktemp -d "$PWD/.build/feed.XXXXXX")
trap 'rm -rf "$work"' EXIT
ln dist/Pomodora.dmg "$work/"
cp Release/notes.txt "$work/Pomodora.txt"
"$bin/generate_appcast" --account "$account" --embed-release-notes \
    --download-url-prefix "https://github.com/nearbycoder/Pomodoro/releases/download/v$version/" "$work"
mv "$work/appcast.xml" dist/
(cd dist && shasum -a 256 Pomodora.dmg appcast.xml > SHA256SUMS)
