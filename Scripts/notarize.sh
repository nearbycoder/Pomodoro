#!/bin/bash
# Submit one signed app or disk image. Never store credentials in the project.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${NOTARY_PROFILE:?Set NOTARY_PROFILE to the saved notarytool Keychain profile name}"
artifact=${1:?Pass dist/Pomodora.app or dist/Pomodora.dmg}
work=$(mktemp -d "$PWD/.build/notary.XXXXXX")
trap 'rm -rf "$work"' EXIT
codesign --verify --strict --deep "$artifact"
codesign -dvv "$artifact" 2>&1 | grep '^Authority=Developer ID Application:'
upload=$artifact
if [[ "$artifact" == *.app ]]; then
    upload=$work/Pomodora.zip
    ditto -c -k --keepParent "$artifact" "$upload"
fi
receipt=$PWD/.build/${artifact##*/}.notary.json
xcrun notarytool submit "$upload" --keychain-profile "$NOTARY_PROFILE" --wait --output-format json > "$work/result.json"
cp "$work/result.json" "$receipt"
status=$(plutil -extract status raw -o - "$receipt")
submission=$(plutil -extract id raw -o - "$receipt")
echo "Notarization $submission $status"
if [[ $status != Accepted ]]; then
    xcrun notarytool log "$submission" --keychain-profile "$NOTARY_PROFILE"
    exit 1
fi
xcrun stapler staple "$artifact"
xcrun stapler validate "$artifact"
codesign --verify --strict --deep "$artifact"
if [[ "$artifact" == *.app ]]; then
    spctl --assess --type execute --verbose=2 "$artifact"
else
    spctl --assess --type open --context context:primary-signature --verbose=2 "$artifact"
fi
