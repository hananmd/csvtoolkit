"""Demonstrates csvtoolkit against the bundled members.csv sample dataset."""

from __future__ import annotations

import json
from pathlib import Path

from csvtoolkit import CSVReader

MEMBERS_CSV = Path(__file__).parent.parent / "members.csv"

reader = CSVReader(MEMBERS_CSV)

# --- basic iteration -----------------------------------------------------
print("=== First 5 members ===")
for i, row in enumerate(reader):
    if i >= 5:
        break
    print(f"  {row['first_name']} {row['last_name']}")

# --- counting & headers --------------------------------------------------
print(f"\nTotal members : {reader.count()}")
print(f"Columns       : {reader.headers}")

# --- filter by keyword ---------------------------------------------------
females = reader.filter(gender="Female")
print(f"\nFemale members: {len(females)}")

# --- filter by predicate -------------------------------------------------
long_names = reader.filter(lambda r: len(r["last_name"]) > 9)
print(f"Last name > 9 chars: {len(long_names)}")

# --- combine predicate + keyword -----------------------------------------
results = reader.filter(lambda r: int(r["id"]) <= 100, gender="Male")
print(f"Male members with id ≤ 100: {len(results)}")

# --- find first match ----------------------------------------------------
member = reader.find(id="42")
if member:
    print(f"\nMember #42: {member['first_name']} {member['last_name']} ({member['email']})")

# --- select specific columns ---------------------------------------------
print("\n=== Names only (first 3) ===")
for entry in reader.select("first_name", "last_name")[:3]:
    print(f"  {entry}")

# --- export to JSON (first record) ---------------------------------------
first = reader.find(id="1")
if first:
    print(f"\n=== Record #1 as JSON ===\n{json.dumps(first, indent=2)}")
