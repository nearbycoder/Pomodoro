#!/bin/bash
# The developer identity is local. Use the single installed Developer ID
# Application certificate, or an explicit SIGN_IDENTITY if there are several.
set -euo pipefail
path=$1
identity=${SIGN_IDENTITY:-}
if [[ -z $identity ]]; then
    identity=$(security find-identity -v -p codesigning | awk '/"Developer ID Application:/{print $2}')
    if [[ -z $identity || $identity == *$'\n'* ]]; then
        echo 'Set SIGN_IDENTITY to one Developer ID Application identity.' >&2
        exit 1
    fi
fi
options=(--force --sign "$identity")
if [[ $identity != "-" ]]; then options+=(--options runtime --timestamp); fi
sign_component() { codesign "${options[@]}" "$1"; }
if [[ $path == *.app ]]; then
    framework=$path/Contents/Frameworks/Sparkle.framework
    lib=$framework/Versions/B
    sign_component "$lib/XPCServices/Downloader.xpc"
    sign_component "$lib/XPCServices/Installer.xpc"
    sign_component "$lib/Autoupdate"
    sign_component "$lib/Updater.app"
    sign_component "$framework"
fi
sign_component "$path"
codesign --verify --deep --strict --verbose=2 "$path"
