"""A prose spelling of the JSON instructions for platform compatibility."""

import csv
from proof import SCHEMA
from verify import read

TEXT = """Translate the evidence and draft into one JSON object for an exact checker. Return the fields kind, before, after, early_n, late_n, op and value. Set kind to count, points or relative. Copy the two percentage rates on a scale of 0 to 100 in chronological order and their population totals, using null for each undisclosed total. Compare the later count with the earlier one or compare the signed change to the stated value. Use null for value on count claims. For two sets return only kind, n, a, b, op and value. Use overlap for kind, the total population for n, the two set sizes in order for a and b, and the intersection threshold for value. Always express op as a comparison symbol such as <, >, =, <= or >=. No extra fields or prose."""


def main():
    import hashlib
    from pathlib import Path

    original = Path("data/TwoWorlds-Proof.csv")
    assert (
        hashlib.sha256(original.read_bytes()).hexdigest()
        == "f31ba1346d3baa9fe9769d96094c4fb99663868ff93619779fbc3c015ab2d6ec"
    )
    with original.open() as f:
        rows = list(csv.DictReader(f))
    target = Path("data/TwoWorlds-Editor.csv")
    with target.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        writer.writeheader()
        for row in rows:
            writer.writerow(
                dict(
                    prompt=row["prompt"].replace(SCHEMA, TEXT),
                    completion=row["completion"],
                )
            )
    with target.open() as f:
        updated = list(csv.DictReader(f))
    assert len({r["prompt"] for r in updated}) == len(rows) == 2520
    assert all(
        b["prompt"].replace(TEXT, SCHEMA) == a["prompt"]
        and a["completion"] == b["completion"]
        and "{" not in b["prompt"]
        for a, b in zip(rows, updated, strict=True)
    )
    print(
        sum(a != b for a, b in zip(rows, updated, strict=True)),
        hashlib.sha256(target.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    main()
