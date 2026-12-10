#!/usr/bin/env bash
# Render a .pptx deck to PDF and one PNG per slide for visual inspection.
#
# Usage:
#   render_deck.sh <deck.pptx> [output-dir]
#
# PNGs are prefixed with the deck name, so several modules can share an
# output directory without overwriting each other's previews.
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
PNG_PREFIX="$OUT/$BASE-slide"

rm -f "$PDF" "$PNG_PREFIX"-*.png

soffice --headless --convert-to pdf --outdir "$OUT" "$PPTX" >/dev/null
pdftoppm -png -r 90 "$PDF" "$PNG_PREFIX"

echo "PDF:  $PDF"
echo "PNGs: $PNG_PREFIX-*.png"
