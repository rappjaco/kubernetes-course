# Course deck build and QA.
#
#   make            list targets
#   make setup      create .venv and install dependencies
#   make deck       rebuild slides/kubernetes-module-1.pptx
#   make render     render PDF + PNG previews into renders/
#   make check      structural layout and speaker-notes QA
#   make qa         deck + render + check (full gate)
#   make clean      remove rendered previews

PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)

DECK    := slides/kubernetes-module-1.pptx
RENDERS := renders
BASE    := kubernetes-module-1
PDF     := $(RENDERS)/$(BASE).pdf
SKILL   := .agents/skills/course-slide-deck

.DEFAULT_GOAL := help

.PHONY: help setup deck render check qa clean

help:
	@echo "Targets:"
	@echo "  make setup    Create .venv and install dependencies"
	@echo "  make deck     Rebuild $(DECK) from src/"
	@echo "  make render   Render PDF + PNG previews into $(RENDERS)/"
	@echo "  make check    Run layout and speaker-notes QA"
	@echo "  make qa       deck + render + check (full gate)"
	@echo "  make clean    Remove rendered previews"

setup:
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

deck:
	@$(PYTHON) -c "import pptx" 2>/dev/null || \
		(echo "python-pptx is not installed. Run 'make setup' first." >&2; exit 1)
	$(PYTHON) src/build_deck.py

$(PDF): $(DECK)
	bash $(SKILL)/scripts/render_deck.sh $(DECK) $(RENDERS)

render: $(PDF)
	@echo "Rendered: $(PDF)"

check: $(PDF)
	$(PYTHON) $(SKILL)/scripts/check_layout.py $(PDF) --pptx $(DECK)

qa: deck render check

clean:
	rm -rf $(RENDERS)
