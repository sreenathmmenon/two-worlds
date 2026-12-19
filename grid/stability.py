"""Paired descriptive audit of the previously released 335 first attempts."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("two_worlds", "adaption_1", "adaption_2", "seed_17121", "seed_17122")


def paired():
    with (ROOT / "field-check.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(set((r["study"], r["case_id"]) for r in rows)) == 335
    for row in rows:
        for tag in (*KEYS, "three_shot"):
            assert row[tag+"_exact"] in ("0", "1")
            if row[tag+"_exact"] == "1":
                assert row[tag+"_verdict"] == row["expected"]
        row["trained"] = sum(int(row[k+"_exact"]) for k in KEYS)
        row["prompt"] = int(row["three_shot_exact"])
    for name in KEYS:
        wins = sum(r[name+"_exact"] == "1" and not r["prompt"] for r in rows)
        losses = sum(r[name+"_exact"] == "0" and r["prompt"] for r in rows)
        print(name, wins, "gained,", losses, "lost relative to prompting")
        assert wins > losses
        if name == "two_worlds":
            assert (wins,losses) == (147,14)
    common = [r for r in rows if r["trained"] == len(KEYS) and not r["prompt"]]
    reverse = [r for r in rows if not r["trained"] and r["prompt"]]
    assert (len(common), len(reverse)) == (50,0)
    assert Counter(r["task"] for r in common) == {"relative":44, "count":6}
    different = [r for r in common if r["three_shot_verdict"] != r["expected"]]
    assert Counter(r["expected"] for r in different) == {"SUPPORTED":19,"INSUFFICIENT":6,"CONTRADICTED":1}
    assert sum(r["three_shot_verdict"] == "SUPPORTED" for r in different) == 2
    print("All five exact vs prompt miss", len(common), "including", len(different), "different decisions.")
    print("Prompt exact vs all five miss", len(reverse))
    return rows


if __name__ == "__main__":
    paired()
