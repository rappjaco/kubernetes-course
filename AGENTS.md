# AGENTS.md

Context for AI agents and human contributors working in this repository.

## What this project is

Teaching materials for a beginner-friendly Kubernetes course. Module 1 —
*Kubernetes, From the Ground Up: The API, the Node, and the Core Objects* — is a
63-slide deck with speaker notes, generated from Python.

The module is **history-first and API-first**. It starts with the 40-year road
from `chroot` to Docker, the orchestration wars, and Borg/Omega, then builds the
mental model: the API stores desired state, controllers reconcile it, nodes
execute it. Core resources come last, as vocabulary the model already explains.

**Audience:** complete beginners. Containers are explained from zero; no cluster
experience is assumed. Tone is technical but plain — no marketing language.

## Ground rules

1. **The `.pptx` is a build artifact.** Edit the module's `build.py` (or
   `src/deck_lib.py`), then rebuild with `make deck`. Never hand-edit slides.
2. **Every slide has speaker notes.** Notes are teaching guidance (60–140
   words): analogies, likely questions, transitions. Not a script.
3. **Accuracy beats polish.** Dates, version numbers, defaults, and API names
   must be right. If a claim cannot be verified, cut it or hedge it explicitly.
4. **Run the QA gate before committing** (below). "Looks fine in the XML" is not
   verification.
5. **Commit the source and the regenerated deck together.** A content change and
   its `.pptx` must land in the same commit.
6. **Keep the structure.** Every part gets a divider; every section ends by
   returning to the three-sentence mental model.

## Commands

```bash
make setup     # one-time: create .venv and install dependencies
make deck      # rebuild every deck under modules/*/slides/
make render    # PDF + PNG previews in renders/ (LibreOffice + poppler)
make check     # structural QA + speaker-notes coverage, per deck
make qa        # deck + render + check, the full gate
```

Raw commands, if `make` is unavailable:

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python modules/01-kubernetes-from-the-ground-up/build.py
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx renders
python .agents/skills/course-slide-deck/scripts/check_layout.py \
    renders/kubernetes-module-1.pdf \
    --pptx modules/01-kubernetes-from-the-ground-up/slides/kubernetes-module-1.pptx
```

## Repository map

| Path | Purpose |
| --- | --- |
| `Makefile` | Build and QA entry points: `setup`, `deck`, `render`, `check`, `qa`, `clean` |
| `src/deck_lib.py` | Design system: palette, richtext, bullets, code blocks, slide chrome, diagrams, tables |
| `modules/<NN>-<slug>/build.py` | One module's content and speaker notes, slide by slide |
| `modules/<NN>-<slug>/slides/*.pptx` | Generated decks (committed for distribution) |
| `renders/` | PDF/PNG previews (gitignored, rebuildable) |
| `.agents/skills/course-slide-deck/` | Reusable deck-building skill: process, reference, scripts |
| `README.md` | Public-facing course outline and build instructions |

## How the deck is built

Each module folder holds its generator and its generated deck:

- `modules/<NN>-<slug>/build.py` — content and assembly; adds `src/` to
  `sys.path` so it can import the shared `deck_lib`.
- `modules/<NN>-<slug>/slides/<name>.pptx` — the built deck, committed.
- `make deck` discovers every `modules/*/build.py`; `make render` and
  `make check` operate on every `modules/*/slides/*.pptx`.

The design system is shared across modules:

- `Deck` wraps `python-pptx`, holds a 1-based slide counter, and saves the file.
- `content(deck, kicker, title)` draws the standard chrome: left accent bar,
  uppercase kicker, title, footer. Most slides start here.
- `title_slide()` and `section_slide()` are the dark full-bleed variants.
- Rich text supports exactly two inline spans: `**bold**` and `` `code` ``.
  Single-asterisk emphasis is **not** parsed and will render literally.
- `code_block()` draws a dark rounded panel with muted comment lines (`# ...`)
  and accent-coloured shell prompts (`$ ...`).
- Diagram primitives: `rect`, `card`, `pill`, `arrow_right`, `arrow_down`,
  `num_badge`, `timeline`, `table`.

## Layout invariants

- Slide size: 13.333 × 7.5 in (16:9).
- Fonts: Arial for everything, Consolas for code. Nothing else.
- Body area: `y` from 1.8 to 6.95. The footer rule is at 7.16 in.
- Titles: 30 pt, auto-shrink at 50 and 64 characters; keep under ~60.
- Bullets: 5–6 per slide at 14–18 pt; sub-bullets 3 pt smaller.
- Code: ≤ 18 lines at 10–13 pt; ≤ 74 characters per line.
- Palette and full coordinates: `.agents/skills/course-slide-deck/reference.md`.

## Content conventions

- Part kickers: `PART 0 · FOUNDATIONS`, `PART 1 · THE KUBERNETES API`,
  `PART 2 · NODES & CONTROL PLANE`, `PART 3 · CORE RESOURCES`, `CLOSE`.
- Section numbers: `00`–`03`, drawn on dark dividers with topic chips.
- Each concept slide makes one point. If a slide needs two diagrams plus
  bullets, split it.
- Code samples are illustrative and short; do not paste multi-screen manifests.
- When a fact has a date or version (e.g. CRI in 1.5, dockershim removed in
  1.24), verify it before publishing.

## QA gate

Pass criteria for `check_layout.py`:

- 0 off-page words
- 0 overlapping text pairs
- 63/63 slides with speaker notes
- Edge warnings reviewed (they are usually the footer and are expected)

Then open 3–5 rendered PNGs and inspect them: cover, a timeline, a diagram, a
code slide, a table. Look for clipped labels, cramped cards, broken arrows, and
code that spills past its panel. The automated checker cannot see shape borders.

## The deck-building skill

`.agents/skills/course-slide-deck/SKILL.md` captures this workflow for agents.
If the pipeline changes — new helper, new QA step, new font — update the skill
and `reference.md` in the same commit. The skill is project-scoped, so it is
visible to every agent working in this repository.

## Status and roadmap

- Module 1: complete (63 slides, deck in
  `modules/01-kubernetes-from-the-ground-up/slides/`).
- Next: Module 1 labs (kubectl exercises, manifests, failure scenarios), then
  Module 2 in `modules/02-workloads-in-depth/` (StatefulSets,
  Ingress/NetworkPolicy, storage, RBAC, observability).
- Not yet decided: license, PDF handout export, per-module release artifacts.
