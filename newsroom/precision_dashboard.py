"""Create a portable audit trail with no remote scripts or external requests."""

import json
from decimal import Decimal
from pathlib import Path
from operator import lt, le, gt, ge, eq

here = Path(__file__).resolve().parent
base = here / "precision"


def rounding(p):
    a, b, v = [Decimal(str(p[k])) for k in ["before", "after", "value"]]
    delta = Decimal("0.05")
    if p["kind"] == "points":
        lo, hi = b - a - 2 * delta, b - a + 2 * delta
    else:
        lo = ((b - delta) / (a + delta) - 1) * 100
        hi = ((b + delta) / (a - delta) - 1) * 100
    test = {"<": lt, "<=": le, ">": gt, ">=": ge, "=": eq}[p["op"]]
    sensitive = lo <= v <= hi if p["op"] == "=" else test(lo, v) != test(hi, v)
    return dict(sensitive=sensitive, low=str(lo), high=str(hi))


def write(receipts, target):
    for name, rows in receipts.items():
        if name.startswith("energy-"):
            for row in rows:
                row["rounding"] = rounding(row["reference"])
    if "energy-specialist" in receipts:
        rows = receipts["energy-specialist"]
        print(
            "Potentially sensitive to source rounding",
            sum(r["rounding"]["sensitive"] for r in rows),
            "of",
            len(rows),
        )
    blob = json.dumps(receipts, ensure_ascii=True, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    page = (here / "precision.template").read_text().replace("__PAYLOAD__", blob)
    target.write_text(page)


if __name__ == "__main__":
    write(
        json.loads((base / "final-receipts.json").read_bytes()),
        here.parent / "review.html",
    )
