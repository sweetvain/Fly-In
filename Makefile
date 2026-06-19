PYTHON = python3
MAIN = main.py
MAP ?= maps/easy/01_linear_path.txt
FLAG = --capacity-info

install:
	$(PYTHON) -m pip install -r requirements.txt || true

run:
	$(PYTHON) $(MAIN) $(MAP)

debug:
	$(PYTHON) -m pdb $(MAIN) $(ARGS)

clean:
	rm -rf __pycache__
	rm -rf .mypy_cache
	rm -rf .pytest_cache 

lint:
	mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs .

lint-strict:
	flake8 .
	mypy --strict .

test:
	$(PYTHON) -m pytest tests/

.PHONY: install run debug clean lint lint-strict test