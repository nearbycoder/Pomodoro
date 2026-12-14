#!/bin/bash
# Redeploy the static Site tree from the published main branch on demand.
set -euo pipefail
cd "$(dirname "$0")/.."
gh workflow run pages.yml --ref main --repo nearbycoder/Pomodoro
