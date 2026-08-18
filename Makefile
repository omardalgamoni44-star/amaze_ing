PYTHON = python3
PIP = pip3
CONFIG = config.txt

.PHONY: install run debug clean lint lint-strict

install:
	$(PIP) install -e .

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

build:
	$(PYTHON) -m build

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	rm -rf __pycache__
	rm -rf mazegen/__pycache__
	rm -rf .mypy_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs


lint-strict:
	flake8 .
	mypy . --strict