"""Check the source's own 51 change estimates without generating any headlines.

The displayed rates and the difference are separately rounded to a tenth.
Work in hundredths of a percentage point. A witness strictly inside each
rounding cell avoids relying on a tie-breaking convention.
"""

import csv
from decimal import Decimal
from pathlib import Path


def cents(text):
    value = Decimal(text) * 100
    assert value == int(value) and value % 10 == 0
    return int(value)


def examples():
    table = Path(__file__).resolve().parent / "acs/source.csv"
    with table.open() as f:
        records = list(csv.reader(f))[1:]
    result = {}
    for area, first, second, printed in records:
        a, b, d = map(cents, [first, second, printed])
        # Choose the least movement consistent with all three displayed numbers.
        candidates = [
            (x, y)
            for x in range(a - 4, a + 5)
            for y in range(b - 4, b + 5)
            if abs((y - x) - d) < 5
        ]
        if not candidates:
            raise ValueError(f"No interior witness for {area}")
        x, y = min(
            candidates, key=lambda pair: sum((u - v) ** 2 for u, v in zip(pair, [a, b]))
        )
        for actual, display in [(x, a), (y, b), (y - x, d)]:
            assert round(Decimal(actual) / 100, 1) == Decimal(display) / 100
        result[area] = dict(
            different=b - a != d,
            before=f"{x / 100:.2f}",
            after=f"{y / 100:.2f}",
            change=f"{(y - x) / 100:.2f}",
        )
    assert len(result) == len(records) == 51
    return result


if __name__ == "__main__":
    data = examples()
    print(
        "Displayed and official differences diverge in",
        sum(x["different"] for x in data.values()),
        "of",
        len(data),
    )
    print("All 51 published differences admit an interior rounding witness.")
