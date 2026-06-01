PYTHON = python3
MAIN = a_maze_ing.py
CONFIG = config.txt

install:
pip install -r requirements.txt

run:
$(PYTHON) $(MAIN) $(CONFIG)

clean:
find . -type d -name "**pycache**" -exec rm -rf {} +
find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:
flake8 .
mypy . 
--warn-return-any 
--warn-unused-ignores 
--ignore-missing-imports 
--disallow-untyped-defs 
--check-untyped-defs

lint-strict:
flake8 .
mypy . --strict

.PHONY: install run debug clean lint lint-strict