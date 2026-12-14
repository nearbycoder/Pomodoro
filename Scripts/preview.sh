#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
app=.build/Preview.app/Contents
mkdir -p "$app"/{MacOS,Resources} .build/previews
Scripts/scenes.sh "$app/Resources"
Scripts/audio.sh "$app/Resources"
sources=(Vendor/Crude/{surface,semantics,flex}.oil Sources/Oil/{Timer,Interface}.oil Sources/Mac/*.oil Tests/Preview.oil)
.build/oil-appkit check --json --all --checked "${sources[@]}"
work=$(mktemp -d "$PWD/.build/preview.XXXXXX")
trap 'rm -rf "$work"' EXIT
.build/oil-appkit build --checked "${sources[@]}" -o "$work/main.o"
Scripts/link.sh "$work/main.o" "$app/MacOS/Preview"
"$app/MacOS/Preview" "$PWD"/.build/previews/{focus,short,long,frame,popover,mini,gallery,more,settings,history}.png
