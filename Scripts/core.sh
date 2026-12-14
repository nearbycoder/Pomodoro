#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -x .build/omac ]] || Scripts/bootstrap.sh
work=$(mktemp -d "$PWD/.build/core.XXXXXX")
trap 'rm -rf "$work"' EXIT
.build/omac check . --checked
.build/omac test . --checked
.build/omac build . --checked -o "$work/PomodoraCore"
mv -f "$work/PomodoraCore" .build/PomodoraCore
