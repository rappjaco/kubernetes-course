# Course deck build and QA.
#
#   make            list targets
#   make setup      create .venv and install dependencies
#   make deck       rebuild every module deck under modules/*/slides/
#   make render     render each deck to PDF + PNG previews in renders/
#   make check      structural layout and speaker-notes QA for every deck
#   make qa         deck + render + check (full gate)
#   make clean      remove rendered previews

PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)

MODULES := $(sort $(wildcard modules/*/build.py))
RENDERS := renders
SKILL   := .agents/skills/course-slide-deck

.DEFAULT_GOAL := help

.PHONY: help setup deck render check qa clean

help:
	@echo "Targets:"
	@echo "  make setup    Create .venv and install dependencies"
	@echo "  make deck     Rebuild every deck under modules/*/slides/"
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
	@set -e; modules='$(MODULES)'; \
	if [ -z "$$modules" ]; then \
		echo "No modules/*/build.py found." >&2; exit 1; \
	fi; \
	for module in $$modules; do \
		echo "==> $$module"; \
		$(PYTHON) "$$module"; \
	done

render: deck
	@set -e; for deck in modules/*/slides/*.pptx; do \
		[ -e "$$deck" ] || continue; \
		echo "==> $$deck"; \
		bash $(SKILL)/scripts/render_deck.sh "$$deck" $(RENDERS); \
	done

check: render
	@set -e; for deck in modules/*/slides/*.pptx; do \
		[ -e "$$deck" ] || continue; \
		base=$$(basename "$$deck" .pptx); \
		pdf=$(RENDERS)/$$base.pdf; \
		echo "==> $$base"; \
		$(PYTHON) $(SKILL)/scripts/check_layout.py "$$pdf" --pptx "$$deck"; \
	done

qa: deck render check

clean:
	rm -rf $(RENDERS)
