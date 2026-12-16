"""Descriptive diagnostics, separated from the frozen evaluation."""

import csv
import json
from pathlib import Path
from collections import Counter
from verify import read
from score import interval, cohorts


def main():
    marks = json.loads(Path("results/marks.json").read_text())
    for k, d in json.loads(Path("results/extra.json").read_text()).items():
        marks["bridge-" + k + "-audit"] = d["marks"]
    tables = []
    for name, ms in marks.items():
        for f in ["all"] + sorted({m["family"] for m in ms}):
            rows = [m for m in ms if f == "all" or m["family"] == f]
            counts = Counter(m["gold"] for m in rows)
            tables.append(
                dict(
                    run=name,
                    family=f,
                    questions=len(rows),
                    correct=sum(m["correct"] for m in rows),
                    invalid=sum(m["invalid"] for m in rows),
                    correct_among_valid=sum(
                        m["correct"] for m in rows if not m["invalid"]
                    ),
                    valid=sum(not m["invalid"] for m in rows),
                    unsupported=len(rows) - counts["SUPPORTED"],
                    incorrect_approvals=sum(m["false_approval"] for m in rows),
                    true_claims=counts["SUPPORTED"],
                    missed_approvals=sum(m["missed"] for m in rows),
                    unresolved=counts["INSUFFICIENT"],
                    valid_proofs=sum(m["proof"] for m in rows)
                    if name.endswith(("translate", "audit"))
                    else "",
                    exact_facts=sum(m["exact"] for m in rows)
                    if name.endswith("translate")
                    else "",
                )
            )
    with open("results/by-family.csv", "w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(tables[0]))
        out.writeheader()
        out.writerows(tables)
    changes = {}
    for key in [
        "incumbent-short",
        "incumbent-audit",
        "rescue-translate",
        "rescue-short",
        "rescue-audit",
    ]:
        m = marks["gold-" + key]
        for baseline in ["plain", "three"]:
            b = marks["gold-" + baseline + "-" + key.split("-")[1]]
            change = dict(
                fixed=[
                    x["id"]
                    for x, y in zip(m, b, strict=True)
                    if x["correct"] and not y["correct"]
                ],
                lost=[
                    x["id"]
                    for x, y in zip(m, b, strict=True)
                    if y["correct"] and not x["correct"]
                ],
                group_points=interval(m, b, "perfect"),
                row_points=interval(m, b, "correct"),
            )
            changes[key + "-vs-" + baseline] = change
    Path("results/paired-diagnostics.json").write_text(json.dumps(changes, indent=2))
    cases = cohorts()["bridge"]
    native = read("results/rival-native.jsonl")
    with open("results/side-by-side.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "case",
                "family",
                "native question",
                "claim",
                "expected",
                "numeric checker",
                "adaption short",
                "colab short",
                "three + checker",
                "colab + checker",
                "follow-up plain audit",
                "follow-up three audit",
                "follow-up Adaption audit",
                "follow-up Colab audit",
            ]
        )
        for i, (row, raw) in enumerate(zip(cases, native, strict=True)):
            assert row["id"] == raw["id"]
            runs = [
                "rival-native",
                "incumbent-short",
                "rescue-short",
                "three-translate",
                "rescue-translate",
                "plain-audit",
                "three-audit",
                "incumbent-audit",
                "rescue-audit",
            ]
            result = [marks["bridge-" + k][i] for k in runs]
            assert all(x["id"] == row["id"] for x in result)
            out.writerow(
                [
                    row["id"],
                    row["program"]["kind"],
                    row["input"]["native"],
                    row["claim"],
                    row["answer"]["verdict"],
                    *[x["pred"] for x in result],
                ]
            )
    print("Wrote per-family, paired change and comparison files.")


if __name__ == "__main__":
    main()
