# Deck Design Reference

Concrete values for the course-slide-deck skill. All measurements are inches on a
13.333 × 7.5 canvas unless noted.

## Palette

| Token | Hex | Use |
| --- | --- | --- |
| `INK` | `#0F172A` | Titles, dark slide backgrounds, code panels |
| `INK2` | `#1E293B` | Body text on light backgrounds |
| `MUTED` | `#64748B` | Secondary text, captions |
| `FAINT` | `#94A3B8` | Footer, labels |
| `LINE` | `#E2E8F0` | Hairlines, card borders |
| `SOFT` | `#F8FAFC` | Card fills |
| `ACCENT` | `#326CE5` | Kubernetes blue: kickers, bars, key shapes |
| `ACCENT_DK` | `#1D4ED8` | Accent text on light fills |
| `ACCENT_LT` | `#BFD3FF` | Accent-tinted text on dark backgrounds |
| `TEAL` | `#0D9488` | Second accent (ApiServer alternatives, success) |
| `AMBER` | `#D97706` | Warnings, caveats |
| `PURPLE` | `#7C3AED` | Third accent (scheduler, jobs) |
| `ROSE` | `#E11D48` | Failure states, gotchas |
| `CODE_FG` | `#E2E8F0` | Code text on `INK` |

Tints used for fills: `ACCENT_LT` is also a fill; `TEAL_LT`, `AMBER_LT`,
`PURPLE_LT`, `ROSE_LT` are the 10–15% tints defined in `deck_lib.py`.

## Typography

| Element | Font | Size | Weight |
| --- | --- | --- | --- |
| Deck title | Arial | 48 | Bold |
| Section number | Arial | 104 | Bold |
| Section title | Arial | 42 | Bold |
| Slide title | Arial | 30 (27 at 51+ chars, 24 at 65+) | Bold |
| Kicker | Arial | 10 | Bold, tracking 140 |
| Body bullets | Arial | 18 (14–16 dense) | Regular |
| Sub-bullets | Arial | body − 3 | Regular |
| Card title | Arial | 11–15 | Bold |
| Card body | Arial | 9–11.5 | Regular |
| Footer | Arial | 8.5 | Regular |
| Code | Consolas | 9.5–13 | Regular |
| Table header | Arial | 10 | Bold |

## Geometry

- Slide: `SW = 13.333`, `SH = 7.5`
- Left/right margin: `0.55`; content width `12.2`
- Kicker baseline: `y = 0.38`; title top: `y = 0.64`
- Body area: `y = 1.8` to `6.95`
- Footer rule: `y = 7.16`; footer text: `y = 7.24`
- Section divider: number at `(1.0, 1.35)`, title at `3.35`, blurb at `4.62`,
  topic chips at `5.75`
- Code block padding: `0.24` left/right, `0.20` top; label adds `0.26`

## Rich text

`text()`, `bullets()`, and `_runs()` parse exactly two inline spans:

```text
**bold**      -> bold run
`code`        -> Consolas run, same colour
```

Everything else is literal. There is no italic span; use the `italic=True`
argument on `text()` for whole-line italics.

Bullets accept `str` or `(level, str)` where level `1` is a sub-bullet (`–`).

## Helper signatures

```python
Deck(footer_label=DEFAULT_FOOTER)       # holds prs + 1-based counter + footer
deck.blank()                            # -> (slide, index)
deck.save(path)

content(deck, kicker, title)            # standard slide chrome, returns slide
title_slide(deck, eyebrow, title, subtitle, meta)
section_slide(deck, num, title, blurb, topics)
demo_slide(deck, num, minutes, title, exercise, steps, commands,
           label="DEMO BREAK")
add_notes(slide, text)

bullets(slide, x, y, w, h, items, size=18, color=INK, gap=9,
        sub_size=None, sub_color=None, line_spacing=1.05)
code_block(slide, x, y, w, h, code, size=13, label=None)
text(slide, x, y, w, h, content, size=18, bold=False, color=INK,
     font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
     line_spacing=None, italic=False, spc=None)
stmt(slide, text, y=2.35, size=34, width=11.2, sub=None)

rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0,
     shape=MSO_SHAPE.RECTANGLE, radius=None)
card(slide, x, y, w, h, title, sub="", fill=SOFT, border=LINE, ...)
pill(slide, x, y, w, h, label, fill=SOFT, color=INK, size=11, border=None)
arrow_right(slide, x, y, w, h=0.3, color=MUTED)
arrow_down(slide, x, y, w=0.3, h=0.4, color=MUTED)
num_badge(slide, x, y, d, n, fill=ACCENT, color=WHITE, size=14)
timeline(slide, events, y_mid=3.75, x0=1.6, x1=11.75)   # events: (year, label, sub)
table(slide, x, y, w, rows, col_widths, row_h=0.42, size=10.5)
```

## Diagram recipes

These coordinates produced clean slides and are good starting points.

### Demo / exercise break (Modules 0 and 1)

- Full-bleed `INK`; accent bar `0.22` wide; decorative ring at
  `(SW - 3.4, -1.4, 4.0, 4.0)`.
- Kicker `(0.85, 0.85)`; title `(0.85, 1.25, 11.4, 1.0)` at 36 pt.
- Exercise path `(0.87, 2.28)` in Consolas 10.5, `FAINT`.
- Steps `(0.9, 2.85, 6.7, 3.55)` at 14.5 pt white; `sub_color=ACCENT_LT`.
- Terminal panel `(7.9, 2.8, 4.7, 3.5)` fill `INK2`; label at `2.98`;
  commands at `3.35`, 9.5 pt mono, `CODE_FG`.
- Pause badge `(0.9, 6.55, 2.5, 0.4)` fill `ACCENT`.
- `label="DEMO BREAK"` is the default; pass `"EXERCISE BREAK"` for a hands-on lab.

### kind-in-Docker diagram (slide 20)

- Docker panel `(2.95, 1.95, 9.8, 4.35)`; label at `(3.15, 2.08)`.
- Control-plane card `(3.15, 2.5, 3.35, 3.45)`; seven pills `w=2.95`, `h=0.3`,
  starting `y=3.2`, step `0.36`.
- Worker cards `(6.7, 2.5, 2.8, 3.45)` and `(9.7, 2.5, 2.8, 3.45)`; three
  component pills each; three pod squares at `y=4.68`.
- `kubectl` box `(0.55, 2.65, 1.9, 0.95)`; connector arrow
  `(2.48, 2.95, 0.4, 0.28)`.
- Bottom caption at `y=6.45`.

### Cluster topology (slide 36)

- Control plane panel: `(0.55, 1.85, 4.1, 4.55)` fill `INK`
- Four pills inside: `x=0.82`, `w=3.55`, `h=0.55`, starting `y=2.4`, step `0.68`
- Worker cards: `w=2.45`, `h=4.55`, starting `x=5.55`, step `2.6`
- Connector arrow: `(4.875, 4.0, 0.45, 0.3)` in `ACCENT`

### Request journey (slide 27)

- `kubectl` box `(0.55, 2.3, 2.3, 1.15)`
- API server `(3.75, 1.95, 3.0, 1.85)` fill `ACCENT_LT`, border `ACCENT`
- etcd `(7.6, 2.35, 2.5, 1.1)` fill `TEAL_LT`
- Watch arrow down at `x=5.1`, `y=4.35, h=0.45`
- Watchers: `y=4.9, h=0.95`; `kube-scheduler (3.4, w=2.0)`,
  `controllers (5.55, w=2.0)`, `kubelet (7.7, w=1.9)`
- Raw request line: code block `(0.55, 5.85, 12.2, 0.95)` at 9.5 pt

### End-to-end apply flow (slide 39)

- Two columns `x=0.55` and `x=6.8`; four rows each
- Row top `y = 1.8 + 1.22 * row`; badge `0.44`; text box width `5.55`

### Pod lifecycle (slide 44)

- Four pills `w=2.5, h=1.05, y=2.0` at `x = 0.55, 3.75, 6.95, 10.15`
- Arrows between pills at `y=2.4, w=0.45, h=0.25`
- Detail panels `(0.55, 3.75, 5.9, 2.5)` and `(6.85, 3.75, 5.9, 2.5)`

### Rolling update (slide 56)

- Three panels `w=3.4, h=2.5, y=2.3` at `x = 0.75, 4.9, 9.05`
- Pod squares `0.82 × 0.82` at `y=2.75`, step `0.98`, inset `0.35`
- Panel arrows at `y=3.25, w=0.55, h=0.3`

## Rendering and fonts

LibreOffice substitutes Consolas with JetBrains Mono Nerd Font, which is wider
than Consolas. A line that fits the rendered PNG will therefore fit PowerPoint.
Use the render as the conservative check; never compress type below 9 pt to make
something fit — split the content instead.

## QA thresholds

`scripts/check_layout.py` fails on any word outside the page and on any text pair
whose intersection exceeds 35% of the smaller box. Edge proximity warning
threshold is 6 pt. Speaker notes are required on every slide when `--pptx` is
passed.
