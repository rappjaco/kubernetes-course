# AGENTS.md

Context for AI agents and human contributors working in this repository.

## What this project is

Teaching materials for a beginner-friendly Kubernetes course. Two modules are
generated from Python:

- **Module 0 — Containers with Docker**: a 35-slide primer with six demo breaks
  and six labs, including WSL 2, Ubuntu, and Docker Engine installation.
- **Module 1 — Kubernetes, From the Ground Up: The API, the Node, and the Core
  Objects**: a 75-slide deck, history-first and API-first.

Module 0 covers the container floor: what a container is, how Linux namespaces,
cgroups, and filesystems make it work, and the Docker workflow to know before
Kubernetes. Module 1 starts with the 40-year road from `chroot` to Docker, the
orchestration wars, and Borg/Omega, then builds the mental model: the API stores
desired state, controllers reconcile it, nodes execute it. Core resources come
last, as vocabulary the model already explains.

**Audience:** complete beginners. Module 0 explains containers from zero;
Module 1 recaps the mental model but assumes no cluster experience. Tone is
technical but plain — no marketing language.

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
7. **Labs assume Ubuntu on WSL 2.** Use Docker Engine inside Ubuntu, not Docker
   Desktop. Do not add instructions for other distributions or macOS. Label
   PowerShell steps, and keep files under `/home`, not `/mnt/c`.
8. **Demos and exercises stay in sync.** Every `demo_slide` names a real file
   under that module's `exercises/`. A command change lands in the slide notes,
   the exercise, and the regenerated deck together.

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
python modules/00-containers-with-docker/build.py
python modules/01-kubernetes-from-the-ground-up/build.py
bash .agents/skills/course-slide-deck/scripts/render_deck.sh \
    modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx renders
python .agents/skills/course-slide-deck/scripts/check_layout.py \
    renders/kubernetes-module-0-containers.pdf \
    --pptx modules/00-containers-with-docker/slides/kubernetes-module-0-containers.pptx
```

`make render` and `make check` run the same steps for every deck.

## Repository map

| Path | Purpose |
| --- | --- |
| `Makefile` | Build and QA entry points: `setup`, `deck`, `render`, `check`, `qa`, `clean` |
| `src/deck_lib.py` | Design system: palette, richtext, bullets, code blocks, slide chrome, diagrams, tables |
| `modules/<NN>-<slug>/build.py` | One module's content and speaker notes, slide by slide |
| `modules/<NN>-<slug>/slides/*.pptx` | Generated decks (committed for distribution) |
| `modules/<NN>-<slug>/exercises/` | Hands-on labs matched to demo breaks (optional) |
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

- `Deck(footer_label=...)` wraps `python-pptx`, holds a 1-based slide counter,
  sets the module label in the footer, and saves the file.
- `content(deck, kicker, title)` draws the standard chrome: left accent bar,
  uppercase kicker, title, footer. Most slides start here.
- `title_slide()` and `section_slide()` are the dark full-bleed variants.
- `demo_slide()` is the dark break variant: number, time, exercise path, steps,
  and a terminal panel. Use it to pause teaching and run a lab. Pass
  `label="EXERCISE BREAK"` for a hands-on lab; the default is `DEMO BREAK`.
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

- Module 0 kickers: `PART 0 · WHY CONTAINERS`, `LAB SETUP · WSL 2`, `PART 1 · THE OPERATING SYSTEM`,
  `PART 2 · DOCKER IN PRACTICE`, `CLOSE`. Section numbers `00`–`02`.
- Module 1 kickers: `PART 0 · FOUNDATIONS`, `PART 1 · THE KUBERNETES API`,
  `PART 2 · NODES & CONTROL PLANE`, `PART 3 · CORE RESOURCES`, `CLOSE`.
  Section numbers `00`–`03`.
- **Teach → demo rhythm:** after each major teaching block, insert a
  `demo_slide` tied to a file under `modules/<module>/exercises/`. The break
  pauses the lecture, points at the lab, and shows the terminal commands.
  Module 0 uses six demo breaks (00–05); Module 1 uses six `EXERCISE BREAK` slides (setup, then five kind labs)
  around the kind cluster.
- **Acronyms (every module's deck):** spell each one out on first sight. Add
  new ones to `ACRONYMS` in `src/deck_lib.py`; the footer key, the appendix
  slides, and the clickable links with a Back button are generated from it.
  Exercises spell an acronym out in brackets at its first mention.
- **Projects and tools (every module's deck):** end with an appendix linking
  the key projects and tools the module names. Add any new one to `PROJECTS`
  in `src/deck_lib.py` with a short description and its official URL.
- Every `build.py` finishes with these three calls, in this order, after the
  last content slide and before `deck.save(OUT)`:
  `add_acronym_keys(deck)`, `add_acronym_appendix(deck)`,
  `add_project_appendix(deck, [...])`.
- **Labelled output in exercises (every module):** each command run to look at
  something (`get`, `describe`, `logs`, `ps`, `curl`, `--version`, and the
  like) starts with a label on the same line, so students can tell outputs
  apart: `echo "--- NODES ---"; kubectl get nodes`. Commands that only set up,
  change, or clean up need no label, and neither does `watch`.
- To follow changing state, use `watch kubectl get ...`, not `-w`, and give it
  a code block of its own.
- Each concept slide makes one point. If a slide needs two diagrams plus
  bullets, split it.
- Code samples are illustrative and short; do not paste multi-screen manifests.
- When a fact has a date or version (e.g. CRI in 1.5, dockershim removed in
  1.24), verify it before publishing.

## QA gate

Pass criteria for `check_layout.py`:

- 0 off-page words
- 0 overlapping text pairs
- speaker notes on every slide (35/35 Module 0, 75/75 Module 1)
- Edge warnings reviewed (they are usually the footer and are expected)

Then open 3–5 rendered PNGs and inspect them: cover, a demo break, a diagram, a
code slide, a table. Look for clipped labels, cramped cards, broken arrows, and
code that spills past its panel. The automated checker cannot see shape borders.

## The deck-building skill

`.agents/skills/course-slide-deck/SKILL.md` captures this workflow for agents.
If the pipeline changes — new helper, new QA step, new font — update the skill
and `reference.md` in the same commit. The skill is project-scoped, so it is
visible to every agent working in this repository.

## Status and roadmap

- Module 0: complete (35 slides, six demo breaks, six labs in
  `modules/00-containers-with-docker/`).
- Module 1: complete (75 slides, six exercise breaks, six labs in
  `modules/01-kubernetes-from-the-ground-up/exercises/`).
- Next: deeper Module 1 labs (more failure scenarios and manifests), then
  Module 2 in `modules/02-workloads-in-depth/` (StatefulSets,
  Ingress/NetworkPolicy, storage, RBAC, observability).
- Not yet decided: license, PDF handout export, per-module release artifacts.
