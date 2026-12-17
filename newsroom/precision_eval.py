"""Paired evaluation. Each reviewer only sees the claim, evidence and model response."""

import sys, json
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from score import grade, metrics
from reading import review_reading, inspect
from precision_review import review
from verify import verify, read


def index(items):
    d = {r["id"]: r for r in items}
    assert len(d) == len(items)
    return d


def compare(gold, inputs, retries):
    original = index(inputs)
    assert set(index(gold)) == set(original)
    repeat = index(retries) if retries is not None else None
    cases = []
    for row in gold:
        key = row["id"]
        row = dict(row, group=row.get("group", key))
        raw = original[key]["output"]
        args = (raw, row["evidence"], row["claim"])

        def again(query):
            return repeat[key]["output"]

        old = inspect(*args) if repeat is None else review_reading(*args, again)
        new = review(*args, None if repeat is None else again)
        marks = {"raw": grade(row, raw, "translate")}
        for name, result in [("released", old), ("candidate", new)]:
            if "facts" in result:
                verify(result["facts"], result["decision"])
            marks[name] = grade(row, json.dumps(result.get("facts")), "translate")
            marks[name]["retry"] = "first_attempt" in result
            assert ("hold" in result) == marks[name]["invalid"]
        cases.append(
            dict(
                id=key,
                evidence=row["evidence"],
                claim=row["claim"],
                reference=row["program"],
                raw=raw,
                released=old,
                candidate=new,
                marks=marks,
            )
        )
    return cases


def summary(rows):
    stats = {}
    for label in ["raw", "released", "candidate"]:
        items = [r["marks"][label] for r in rows]
        stats[label] = dict(
            metrics(items), retries=sum(m.get("retry", False) for m in items)
        )
    for name in ["raw", "released"]:
        stats[name + "_to_candidate"] = {
            flag: [
                r["id"]
                for r in rows
                if r["marks"][name][flag] == wanted
                and r["marks"]["candidate"][flag] != wanted
            ]
            for flag, wanted in [
                ("correct", True),
                ("exact", True),
                ("proof", True),
                ("false_approval", False),
                ("invalid", False),
            ]
        }
    return stats


def report(rows):
    return {
        k: summary(v)
        for k, v in [("all", rows)]
        + [
            (f, [r for r in rows if r["reference"]["kind"] == f])
            for f in ["points", "relative", "count", "overlap"]
        ]
        if v
    }


if __name__ == "__main__":
    d = here / "precision/fresh"
    for tag in ("specialist", "plain", "three"):
        rows = compare(
            read(d / "gold.jsonl"),
            read(d / (tag + ".jsonl")),
            read(d / (tag + "-retry.jsonl")),
        )
        print(tag, json.dumps(report(rows)))
