#!/bin/bash
# Complete the local signing and verification steps before staging a release.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${NOTARY_PROFILE:?Set NOTARY_PROFILE to a notarytool Keychain profile name}"
Scripts/test.sh
Scripts/build.sh --release
Scripts/notarize.sh dist/Pomodora.app
Scripts/installer.sh --release
Scripts/notarize.sh dist/Pomodora.dmg
Scripts/feed.sh
python3 -B Tests/verify_release.py
python3 -B Tests/test_update.py
