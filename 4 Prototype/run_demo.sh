#!/usr/bin/env bash
# One command to run the GapSense demo offline on a laptop.
#   ./run_demo.sh           start (builds the demo world the first time)
#   ./run_demo.sh --fresh   rebuild the demo world first: clock back to 8 Dec 2026, every card new
#   ./run_demo.sh --check   check the demo world matches JUDGE_WALKTHROUGH.md (on a copy; changes nothing), then exit
# Then open http://localhost:5179 and click a demo account to sign in. Ctrl+C stops both servers.
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
FRESH=0
CHECK=0
case "${1:-}" in
  --fresh) FRESH=1 ;;
  --check) CHECK=1 ;;
  "") ;;
  *) echo "Unknown option: $1 (use --fresh or --check)"; exit 1 ;;
esac

say() { printf '\n\033[1m%s\033[0m\n' "$*"; }

# ---- backend: Python 3.11+ virtual environment
cd "$ROOT/backend"
if [[ ! -x .venv/bin/python ]]; then
  PY=""
  for c in python3.13 python3.12 python3.11 python3.14 python3; do
    if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then PY="$c"; break; fi
  done
  if [[ -z "$PY" ]]; then
    if command -v uv >/dev/null; then say "Creating the Python environment with uv"; uv venv --python 3.12 .venv
    else echo "Python 3.11 or newer is needed. On a Mac: brew install python@3.12 (or install uv), then run this again."; exit 1; fi
  else
    say "Creating the Python environment with $PY"; "$PY" -m venv .venv
  fi
fi
if ! .venv/bin/python -c 'import fastapi, uvicorn, numpy, pandas, rapidfuzz, pwdlib, openpyxl' 2>/dev/null; then
  say "Installing backend packages"
  if .venv/bin/python -m pip --version >/dev/null 2>&1; then .venv/bin/python -m pip install -q -r requirements.txt
  else uv pip install -q --python .venv/bin/python -r requirements.txt; fi
fi
if [[ $FRESH == 1 || ! -f data/gapsense.db ]]; then
  say "Building the demo world (about 25 seconds)"
  .venv/bin/python -m scripts.build_world
fi

if [[ $CHECK == 1 ]]; then
  say "Checking the demo world against the judge walkthrough"
  exec .venv/bin/python -m scripts.check_demo
fi

# ---- real-data evidence (UCI Online Retail II): built once, kept across rebuilds
if [[ ! -f data/eval_uci.json ]]; then
  UCI=""
  for f in data/uci/online_retail_II.xlsx data/online_retail_II.xlsx "$HOME/Downloads/online_retail_II.xlsx"; do
    [[ -f "$f" ]] && { UCI="$f"; break; }
  done
  if [[ -n "$UCI" ]]; then
    say "Running the real-data backtest on $UCI (one time, a few minutes)"
    .venv/bin/python -m scripts.backtest_uci "$UCI" || echo "The real-data backtest failed; Evidence will show the synthetic test only."
  else
    echo
    echo "The real-data evidence is not set up yet. Evidence will show the synthetic test only."
    echo "To add it (one time):"
    echo "  1. Download 'Online Retail II' from https://archive.ics.uci.edu/dataset/502/online+retail+ii"
    echo "  2. Unzip it and put online_retail_II.xlsx in 4 Prototype/backend/data/uci/ (or leave it in Downloads)"
    echo "  3. Run ./run_demo.sh again. It builds data/eval_uci.json and keeps it from then on."
  fi
fi

# ---- frontend (reinstall when package-lock.json changed since the last install, e.g. after a git pull)
cd "$ROOT/frontend"
if [[ ! -d node_modules || package-lock.json -nt node_modules/.package-lock.json ]]; then
  say "Installing frontend packages"; npm ci --no-audit --no-fund
fi

# ---- start both, stop both on Ctrl+C
for port in 8765 5179; do
  if lsof -ti tcp:$port >/dev/null 2>&1; then echo "Port $port is already in use. Stop the old demo (or: kill \$(lsof -ti tcp:$port)) and try again."; exit 1; fi
done
cd "$ROOT/backend"
GAPSENSE_DEV=1 .venv/bin/python -m uvicorn gapsense.api:app --host 127.0.0.1 --port 8765 --log-level warning &
API=$!
trap 'kill $API 2>/dev/null' EXIT INT TERM
for _ in $(seq 1 40); do curl -sf http://127.0.0.1:8765/api/health >/dev/null && break; sleep 0.5; done
curl -sf http://127.0.0.1:8765/api/health >/dev/null || { echo "The backend did not start. See the messages above."; exit 1; }

say "GapSense is running: http://localhost:5179  (click a demo account to sign in; Ctrl+C to stop)"
( sleep 2; (command -v open >/dev/null && open http://localhost:5179) || (command -v xdg-open >/dev/null && xdg-open http://localhost:5179) || true ) &
cd "$ROOT/frontend"
npx vite --port 5179 --strictPort
