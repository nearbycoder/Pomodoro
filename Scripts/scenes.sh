#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest=$1
mkdir -p "$dest" .build/thumbs
for file in Resources/Scenes/*.png; do
    name=${file##*/}
    if [[ ! -f "$dest/$name" || "$file" -nt "$dest/$name" ]]; then cp -p "$file" "$dest/$name"; fi
    small="${name%.png}-thumb.png"
    if [[ ! -f ".build/thumbs/$small" || "$file" -nt ".build/thumbs/$small" ]]; then
        /usr/bin/sips -Z 256 "$file" --out ".build/thumbs/$small" >/dev/null
    fi
    cp -p ".build/thumbs/$small" "$dest/$small"
done
