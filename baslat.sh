#!/bin/sh
# pair10_teamCluster - one command start (macOS/Linux): creates .venv if needed, installs requirements,
# starts the local web server and opens the browser. Needs Python 3.9+ and internet access.
cd "$(dirname "$0")" || exit 1
PORT="${PORT:-8000}"
[ -x .venv/bin/python ] || { echo "Sanal ortam kuruluyor..."; python3 -m venv .venv || exit 1; }
.venv/bin/python -m pip install -q -r supplementary/requirements.txt || exit 1
echo "Ders Secim Asistani: http://127.0.0.1:$PORT/   (kapatmak icin Ctrl+C)"
( sleep 4; if command -v open >/dev/null 2>&1; then open "http://127.0.0.1:$PORT/"; \
  else xdg-open "http://127.0.0.1:$PORT/"; fi ) >/dev/null 2>&1 &
cd supplementary && exec ../.venv/bin/python -X utf8 -m web.server --port "$PORT"
