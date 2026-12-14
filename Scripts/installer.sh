#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -d dist/Pomodora.app ]] || { echo 'Build Pomodora first.' >&2; exit 1; }
if [[ ! -x .build/packaging/bin/dmgbuild ]] || [[ Tools/packaging.txt -nt .build/packaging/bin/dmgbuild ]]; then
    python3 -m venv .build/packaging
    .build/packaging/bin/python -m pip install --disable-pip-version-check -q -r Tools/packaging.txt
    touch .build/packaging/bin/dmgbuild
fi
work=$(mktemp -d "$PWD/.build/installer.XXXXXX")
trap 'rm -rf "$work"' EXIT
app=$work/Backdrop.app/Contents
dest=$PWD/.build/installer
mkdir -p "$app"/{MacOS,Resources} "$dest"
cp Resources/Scenes/Lookout.png "$app/Resources/"
sources=(Vendor/Crude/{surface,semantics,flex}.oil Sources/Oil/{Timer,Interface}.oil
    Sources/Mac/{Cocoa,State,Landscapes,Style}.oil Tools/Installer.oil)
.build/oil-appkit check --json --all --checked "${sources[@]}"
.build/oil-appkit build --checked "${sources[@]}" -o "$work/art.o"
Scripts/link.sh "$work/art.o" "$app/MacOS/Backdrop"
"$app/MacOS/Backdrop" "$work/art.png"
sips -z 924 1320 -s dpiHeight 144 -s dpiWidth 144 "$work/art.png" --out "$dest/backdrop@2x.png" >/dev/null
sips -z 462 660 -s dpiHeight 72 -s dpiWidth 72 "$work/art.png" --out "$dest/backdrop.png" >/dev/null
.build/packaging/bin/dmgbuild -s Tools/DiskImage.py Pomodora "$work/Pomodora.dmg"
if [[ ${1:-} == --release ]]; then Scripts/sign.sh "$work/Pomodora.dmg"; fi
hdiutil verify "$work/Pomodora.dmg" >/dev/null
mv "$work/Pomodora.dmg" dist/
echo "$PWD/dist/Pomodora.dmg"
