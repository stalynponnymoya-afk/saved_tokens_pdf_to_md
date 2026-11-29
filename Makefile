.PHONY: install lint format typecheck test notebook check clean

install:  ## Install in editable mode with dev tools
	pip install -e ".[dev]" python-docx

lint:
	ruff check .
	ruff format --check .

format:
	ruff check --fix .
	ruff format .

typecheck:
	mypy src

test:
	pytest --cov

notebook:  ## Regenerate the Colab notebook
	python scripts/build_notebook.py

check: lint typecheck test
	python scripts/build_notebook.py --check

clean:
	rm -rf build dist .pytest_cache .mypy_cache .ruff_cache .coverage coverage.xml src/*.egg-info
