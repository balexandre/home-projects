#!/bin/bash
# Rebuild the print files. Needs Node and Chrome/Chromium: CHROME=/path/to/chrome ./build.sh
set -e
cd "$(dirname "$0")"
CHROME=${CHROME:-google-chrome}
node scene.js
P="$(pwd)/build/profile"; O="$(pwd)/../print"; B="$(pwd)/build"
run() { "$CHROME" --headless --disable-gpu --no-first-run --hide-scrollbars --user-data-dir="$P" "$@"; }
run --no-pdf-header-footer --print-to-pdf="$O/panorama-120x30cm.pdf" "file://$B/pdf1.html"
run --no-pdf-header-footer --print-to-pdf="$O/three-panels-40x30cm-each.pdf" "file://$B/pdf3.html"
run --window-size=7088,1772 --force-device-scale-factor=2 --screenshot="$O/panorama-120x30cm-300dpi.png" "file://$B/big.html"
run --window-size=2000,500 --screenshot="$B/../../docs/preview.png" "file://$B/full.html"
