---
name: course-slide-deck
description: Build and verify 16:9 course slide decks with python-pptx using this repository's design system (theme, slide chrome, rich text, code blocks, diagrams, speaker notes). Use when adding or editing slides, creating a new module deck, restyling an existing deck, or rendering and QA-ing .pptx output in the Kubernetes course repo.
---

# Course Slide Deck Builder

How to author, build, and verify the course decks in this repository. This is the
exact process that produced `slides/kubernetes-module-1.pptx` (63 slides).

The deck is **generated from Python**. `src/deck_lib.py` is the design system;
`src/build_deck.py` is the content. Never hand-edit the `.pptx` — edit the source
and rebuild.

## Non-negotiables

1. **Source of truth is code.** All changes go into `src/`, then
   `python src/build_deck.py` regenerates `slides/kubernetes-module-1.pptx`.
2. **Every slide has speaker notes.** Notes are teaching guidance (60–140 words),
   not a transcript: analogies, likely student questions, transition cues.
3. **16:9, Arial, Consolas.** Arial is metric-compatible with Liberation Sans, so
   LibreOffice previews match PowerPoint. Do not introduce other fonts.
4. **Content accuracy beats polish.** Dates, version numbers, and defaults must be
   correct. If unsure, check the Kubernetes docs or drop the claim.
5. **QA before commit.** Render, run the layout checker, and visually inspect a
   sample. A deck that "looks fine in the XML" is not done.

## Quick start

```bash
cd <repo root>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/build_deck.py

# render to PDF + PNG for inspection
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    slides/kubernetes-module-1.pptx renders

# structural QA: off-page text, text-on-text collisions, missing notes
python .agents/skills/course-slide-deck/scripts/check_layout.py \
    renders/kubernetes-module-1.pdf --pptx slides/kubernetes-module-1.pptx
```

Then open 3–5 PNGs from `renders/` (cover, a timeline, a diagram, a code slide,
a table) and check them by eye.

## Repository map

| Path | Role |
| --- | --- |
| `src/deck_lib.py` | Theme, palette, text/bullet/code helpers, chrome, diagram primitives, tables |
| `src/build_deck.py` | All Module 1 content, slide by slide, with speaker notes |
| `slides/*.pptx` | Generated decks (committed for distribution) |
| `renders/` | PDF/PNG previews (gitignored, rebuildable) |
| `AGENTS.md` | Repo context and contributor guardrails |

## Workflow: add or edit a slide

1. **Open the right part of `src/build_deck.py`.** Slides are grouped by course
   part (`PART 0` … `CLOSE`) with numbered comments.
2. **Pick an archetype** (see below) and copy the nearest existing slide.
3. **Keep the chrome consistent.** Use `content(deck, kicker, title)` for every
   normal slide; it draws the accent bar, kicker, title, and footer.
4. **Write in the `**bold**` / `` `code` `` micro-format.** The parser supports
   those two spans only. Single-asterisk emphasis renders literally — never use it.
5. **Add notes.** `add_notes(slide, "...")` immediately after building the slide.
6. **Respect the layout budget** (see `reference.md`): 5–6 bullets at 14–18 pt,
   ≤18 code lines at 10–13 pt, ≤74 characters per code line.
7. **Rebuild, render, check, inspect.** Fix and repeat.
8. **Commit source + regenerated `.pptx` together.**

## Slide archetypes

| Archetype | How to build |
| --- | --- |
| Title | `title_slide(deck, eyebrow, title, subtitle, meta)` |
| Section divider | `section_slide(deck, num, title, blurb, topics)` |
| Content | `s = content(deck, kicker, title)` then `bullets(s, ...)` |
| Code | `code_block(s, x, y, w, h, code, size, label)` on a content slide |
| Big statement | `stmt(s, text, y, size)` |
| Table | `table(s, x, y, w, rows, col_widths, row_h)` |
| Diagram | Compose `rect`, `card`, `pill`, `arrow_right`, `num_badge`, `timeline` |

Keep one idea per slide. If a slide needs two visuals plus bullets, split it.

## Workflow: a new module

1. Create `src/build_module2.py` (copy the structure of `build_deck.py`).
2. Change `OUT` to `slides/kubernetes-module-2.pptx` and update the title slide.
3. Reuse the same kickers/part structure and the same QA gate.
4. Update `README.md` (outline + status) and `AGENTS.md` (status/roadmap).
5. Keep the deck in the same visual language — do not fork the theme.

## Verification gate

Run both scripts, then look at images:

```bash
bash .agents/skills/course-slide-deck/scripts/render_deck.sh slides/kubernetes-module-1.pptx renders
python .agents/skills/course-slide-deck/scripts/check_layout.py \
    renders/kubernetes-module-1.pdf --pptx slides/kubernetes-module-1.pptx
```

Pass criteria:

- **0** off-page words
- **0** overlapping text pairs
- **0** slides without speaker notes
- Visual inspection finds no clipped labels, cramped cards, or broken diagrams

The checker cannot see shape boundaries, so it cannot catch text spilling past a
card border — that is what the visual sample is for.

## Known pitfalls

- **Single asterisks** in content strings render literally. Use `**bold**`.
- **Consolas substitutes to JetBrains Mono** in LibreOffice, which is wider. If
  code fits in the render, it fits in PowerPoint. Do not "fix" this by shrinking
  fonts blindly.
- **Footers are drawn at 7.16 in.** Body content must end above ~6.95 in.
- **Long titles** shrink at 50 and 64 characters; keep titles under ~60.
- **Table rows** are fixed height; keep cell text to two short lines.
- **`card()` centers its title**; for multi-line body text, draw a `rect` and use
  `text()` directly instead.

## Reference

Palette values, typography scale, exact coordinates, helper signatures, and
diagram recipes are in [reference.md](reference.md).
