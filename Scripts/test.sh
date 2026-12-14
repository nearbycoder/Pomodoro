#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
Scripts/bootstrap.sh
Scripts/core.sh
python3 -B Tests/test_engine.py
Scripts/native-test.sh
Scripts/preview.sh
