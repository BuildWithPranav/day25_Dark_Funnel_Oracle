#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
zip -r dark-funnel-oracle.zip . \
  -x "*.git*" \
  -x "*.venv*" \
  -x "__pycache__/*" \
  -x ".pytest_cache/*" \
  -x ".mypy_cache/*" \
  -x ".ruff_cache/*"
echo "Created dark-funnel-oracle.zip"
