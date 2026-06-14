# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install the package and dev dependencies (run once after cloning)
pip install -e ".[dev]"

# Run all tests
pytest tests/ -v

# Run a single test
pytest tests/test_reader.py::test_filter_by_keyword -v

# Run the example script (from the project root)
python examples/members_example.py
```

## Architecture

The package lives in `src/csvtoolkit/` (src-layout — prevents importing the un-installed source).

- `src/csvtoolkit/reader.py` — the single `CSVReader` class; all public API lives here
- `src/csvtoolkit/__init__.py` — re-exports `CSVReader` and sets `__version__`
- `tests/test_reader.py` — pytest tests; fixtures use `tmp_path` and build CSV content in-memory, not from `members.csv`
- `examples/members_example.py` — runnable demo against `members.csv`
- `members.csv` — 1,000-row sample dataset (id, first_name, last_name, email, gender, ip_address)

## Key design decisions

- `CSVReader` streams the file on each method call; nothing is held in memory between calls (except `headers`, which is cached after first access).
- All CSV values are `str`. The `filter`/`find` methods coerce keyword argument values via `str()` so callers can pass integers without quoting them.
- Zero external dependencies — only `csv` and `json` from the standard library.
- Version is hardcoded in `__init__.py` and `pyproject.toml`; bump both when releasing.
