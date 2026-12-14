#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
Scripts/bootstrap.sh
Scripts/core.sh
Scripts/icon.sh
work=$(mktemp -d "$PWD/.build/app.XXXXXX")
trap 'rm -rf "$work"' EXIT
app=$work/Pomodora.app
contents=$app/Contents
resources=$contents/Resources
mkdir -p "$contents"/{MacOS,Frameworks,Resources} dist
sources=(Vendor/Crude/{surface,semantics,flex}.oil Sources/Oil/{Timer,Interface}.oil Sources/Mac/*.oil Sources/App.oil)
.build/oil-appkit check --json --all --checked "${sources[@]}"
.build/oil-appkit build --checked "${sources[@]}" -o "$work/main.o"
Scripts/link.sh "$work/main.o" "$contents/MacOS/Pomodora" \
    -F.build/deps/sparkle -needed_framework Sparkle -rpath @executable_path/../Frameworks
cp Resources/Info.plist "$contents/"
plutil -lint "$contents/Info.plist"
cp .build/icon/{Assets.car,Pomodora.icns} Resources/Credits.html "$resources/"
cat Vendor/Crude/LICENSE Vendor/{Oil,Sparkle}-LICENSE > "$resources/ThirdPartyNotices.txt"
Scripts/scenes.sh "$resources"
Scripts/audio.sh "$resources"
ditto .build/deps/sparkle/Sparkle.framework "$contents/Frameworks/Sparkle.framework"
if [[ ${1:-} == --release ]]; then
    Scripts/sign.sh "$app"
else
    SIGN_IDENTITY=- Scripts/sign.sh "$app"
fi
if [[ -e dist/Pomodora.app ]]; then mv dist/Pomodora.app "$work/previous.app"; fi
mv "$app" dist/
echo "$PWD/dist/Pomodora.app"
