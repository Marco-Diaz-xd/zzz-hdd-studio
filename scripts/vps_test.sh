#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PY_BIN="python3"
if ! python3 -c "import pytest, httpx, PIL, numpy" >/dev/null 2>&1; then
  VENV_DIR="${ZZZ_VPS_VENV:-/tmp/zzz-hdd-venv}"
  if [ ! -x "$VENV_DIR/bin/python" ]; then
    python3 -m venv "$VENV_DIR"
  fi
  "$VENV_DIR/bin/python" -m pip install --quiet --upgrade pip
  "$VENV_DIR/bin/python" -m pip install --quiet pytest httpx pillow numpy
  PY_BIN="$VENV_DIR/bin/python"
fi

export PYTHONPATH="$ROOT_DIR/packages/etl/src:$ROOT_DIR/packages/renderer/src${PYTHONPATH:+:$PYTHONPATH}"
"$PY_BIN" -m pytest -v

if [ -f "$ROOT_DIR/apps/web/package.json" ]; then
  cd "$ROOT_DIR/apps/web"
  if [ ! -d node_modules ]; then
    if [ -f package-lock.json ]; then
      npm ci --no-audit --no-fund --silent
    else
      npm install --no-audit --no-fund --silent
    fi
  fi
  npm test -- --run
  npm run build
fi
