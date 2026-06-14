# csvtoolkit

[![CI](https://github.com/yourusername/csvtoolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/csvtoolkit/actions/workflows/ci.yml)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A lightweight Python toolkit for reading, filtering, and querying CSV files.
No external dependencies — only the Python standard library.

---

## Features

- Iterate, count, and read all rows from any CSV file
- Filter rows by exact field value, a callable predicate, or both
- Find the first matching row
- Project (select) only the columns you need
- Export rows to JSON
- Works with any CSV schema — not tied to a specific column set
- Python 3.8+ compatible

---

## Installation

```bash
pip install git+https://github.com/yourusername/csvtoolkit.git
```

To pin to a specific version, use a tag or commit hash:

```bash
pip install git+https://github.com/yourusername/csvtoolkit.git@v0.1.0
```

---

## Quick Start

```python
from csvtoolkit import CSVReader

reader = CSVReader("people.csv")

# Iterate all rows
for row in reader:
    print(row["name"])

# Filter by field value
females = reader.filter(gender="Female")

# Filter by predicate
long_names = reader.filter(lambda r: len(r["last_name"]) > 8)

# Combine both
results = reader.filter(lambda r: int(r["id"]) < 100, gender="Male")

# First match
row = reader.find(id="42")

# Only certain columns
names = reader.select("first_name", "last_name")

# Export to JSON
json_str = reader.to_json()
```

---

## API Reference

### `CSVReader(path, encoding="utf-8")`

Opens a CSV file for reading. The file is not loaded into memory on construction —
each method opens it on demand, so large files are safe to use.

| Parameter  | Type            | Default    | Description               |
|------------|-----------------|------------|---------------------------|
| `path`     | `str` or `Path` | —          | Path to the CSV file      |
| `encoding` | `str`           | `"utf-8"`  | File encoding             |

```python
reader = CSVReader("data.csv")
reader = CSVReader("/absolute/path/to/data.csv", encoding="latin-1")
```

---

### `reader.headers` → `list[str]`

Returns the column names from the CSV header row. Result is cached after the
first access.

```python
print(reader.headers)
# ['id', 'first_name', 'last_name', 'email', 'gender']
```

---

### `reader.all()` → `list[dict[str, str]]`

Returns every row as a list of dicts. All values are strings exactly as they
appear in the file.

```python
rows = reader.all()
print(rows[0])
# {'id': '1', 'first_name': 'Alice', 'last_name': 'Smith', 'gender': 'Female'}
```

---

### `reader.count()` → `int`

Returns the number of data rows (the header row is not counted).

```python
print(reader.count())  # 1000
```

---

### `reader.filter(predicate=None, **kwargs)` → `list[dict[str, str]]`

Returns all rows that satisfy every supplied condition. A row must pass
**all** conditions to be included.

| Argument    | Type       | Description |
|-------------|------------|-------------|
| `predicate` | `callable` | Receives a row dict; return `True` to keep the row |
| `**kwargs`  | `Any`      | Column-name/value pairs; compared after `str()` coercion |

```python
# Match a single field
reader.filter(gender="Female")

# Predicate
reader.filter(lambda r: r["email"].endswith(".gov"))

# Integer keyword — automatically compared as str
reader.filter(id=1)          # matches id == "1"

# Combine both (all conditions must be true)
reader.filter(lambda r: int(r["id"]) < 50, gender="Male")
```

Returns `[]` when nothing matches.

---

### `reader.find(predicate=None, **kwargs)` → `dict[str, str] | None`

Same as `filter`, but returns only the **first** matching row and stops
reading immediately. Returns `None` when nothing matches.

```python
row = reader.find(id="42")
if row:
    print(row["first_name"])

row = reader.find(lambda r: "@nasa.gov" in r["email"])
```

---

### `reader.select(*fields)` → `list[dict[str, str]]`

Returns every row but with only the specified columns. Fields that do not
exist in the CSV are silently omitted from each result dict.

```python
names = reader.select("first_name", "last_name")
# [{'first_name': 'Alice', 'last_name': 'Smith'}, ...]
```

---

### `reader.to_json(indent=2)` → `str`

Serializes all rows to a JSON string. Pass `indent=None` for compact output.

```python
print(reader.to_json())
# [
#   {
#     "id": "1",
#     "first_name": "Alice",
#     ...
#   },
#   ...
# ]

compact = reader.to_json(indent=None)  # single line
```

---

### Iteration

`CSVReader` is directly iterable — no need to call `.all()` when you only
need to loop once.

```python
for row in reader:
    process(row)
```

---

## Notes

- **All CSV values are strings.** If you need a number, convert it yourself:
  `int(row["id"])`, `float(row["price"])`.
- **`filter` and `find` keyword values** are coerced with `str()` before
  comparison, so `reader.filter(id=1)` and `reader.filter(id="1")` are
  equivalent.
- **Encoding** defaults to `utf-8`. For files created on Windows you may
  need `encoding="utf-8-sig"` (strips the BOM) or `encoding="latin-1"`.
- **Large files** are safe — the file is streamed row-by-row, not loaded
  into memory all at once (except for `.all()` and `.to_json()`).

---

## Examples

See the [`examples/`](examples/) directory for a runnable demo using the
bundled `members.csv` dataset:

```bash
python examples/members_example.py
```

---

## Development

```bash
# Clone and install in editable mode with dev dependencies
git clone https://github.com/yourusername/csvtoolkit.git
cd csvtoolkit
pip install -e ".[dev]"

# Run the test suite
pytest tests/ -v

# Run a single test
pytest tests/test_reader.py::test_filter_by_keyword -v
```

---

## Contributing

1. Fork the repository and create a branch for your change.
2. Add or update tests in `tests/` to cover your change.
3. Open a pull request against `main`.

---

## License

[MIT](LICENSE)
