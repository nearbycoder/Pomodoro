#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest=$1
mkdir -p "$dest" .build/sounds
if [[ ! -f .build/sounds/Brown.wav || Tools/Sounds.oil -nt .build/sounds/Brown.wav ]]; then
    work=$(mktemp -d "$PWD/.build/audio.XXXXXX")
    trap 'rm -rf "$work"' EXIT
    .build/oil-macos-arm64 build --checked Vendor/Crude/surface.oil Tools/Sounds.oil -o "$work/Sounds"
    "$work/Sounds" 1 > "$work/Rain.wav"
    "$work/Sounds" 2 > "$work/Surf.wav"
    "$work/Sounds" 3 > "$work/Brown.wav"
    mv "$work/"*.wav .build/sounds/
fi
cp -p .build/sounds/*.wav "$dest/"
