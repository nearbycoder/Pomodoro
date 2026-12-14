#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build/icon
xcrun actool Resources/Pomodora.icon --app-icon Pomodora --compile .build/icon --platform macosx \
    --target-device mac --minimum-deployment-target 13.0 --output-format human-readable-text \
    --output-partial-info-plist .build/icon.plist --notices --warnings
