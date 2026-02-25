#!/usr/bin/env bash
set -euo pipefail
python scripts/load_base.py --file data/sample_base.csv
python scripts/build_views.py --file data/sample_base.csv
python scripts/extract_facts.py --views-dir views
if ! python scripts/ask.py --file data/sample_base.csv --period 2025-12 --q "o que devo decidir este mês?"; then
  echo "[WARN] ask.py falhou (OLLAMA indisponível)."
fi
python scripts/eval.py || true
