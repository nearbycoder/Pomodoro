#!/bin/bash
# Build the Apple silicon project driver from the same pinned Oil used by Crude.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -sm) == 'Darwin arm64' ]] || { echo 'An Apple silicon Mac is required.' >&2; exit 1; }
mkdir -p .build/deps
work=$(mktemp -d "$PWD/.build/prepare.XXXXXX")
trap 'rm -rf "$work"' EXIT
revision=$(cat Vendor/Crude/oil.lock)
repo=.build/deps/oil
if [[ ! -d "$repo/.git" ]]; then
    git init -q "$work/oil"
    git -C "$work/oil" fetch --depth 1 https://github.com/nearbycoder/oil.git "$revision"
    git -C "$work/oil" checkout --quiet --detach FETCH_HEAD
    mv "$work/oil" "$repo"
fi
[[ $(git -C "$repo" rev-parse HEAD) == "$revision" ]] && git -C "$repo" diff --quiet HEAD -- bootstrap || {
    echo "Expected a clean Oil checkout at $revision in $repo" >&2; exit 1;
}
echo "937d9ee067654bb854ce71bd009936d1d529afaa8ec43c6295d3317817de2514  $repo/bootstrap/seeds/oil-macos-arm64" | shasum -a 256 -c -
cp -p "$repo/bootstrap/seeds/oil-macos-arm64" .build/oil-macos-arm64
if [[ ! -f .build/omac ]]; then
    "$repo/bootstrap/tools/omac/build.sh" "$work/omac"
    mv "$work/omac" .build/omac
fi
echo '7f9325d83b5afa0755d966a3d139617412588255649676b55797fee60353352b  .build/omac' | shasum -a 256 -c -
Scripts/target.sh
if [[ ! -f .build/Sparkle.tar.xz ]]; then
    curl -fsSL --retry 3 https://github.com/sparkle-project/Sparkle/releases/download/2.11.0/Sparkle-2.11.0.tar.xz -o "$work/Sparkle.tar.xz"
    mv "$work/Sparkle.tar.xz" .build/
fi
echo '34940e60a4f8a0b1c3bcbb8a6ecc15a0708b55d0b667e9a3bfc732df354bb89e  .build/Sparkle.tar.xz' | shasum -a 256 -c -
if [[ ! -d .build/deps/sparkle ]]; then
    mkdir -p "$work/sparkle"
    tar -xJf .build/Sparkle.tar.xz -C "$work/sparkle"
    mv "$work/sparkle" .build/deps/
fi
cmp Vendor/Sparkle-LICENSE .build/deps/sparkle/LICENSE
