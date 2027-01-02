---
name: course-slide-deck
description: Build and verify 16:9 course slide decks with python-pptx using this repository's design system (theme, slide chrome, rich text, code blocks, diagrams, speaker notes). Use when adding or editing slides, creating a new module deck, restyling an existing deck, or rendering and QA-ing .pptx output in the Kubernetes course repo.
---

# Course Slide Deck Builder

How to author, build, and verify the course decks in this repository. The
pipeline produced both the Module 0 Docker primer (35 slides, six demo breaks,
six labs) and the Module 1 Kubernetes deck (75 slides, six exercise
breaks, six labs).

The deck is **generated from Python**. `src/deck_lib.py` is the shared design
system; each module's `build.py` is the content. Never hand-edit the `.pptx` —
edit the source and rebuild.

## Course modules

| Module | Deck | Slides | Hands-on |
| --- | --- | --- | --- |
| 00 — Containers with Docker | `modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx` | 35 | `modules/00-containers-with-docker/exercises/` (6 labs) |
| 01 — Kubernetes, From the Ground Up | `modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx` | 75 | `modules/01-kubernetes-from-the-ground-up/exercises/` (6 labs) |

Module 0 uses a **teach → demo** rhythm: three teaching parts and six dark
`demo_slide` breaks. Module 1 is a teaching deck with section dividers and six
`EXERCISE BREAK` slides built around a kind cluster. Both share the same palette,
chrome, typography, and speaker-notes standard.

## Non-negotiables

1. **Source of truth is code.** All changes go into the module's `build.py` (or
   `src/deck_lib.py`), then `make deck` regenerates every module deck.
2. **Every slide has speaker notes.** Notes are teaching guidance (60–140 words),
   not a transcript: analogies, likely student questions, transition cues.
3. **16:9, Arial, Consolas.** Arial is metric-compatible with Liberation Sans, so
   LibreOffice previews match PowerPoint. Do not introduce other fonts.
4. **Content accuracy beats polish.** Dates, version numbers, and defaults must be
   correct. If unsure, check the Kubernetes docs or drop the claim.
5. **QA before commit.** Render, run the layout checker, and visually inspect a
   sample. A deck that "looks fine in the XML" is not done.
6. **Labs run in Ubuntu on WSL 2.** Use Docker Engine inside Ubuntu, not Docker
   Desktop, and label any PowerShell step.
7. **Demos point to real labs.** Every `demo_slide` must name an existing file
   under the module's `exercises/`, and the terminal panel must stay in sync
   with the commands in that file.

## Quick start

```bash
cd <repo root>
make setup      # one-time: .venv + python-pptx
make qa         # build, render, and run the full QA gate
```

Individual targets:

```bash
make deck       # rebuild every deck under modules/*/slides/
make render     # PDF + PNG previews in renders/
make check      # layout and speaker-notes QA, per deck
```

`make` with no arguments lists all targets. The underlying commands are below if
the Makefile is not available.

Then open 3–5 PNGs from `renders/` (cover, a demo break, a diagram, a code
slide, a table) and check them by eye.

## Repository map

| Path | Role |
| --- | --- |
| `src/deck_lib.py` | Theme, palette, text/bullet/code helpers, chrome, diagram primitives, tables |
| `modules/*/build.py` | One module's content, slide by slide, with speaker notes |
| `modules/*/slides/*.pptx` | Generated decks (committed for distribution) |
| `modules/*/exercises/` | Hands-on labs matched to demo breaks (optional) |
| `renders/` | PDF/PNG previews (gitignored, rebuildable) |
| `AGENTS.md` | Repo context and contributor guardrails |

## Workflow: add or edit a slide

1. **Open the right part of the module's `build.py`.** Slides are grouped by
   course part (`PART 0` … `CLOSE`) with numbered comments.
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

Every deck also carries acronym keys, an acronym appendix, and a projects and
tools appendix, and every exercise labels the output of its lookup commands.
See "Content conventions" in `AGENTS.md`.

## Slide archetypes

| Archetype | How to build |
| --- | --- |
| Title | `title_slide(deck, eyebrow, title, subtitle, meta)` |
| Section divider | `section_slide(deck, num, title, blurb, topics)` |
| Content | `s = content(deck, kicker, title)` then `bullets(s, ...)` |
| Demo / exercise break | `demo_slide(deck, num, minutes, title, exercise, steps, commands, label="DEMO BREAK")` |
| Code | `code_block(s, x, y, w, h, code, size, label)` on a content slide |
| Big statement | `stmt(s, text, y, size)` |
| Table | `table(s, x, y, w, rows, col_widths, row_h)` |
| Diagram | Compose `rect`, `card`, `pill`, `arrow_right`, `num_badge`, `timeline` |

Keep one idea per slide. If a slide needs two visuals plus bullets, split it.

## Workflow: a new module

1. Create `modules/NN-<slug>/build.py` and a `slides/` subdirectory.
2. Copy `modules/01-kubernetes-from-the-ground-up/build.py` for a lecture deck,
   or `modules/00-containers-with-docker/build.py` for a teach → demo module.
   Keep the `sys.path` bootstrap that imports `src/deck_lib.py`.
3. Set `Deck(footer_label="<Module name>  ·  Module NN")` and point `OUT` at
   `modules/NN-<slug>/slides/<deck-name>.pptx`.
4. If the module has demo or exercise breaks, create an `exercises/` folder with
   a `README.md` index and one Markdown file per break. Pass each file's path
   and the matching `label` (`"DEMO BREAK"` or `"EXERCISE BREAK"`) to
   `demo_slide(...)`.
5. Update the title slide, content, and speaker notes; reuse the same
   kickers/part structure. Do not fork the theme.
6. Run `make qa`. The `deck`, `render`, and `check` targets discover the new
   module automatically.
7. Update `README.md` (outline + status) and `AGENTS.md` (status/roadmap).

## Verification gate

Run both scripts, then look at images:

```bash
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx renders
python .agents/skills/course-slide-deck/scripts/check_layout.py \
    renders/kubernetes-module-1.pdf \
    --pptx modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx
```

`make qa` runs both steps for every module in one go.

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
- **The footer label defaults to Module 1.** Pass
  `Deck(footer_label="<module>  ·  Module NN")` in every other module.
- **`demo_slide()` draws on a dark `INK` background.** Do not place a
  `code_block()` on it: that panel is also `INK` and disappears. Use the demo
  slide's built-in terminal panel, or draw a lighter `INK2` panel.
- **Long titles** shrink at 50 and 64 characters; keep titles under ~60.
- **Table rows** are fixed height; keep cell text to two short lines.
- **`card()` centers its title**; for multi-line body text, draw a `rect` and use
  `text()` directly instead.

## Reference

Palette values, typography scale, exact coordinates, helper signatures, and
diagram recipes are in [reference.md](reference.md).
