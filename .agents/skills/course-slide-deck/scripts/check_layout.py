#!/usr/bin/env python3
"""Structural layout checks for a rendered course deck.

Usage:
    check_layout.py renders/deck.pdf [--pptx slides/deck.pptx]

Runs ``pdftotext -bbox-layout`` and reports:

- words outside the page canvas (fail)
- overlapping text pairs, i.e. text drawn on text (fail)
- words closer than ``--margin`` points to a page edge (warning)
- slides without speaker notes when ``--pptx`` is supplied (fail)

Exit code 0 when clean, 1 when any failure is found.
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PAGE_RE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">')
WORD_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" '
    r'xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>'
)


def extract_pages(html):
    """Return [(width, height, [(word, (x0, y0, x1, y1)), ...]), ...]."""
    anchors = list(PAGE_RE.finditer(html))
    pages = []
    for i, match in enumerate(anchors):
        end = anchors[i + 1].start() if i + 1 < len(anchors) else len(html)
        body = html[match.end():end]
        words = []
        for word_match in WORD_RE.finditer(body):
            rect = (
                float(word_match.group(1)),
                float(word_match.group(2)),
                float(word_match.group(3)),
                float(word_match.group(4)),
            )
            words.append((word_match.group(5), rect))
        pages.append((float(match.group(1)), float(match.group(2)), words))
    return pages


def area(rect):
    return max(0.0, rect[2] - rect[0]) * max(0.0, rect[3] - rect[1])


def intersection(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return (x1 - x0) * (y1 - y0)


def find_issues(pages, overlap_ratio, margin):
    offpage, overlaps, edges = [], [], []
    for page_no, (width, height, words) in enumerate(pages, start=1):
        for text, rect in words:
            if (rect[0] < -1 or rect[1] < -1
                    or rect[2] > width + 1 or rect[3] > height + 1):
                offpage.append((page_no, text, rect))
            if rect[0] < margin or rect[2] > width - margin:
                edges.append((page_no, text, rect))
        for i in range(len(words)):
            text_a, rect_a = words[i]
            for j in range(i + 1, len(words)):
                text_b, rect_b = words[j]
                overlap = intersection(rect_a, rect_b)
                if overlap <= 0:
                    continue
                smaller = min(area(rect_a), area(rect_b))
                if smaller > 0 and overlap / smaller > overlap_ratio:
                    overlaps.append(
                        (page_no, text_a, text_b, overlap / smaller)
                    )
    return offpage, overlaps, edges


def check_notes(pptx_path):
    try:
        from pptx import Presentation
    except ImportError:
        print("  ! python-pptx not installed; skipping speaker-notes check")
        return None, None
    prs = Presentation(str(pptx_path))
    slides = list(prs.slides)
    missing = []
    for number, slide in enumerate(slides, start=1):
        has_notes = (
            slide.has_notes_slide
            and slide.notes_slide.notes_text_frame.text.strip()
        )
        if not has_notes:
            missing.append(number)
    return missing, len(slides)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", help="rendered PDF of the deck")
    parser.add_argument("--pptx", help="source .pptx for notes coverage")
    parser.add_argument(
        "--overlap", type=float, default=0.35,
        help="overlap area ratio that counts as a collision (default 0.35)",
    )
    parser.add_argument(
        "--margin", type=float, default=6.0,
        help="edge proximity warning in points (default 6)",
    )
    args = parser.parse_args()

    pdf = Path(args.pdf)
    if not pdf.exists():
        print(f"error: {pdf} not found", file=sys.stderr)
        return 2

    with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as tmp:
        html_path = Path(tmp.name)

    try:
        subprocess.run(
            ["pdftotext", "-bbox-layout", str(pdf), str(html_path)],
            check=True,
        )
    except FileNotFoundError:
        print("error: pdftotext not found (install poppler)", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        print(f"error: pdftotext failed ({exc})", file=sys.stderr)
        return 2

    html = html_path.read_text(errors="ignore")
    html_path.unlink(missing_ok=True)

    pages = extract_pages(html)
    offpage, overlaps, edges = find_issues(
        pages, args.overlap, args.margin
    )

    print(f"pages: {len(pages)}")
    print(f"off-page words: {len(offpage)}")
    print(f"overlapping text pairs: {len(overlaps)}")
    print(f"edge-proximity warnings: {len(edges)}")

    for page_no, text, rect in offpage[:20]:
        print(f"  off-page  p{page_no}: {text!r} {tuple(round(v, 1) for v in rect)}")
    for page_no, text_a, text_b, ratio in overlaps[:20]:
        print(f"  overlap   p{page_no}: {text_a!r} / {text_b!r} ({ratio:.0%})")
    for page_no, text, rect in edges[:10]:
        print(f"  near-edge p{page_no}: {text!r} x={rect[0]:.1f}..{rect[2]:.1f}")

    missing = None
    if args.pptx:
        missing, total = check_notes(args.pptx)
        if missing is not None:
            print(f"speaker notes: {total - len(missing)}/{total}")
            for page_no in missing[:20]:
                print(f"  no notes  p{page_no}")

    failed = bool(offpage or overlaps or missing)
    print("FAIL" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
