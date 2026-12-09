#!/usr/bin/env bash
# Double-click on macOS (or run `bash start.command` on Linux): sets up on first run, then opens the paperaudit app.
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ] && [ ! -x .venv/Scripts/python.exe ]; then
  echo "Setting up paperaudit for the first time, about a minute..."
  bash setup.sh || { echo; read -r -p "Press Enter to close" _; exit 1; }
fi
if [ -x .venv/bin/python ]; then VPY=.venv/bin/python; else VPY=.venv/Scripts/python.exe; fi
"$VPY" app.py
