#!/bin/bash
# Build an additional Oil target in a private directory. No changes to the
# upstream checkout, default compiler or global developer tools.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
boot=.build/deps/oil/bootstrap
mac=$boot/targets/macos
out=$root/.build/oil-appkit
work=$(mktemp -d "$root/.build/target.XXXXXX")
trap 'rm -rf "$work"' EXIT
seed=$root/.build/oil-macos-arm64
"$seed" build "$mac/prepare.oil" -o "$work/prepare"
"$work/prepare" "$boot/oil.oil" "$work/before.oil" "$work/after.oil"
sed -e 's/word(0); \/\/ ADR x24, __bss/mac_workspace();/' \
    -e 's/^    darwin_entry();/    darwin_entry(); mac_runtime();/' \
    "$mac/runtime.oil" > "$work/runtime.oil"
sed -e '/^    let page = /d' -e '/^    patch(cell(54)/d' \
    -e 's/^    image(sub(pc(), 1024), cell(50))/    mac_object(sub(pc(), 1024), cell(50))/' \
    -e 's/^    resolve_literals()/    mac_resolve(); resolve_literals()/' \
    "$mac/macho.oil" > "$work/macho.oil"
sources=("$work/before.oil" "$mac/literals.oil" "$work/after.oil" "$mac"/{sha256,image,stat,redirect}.oil
         Tools/MacTarget/{Bindings,Object}.oil "$work/runtime.oil" "$work/macho.oil")
"$seed" check --json --all "${sources[@]}"
"$seed" build "${sources[@]}" -o "$work/oil-appkit"
mv -f "$work/oil-appkit" "$out"
