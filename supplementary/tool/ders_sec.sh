#!/bin/sh
# Ders secim araci (macOS/Linux). Uses the repo virtual environment ../.venv when present.
# Usage: ./ders_sec.sh                 (questions)
#        ./ders_sec.sh --profile ornek.json --hedef 2
cd "$(dirname "$0")/.." || exit 2
if [ -x ../.venv/bin/python ]; then
    exec ../.venv/bin/python -m tool.ders_sec "$@"
fi
echo ".venv bulunamadi; python3 kullaniliyor (requests + beautifulsoup4 gerekir)." >&2
exec python3 -m tool.ders_sec "$@"
