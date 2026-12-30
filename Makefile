.PHONY: venv install data notebooks figures test reproduce clean

PYTHON ?= python3.11
VENV := .venv
BIN := $(VENV)/bin

venv:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install -U pip

install: venv
	$(BIN)/pip install -e ".[dev]"
	$(BIN)/python -m ipykernel install --user --name quant-math --display-name "quant-math"

data:
	$(BIN)/python scripts/download_data.py

notebooks:
	$(BIN)/python scripts/build_notebooks.py
	$(BIN)/jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb

figures:
	$(BIN)/python scripts/make_figures.py

test:
	$(BIN)/pytest -q
	$(BIN)/python scripts/check_exercise.py --solutions

check:
	$(BIN)/python scripts/check_exercise.py

reproduce: data figures test

clean:
	rm -rf .pytest_cache .ruff_cache src/*.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
