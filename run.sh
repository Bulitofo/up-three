#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python analysis/check.py "$@"
python analysis/audit.py
python analysis/model.py
python analysis/stress.py
python analysis/possession.py
python analysis/benchmark.py
python analysis/publish.py
python tests/analysis_checks.py
