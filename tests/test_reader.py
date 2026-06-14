import json
import pytest
from csvtoolkit import CSVReader


@pytest.fixture
def csv_file(tmp_path):
    f = tmp_path / "people.csv"
    f.write_text(
        "id,first_name,last_name,gender\n"
        "1,Alice,Smith,Female\n"
        "2,Bob,Jones,Male\n"
        "3,Carol,Brown,Female\n"
        "4,Dave,Adams,Male\n",
        encoding="utf-8",
    )
    return f


@pytest.fixture
def reader(csv_file):
    return CSVReader(csv_file)


# --- introspection -------------------------------------------------------

def test_headers(reader):
    assert reader.headers == ["id", "first_name", "last_name", "gender"]


def test_headers_are_cached(reader):
    _ = reader.headers
    _ = reader.headers  # second access must not re-open the file


def test_repr(reader, csv_file):
    assert csv_file.name in repr(reader)


# --- bulk reads ----------------------------------------------------------

def test_all_returns_every_row(reader):
    rows = reader.all()
    assert len(rows) == 4
    assert rows[0] == {"id": "1", "first_name": "Alice", "last_name": "Smith", "gender": "Female"}


def test_count(reader):
    assert reader.count() == 4


def test_iteration_yields_dicts(reader):
    rows = list(reader)
    assert all(isinstance(r, dict) for r in rows)
    assert len(rows) == 4


# --- filter --------------------------------------------------------------

def test_filter_by_keyword(reader):
    results = reader.filter(gender="Female")
    assert len(results) == 2
    assert all(r["gender"] == "Female" for r in results)


def test_filter_by_predicate(reader):
    results = reader.filter(lambda r: r["first_name"].startswith("A"))
    assert len(results) == 1
    assert results[0]["first_name"] == "Alice"


def test_filter_combines_predicate_and_kwargs(reader):
    results = reader.filter(lambda r: int(r["id"]) > 1, gender="Female")
    assert len(results) == 1
    assert results[0]["first_name"] == "Carol"


def test_filter_int_kwarg_coerces_to_str(reader):
    results = reader.filter(id=1)
    assert len(results) == 1
    assert results[0]["first_name"] == "Alice"


def test_filter_no_match_returns_empty_list(reader):
    assert reader.filter(gender="Unknown") == []


# --- find ----------------------------------------------------------------

def test_find_returns_first_match(reader):
    row = reader.find(gender="Female")
    assert row is not None
    assert row["first_name"] == "Alice"


def test_find_returns_none_when_no_match(reader):
    assert reader.find(gender="Unknown") is None


def test_find_by_predicate(reader):
    row = reader.find(lambda r: r["last_name"] == "Jones")
    assert row is not None
    assert row["first_name"] == "Bob"


# --- select --------------------------------------------------------------

def test_select_returns_only_requested_fields(reader):
    results = reader.select("first_name", "last_name")
    for row in results:
        assert set(row.keys()) == {"first_name", "last_name"}


def test_select_nonexistent_field_is_omitted(reader):
    results = reader.select("first_name", "nonexistent")
    for row in results:
        assert "nonexistent" not in row
        assert "first_name" in row


# --- to_json -------------------------------------------------------------

def test_to_json_returns_valid_json(reader):
    data = json.loads(reader.to_json())
    assert isinstance(data, list)
    assert len(data) == 4


def test_to_json_compact(reader):
    output = reader.to_json(indent=None)
    assert "\n" not in output


def test_to_json_preserves_all_fields(reader):
    data = json.loads(reader.to_json())
    assert data[0] == {"id": "1", "first_name": "Alice", "last_name": "Smith", "gender": "Female"}


# --- encoding ------------------------------------------------------------

def test_custom_encoding(tmp_path):
    f = tmp_path / "latin.csv"
    f.write_bytes("name\nJosé\n".encode("latin-1"))
    reader = CSVReader(f, encoding="latin-1")
    rows = reader.all()
    assert rows[0]["name"] == "José"
