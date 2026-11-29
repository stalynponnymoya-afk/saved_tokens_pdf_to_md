# Contributing

Thanks for helping improve **pdf2md**! 🎉

## Setup

```bash
pip install -e ".[dev]" python-docx
```

```bash
pre-commit install
```

## Workflow

1. Create a branch from `main`.
2. Make your change and add tests. Fixtures are generated in `tests/conftest.py`, so please don't commit binary sample files.
3. Run the full check locally:

   ```bash
   make check
   ```

4. If you changed `scripts/build_notebook.py`, regenerate the notebook with `make notebook`. CI fails if the committed notebook is stale.
5. Add an entry to `CHANGELOG.md` and open a pull request.

## Guidelines

- Keep the public API (`convert`, `convert_many`, `pdf2md.colab`) backwards compatible.
- One converter function per format in `converters.py`. New engines need a test that shows their output quality.
- `convert()` must never raise for a bad input. Report the failure in `ConversionResult.error` instead.
- Code must pass `ruff` and `mypy --strict`.
