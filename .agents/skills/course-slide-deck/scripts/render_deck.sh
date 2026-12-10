#!/usr/bin/env bash
# Render a .pptx deck to PDF and one PNG per slide for visual inspection.
#
# Usage:
#   render_deck.sh <deck.pptx> [output-dir]
#
# Requires LibreOffice (soffice) and poppler (pdftoppm).

set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "usage: $0 <deck.pptx> [output-dir]" >&2
    exit 2
fi

PPTX="$1"
OUT="${2:-renders}"

if [[ ! -f "$PPTX" ]]; then
    echo "error: $PPTX not found" >&2
    exit 1
fi

for cmd in soffice pdftoppm; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "error: $cmd not found (install LibreOffice and poppler)" >&2
        exit 1
    fi
done

mkdir -p "$OUT"
BASE="$(basename "$PPTX" .pptx)"
PDF="$OUT/$BASE.pdf"

rm -f "$PDF" "$OUT"/slide-*.png

soffice --headless --convert-to pdf --outdir "$OUT" "$PPTX" >/dev/null
pdftoppm -png -r 90 "$PDF" "$OUT/slide"

echo "PDF:  $PDF"
echo "PNGs: $OUT/slide-*.png"
