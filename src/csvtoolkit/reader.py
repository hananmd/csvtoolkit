from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Union


class CSVReader:
    """Read, filter, and query any CSV file with no external dependencies.

    Args:
        path: Path to the CSV file.
        encoding: File encoding. Defaults to ``"utf-8"``.

    Example::

        from csvtoolkit import CSVReader

        reader = CSVReader("data.csv")
        for row in reader:
            print(row["name"])
    """

    def __init__(self, path: Union[str, Path], encoding: str = "utf-8") -> None:
        self._path = Path(path)
        self._encoding = encoding
        self._headers: Optional[List[str]] = None

    # ------------------------------------------------------------------
    # Core iteration
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[Dict[str, str]]:
        with open(self._path, newline="", encoding=self._encoding) as f:
            yield from csv.DictReader(f)

    def __repr__(self) -> str:
        return f"CSVReader({str(self._path)!r})"

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    @property
    def headers(self) -> List[str]:
        """Column names as they appear in the CSV header row.

        The file is opened once on first access and the result is cached.
        """
        if self._headers is None:
            with open(self._path, newline="", encoding=self._encoding) as f:
                reader = csv.DictReader(f)
                self._headers = list(reader.fieldnames or [])
        return self._headers

    # ------------------------------------------------------------------
    # Bulk reads
    # ------------------------------------------------------------------

    def all(self) -> List[Dict[str, str]]:
        """Return every row as a list of dicts.

        All values are strings, exactly as they appear in the file.
        """
        return list(self)

    def count(self) -> int:
        """Return the number of data rows (header not counted)."""
        return sum(1 for _ in self)

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------

    def filter(
        self,
        predicate: Optional[Callable[[Dict[str, str]], bool]] = None,
        **kwargs: Any,
    ) -> List[Dict[str, str]]:
        """Return rows that satisfy all supplied conditions.

        Conditions can be a callable *predicate*, keyword equality matches,
        or both — all conditions must be true for a row to be included.

        CSV values are always strings, so keyword values are compared after
        calling ``str()`` on them (e.g. ``id=1`` matches the string ``"1"``).

        Args:
            predicate: A callable that receives a row dict and returns ``True``
                to keep the row, ``False`` to discard it.
            **kwargs: Column-name/value pairs that must all match exactly.

        Returns:
            A list of matching row dicts.

        Examples::

            # Equality match on one column
            reader.filter(gender="Female")

            # Lambda predicate
            reader.filter(lambda r: r["last_name"].startswith("A"))

            # Both at once
            reader.filter(lambda r: int(r["id"]) < 50, gender="Male")
        """
        results = []
        for row in self:
            if predicate is not None and not predicate(row):
                continue
            if any(row.get(k) != str(v) for k, v in kwargs.items()):
                continue
            results.append(row)
        return results

    def find(
        self,
        predicate: Optional[Callable[[Dict[str, str]], bool]] = None,
        **kwargs: Any,
    ) -> Optional[Dict[str, str]]:
        """Return the first row that satisfies all supplied conditions.

        Accepts the same arguments as :meth:`filter`.

        Returns:
            The first matching row dict, or ``None`` if nothing matched.

        Example::

            row = reader.find(id="42")
        """
        for row in self:
            if predicate is not None and not predicate(row):
                continue
            if any(row.get(k) != str(v) for k, v in kwargs.items()):
                continue
            return row
        return None

    # ------------------------------------------------------------------
    # Projection
    # ------------------------------------------------------------------

    def select(self, *fields: str) -> List[Dict[str, str]]:
        """Return only the specified columns from every row.

        Columns that do not exist in the file are silently omitted from each
        result dict rather than raising an error.

        Args:
            *fields: Column names to keep.

        Returns:
            A list of dicts containing only the requested fields.

        Example::

            names = reader.select("first_name", "last_name")
            # [{"first_name": "Alice", "last_name": "Smith"}, ...]
        """
        return [{f: row[f] for f in fields if f in row} for row in self]

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def to_json(self, indent: Optional[int] = 2) -> str:
        """Serialize all rows to a JSON string.

        Args:
            indent: Indentation level for pretty-printing. Pass ``None`` for
                compact (single-line) output.

        Returns:
            A JSON string representing a list of row objects.

        Example::

            print(reader.to_json())
            # [
            #   {"id": "1", "first_name": "Alice", ...},
            #   ...
            # ]
        """
        return json.dumps(self.all(), indent=indent)
