#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python "$REPO_ROOT/src/mhb/convert_excel.py" \
  --dialogue-xlsx "$1" \
  --report-xlsx "$2" \
  --out-dir "${3:-data}"
