#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
app=.build/NativeTests.app/Contents
mkdir -p "$app"/{MacOS,Resources}
Scripts/scenes.sh "$app/Resources"
Scripts/audio.sh "$app/Resources"
sources=(Vendor/Crude/{surface,semantics,flex}.oil Sources/Oil/{Timer,Interface}.oil Sources/Mac/*.oil Tests/Native.oil)
.build/oil-appkit check --json --all --checked "${sources[@]}"
work=$(mktemp -d "$PWD/.build/test.XXXXXX")
trap 'rm -rf "$work"' EXIT
.build/oil-appkit build --checked "${sources[@]}" -o "$work/main.o"
Scripts/link.sh "$work/main.o" "$app/MacOS/NativeTests"
"$app/MacOS/NativeTests"
