#!/usr/bin/env bash
# Preview images outside Windows: Selawik is Microsoft's open font with the metrics of Segoe UI.
# Writes .ref/fonts/segoeui.ttf and seguisb.ttf, which tests/ui.py looks for. Nothing enters the archive.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
(cd "$work" && npm pack --silent @fontsource/selawik@5.2.1 >/dev/null && tar xzf ./*.tgz)
python3 -m pip install -q fonttools brotli
mkdir -p .ref/fonts
python3 - "$work/package/files" .ref/fonts <<'PY'
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
source,target=map(Path,sys.argv[1:])
for weight,name in ((400,'segoeui.ttf'),(600,'seguisb.ttf')):
    font=TTFont(source/f'selawik-latin-{weight}-normal.woff2')
    font.flavor=None
    font.save(target/name)
PY
# Marcellus (SIL Open Font License) stands in for the letters of the game in the Sanctuary windows.
curl -fsSL -o .ref/fonts/Marcellus-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/marcellus/Marcellus-Regular.ttf || echo "Marcellus unavailable, Selawik is used instead"
echo "Preview fonts ready in .ref/fonts"
