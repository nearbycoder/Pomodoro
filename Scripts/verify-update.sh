#!/bin/bash
# Compare a release candidate with the exact feed attached to the latest
# stable GitHub release. Sparkle needs an increasing build number.
set -euo pipefail
cd "$(dirname "$0")/.."
repo=nearbycoder/Pomodoro
previous=$(mktemp -d)
trap 'rm -rf "$previous"' EXIT
asset=$(gh api "repos/$repo/releases/latest" --jq '.assets[] | select(.name == "appcast.xml") | .id')
[[ $asset =~ ^[0-9]+$ ]] || { echo 'Missing previous update feed.' >&2; exit 1; }
gh api "repos/$repo/releases/assets/$asset" -H 'Accept: application/octet-stream' > "$previous/appcast.xml"
python3 -B Tests/verify_release.py dist --previous "$previous/appcast.xml"
