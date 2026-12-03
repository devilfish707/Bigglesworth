#!/bin/bash
# Run Bigglesworth from source on macOS.
# The first run creates a virtual environment in ".venv" and installs the dependencies.
# Use another interpreter with: PYTHON=/path/to/python3 macos/run.sh
set -e
cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3}"

if ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
    echo "Python 3.8 or newer is required (found: $("$PYTHON" --version 2>&1))."
    echo "Install it from https://www.python.org/downloads/macos/ or with Homebrew (brew install python)."
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    echo "Creating virtual environment..."
    "$PYTHON" -m venv .venv
    .venv/bin/python -m pip install --upgrade pip
fi

if [ ! -f .venv/.requirements-installed ] || [ requirements.txt -nt .venv/.requirements-installed ]; then
    echo "Installing dependencies..."
    .venv/bin/python -m pip install -r requirements.txt
    touch .venv/.requirements-installed
fi

exec .venv/bin/python Bigglesworth.py "$@"
