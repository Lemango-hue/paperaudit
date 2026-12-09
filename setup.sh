#!/usr/bin/env bash
# One-command setup for macOS / Linux (and Git Bash on Windows):
#     bash setup.sh
# Creates .venv, installs requirements.txt, runs the self-test. Safe to run again.
set -e
cd "$(dirname "$0")"

echo "[1/3] Python"
PY=""
for c in python3.12 python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Python 3.10 or newer was not found. Install Python 3.12 (https://www.python.org/downloads/) and run this again." >&2
  exit 1
fi
VER="$("$PY" -c 'import sys; print(sys.version.split()[0])')"
echo "      using Python $VER ($PY)"
case "$VER" in 3.12.*) ;; *) echo "      note: results were measured with Python 3.12" ;; esac

echo "[2/3] Installing into .venv (about a minute)"
[ -d .venv ] || "$PY" -m venv .venv
if [ -x .venv/bin/python ]; then VPY=.venv/bin/python; else VPY=.venv/Scripts/python.exe; fi
"$VPY" -m pip install --disable-pip-version-check -q --upgrade pip >/dev/null 2>&1 || true
"$VPY" -m pip install --disable-pip-version-check -q -r requirements.txt

echo "[3/3] Self-test"
"$VPY" review.py --selftest

if [ -n "$ANTHROPIC_API_KEY" ]; then KEY="set: reviews will use Claude"; else KEY="not set: reviews will use rules only (set it to use Claude)"; fi
echo
echo "Ready. ANTHROPIC_API_KEY is $KEY."
echo "Review a collection (one folder per paper):"
echo "    $VPY review.py <collection_dir> --out out/"
echo "Check every citation of the result:"
echo "    $VPY verify_citations.py out/ <collection_dir>"
