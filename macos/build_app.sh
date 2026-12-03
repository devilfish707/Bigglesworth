#!/bin/bash
# Build a standalone Bigglesworth.app (and a .dmg) for the architecture of this Mac
# (Apple Silicon or Intel). The result is in dist/.
# Use another interpreter with: PYTHON=/path/to/python3 macos/build_app.sh
set -e
cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3}"
VENV=.venv-build

if [ ! -x "$VENV/bin/python" ]; then
    "$PYTHON" -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r requirements.txt "pyinstaller>=6"

rm -rf build/Bigglesworth dist/Bigglesworth dist/Bigglesworth.app dist/Bigglesworth.dmg
"$VENV/bin/python" -m PyInstaller --noconfirm --clean --distpath dist --workpath build macos/Bigglesworth.spec

# ad-hoc signature, required to run on Apple Silicon (no Apple developer account needed)
codesign --force --deep --sign - dist/Bigglesworth.app

hdiutil create -volname Bigglesworth -srcfolder dist/Bigglesworth.app -ov -format UDZO dist/Bigglesworth.dmg

echo
echo "Done: dist/Bigglesworth.app and dist/Bigglesworth.dmg"
echo "Since the app is not notarized, the first time right-click it in Finder and choose Open."
