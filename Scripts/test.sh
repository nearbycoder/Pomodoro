#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
Scripts/bootstrap.sh
Scripts/core.sh
python3 -B Tests/test_engine.py
python3 -B Tests/test_versions.py
Scripts/native-test.sh
Scripts/preview.sh
