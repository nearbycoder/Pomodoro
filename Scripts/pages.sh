#!/bin/bash
# Publish exactly the static Site tree. No dependency cache or build output.
set -euo pipefail
cd "$(dirname "$0")/.."
branch=$(git subtree split --prefix=Site main)
git push origin "$branch:refs/heads/gh-pages"
