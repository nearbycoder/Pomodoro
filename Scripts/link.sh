#!/bin/bash
set -euo pipefail
object=$1
binary=$2
shift 2
exec xcrun ld -arch arm64 -platform_version macos 13.0 "$(xcrun --sdk macosx --show-sdk-version)" \
    -syslibroot "$(xcrun --sdk macosx --show-sdk-path)" -needed_framework AppKit -lobjc -lSystem \
    "$@" "$object" -o "$binary"
