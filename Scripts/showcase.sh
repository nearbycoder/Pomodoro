#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
app=.build/Preview.app/Contents
out=$PWD/.build/showcase
site=Site/assets
mkdir -p "$app"/{MacOS,Resources} "$out" "$site/scenes"
Scripts/scenes.sh "$app/Resources"
sources=(Vendor/Crude/{surface,semantics,flex}.oil Sources/Oil/{Timer,Interface}.oil Sources/Mac/*.oil Tools/Showcase.oil)
work=$(mktemp -d "$PWD/.build/exports.XXXXXX")
trap 'rm -rf "$work"' EXIT
.build/oil-appkit build --checked "${sources[@]}" -o "$work/main.o"
Scripts/link.sh "$work/main.o" "$app/MacOS/Showcase"
"$app/MacOS/Showcase" "$out"
iconutil -c iconset -o "$work/Pomodora.iconset" .build/icon/Pomodora.icns
cp "$work/Pomodora.iconset/icon_128x128@2x.png" "$site/icon.png"
for src in "$out"/*.png; do
    name=${src##*/}
    cwebp -quiet -q 89 -sharp_yuv -m 5 "$src" -o "$site/scenes/${name%.png}.webp"
done
names=(Lookout Daybreak Moonrise Sakura Amalfi Aurora Sahara Kyoto Orbit Beacon Maple Rooftops Tuscany Reef River Provence Snowline Firefly)
i=0
for name in "${names[@]}"; do
    i=$((i+1))
    cwebp -quiet -resize 640 640 -q 84 -sharp_yuv -m 6 "Resources/Scenes/$name.png" -o "$site/scenes/print-$(printf %02d "$i").webp"
done
