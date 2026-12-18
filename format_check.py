"""Read-only comparison with a format-aware parser. No model calls or review."""

import csv
import json
from pathlib import Path

from format_rules import rule
from proof import parse, solve

root = Path(__file__).resolve().parent
archive = json.loads((root / "newsroom/precision/final-receipts.json").read_bytes())


def exact(raw, expected):
    try:
        fields = parse(raw)
        solve(fields)
    except (ArithmeticError, KeyError, TypeError, ValueError, RecursionError):
        return False
    return fields == expected


def matches(rows):
    return sum(rule(r["evidence"], r["claim"]) == r["reference"] for r in rows)


print("Suite | N | Two Worlds | format rules")
for name, rows in archive.items():
    if name.endswith("-specialist"):
        correct = sum(exact(r["raw"], r["reference"]) for r in rows)
        print(name.split("-")[0], len(rows), correct, matches(rows))

for name, ref, key in [
    ("field-check.csv", "reference", "two_worlds_exact"),
    ("external/distinct.csv", "ref", "specialist_exact"),
]:
    with (root / name).open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["reference"] = json.loads(row[ref])
    print(name, len(rows), sum(r[key] in ("1", "True") for r in rows), matches(rows))
