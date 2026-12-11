#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
PY=$(command -v python3.11 || true)
if [ -z "$PY" ]; then
  echo "Python 3.11 not found. macOS: brew install python@3.11   Ubuntu: sudo apt install python3.11 python3.11-venv"
  exit 1
fi
[ -d .venv ] || "$PY" -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python setup_models.py
echo "Done. Run ./start.sh"
