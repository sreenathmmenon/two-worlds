"""Balanced later-year comparison with an identical checker for all models."""

import csv, json, hashlib, sys
from collections import Counter
from pathlib import Path
from fractions import Fraction as F

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "forward51"
sys.path.insert(0, str(root))
from score import grade, evaluate
from proof import SCHEMA, solve, dumps
from verify import read, verify
from direction import resolve
from count_review import candidate


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_lock():
    for n, h in json.loads((folder / "lock.json").read_bytes()).items():
        assert digest(root / n) == h, n


def freeze(name, s):
    p = folder / name
    if p.exists():
        assert p.read_text() == s
    else:
        p.write_text(s)


def prepare():
    with (folder / "rates.csv").open() as f:
        source = list(csv.reader(f))[1:]
    assert len(source) == len(set(r[0] for r in source)) == 51
    ordered = sorted(
        source, key=lambda r: (r[1] != r[2], hashlib.sha256(r[0].encode()).hexdigest())
    )
    rows = []
    for i, (area, p, q) in enumerate(ordered):
        a, b = F(p), F(q)
        kind = ["count", "points", "relative"][i // 17]
        ev = f"In {area}, the union membership rate was {p}% in 2023. The rate for 2024 was {q}%."
        if i < 17:
            claim = "The number of union members " + (
                "increased." if i % 2 else "decreased."
            )
            op = ">" if i % 2 else "<"
            value = None
            expected = "INSUFFICIENT"
        else:
            amount = abs(b - a) * (1 if kind == "points" else 100 / a)
            expected = "SUPPORTED" if i % 2 else "CONTRADICTED"
            v = int(amount * 100) - 1 if i % 2 else int(amount * 100) + 1
            assert v > 0
            threshold = str(v // 100) + "." + str(v % 100).zfill(2)
            value = float(threshold) * (1 if b > a else -1)
            op = ">" if b > a else "<"
            claim = (
                "The share "
                + ("rose" if b > a else "fell")
                + (" by over " if i % 4 < 2 else " by more than ")
                + threshold
                + (" percentage points." if kind == "points" else "%.")
            )
        program = dict(
            kind=kind,
            before=float(p),
            after=float(q),
            early_n=None,
            late_n=None,
            op=op,
            value=value,
        )
        answer = solve(program)
        verify(program, answer)
        assert answer["verdict"] == expected
        rows.append(
            dict(
                id=area,
                group=area,
                evidence=ev,
                claim=claim,
                answer=answer,
                program=program,
            )
        )
    rows.sort(key=lambda r: r["id"])
    assert set(Counter(r["answer"]["verdict"] for r in rows).values()) == {17}
    freeze("gold.jsonl", "".join(json.dumps(x) + "\n" for x in rows))
    freeze(
        "prompts.jsonl",
        "".join(
            json.dumps(
                dict(
                    id=x["id"],
                    prompt=SCHEMA
                    + "\nEvidence: "
                    + x["evidence"]
                    + "\nClaim: "
                    + x["claim"],
                )
            )
            + "\n"
            for x in rows
        ),
    )
    files = (
        [
            folder / n
            for n in ("Protocol.md", "prompts.jsonl", "rates.csv", "gold.jsonl")
        ]
        + [
            here / n
            for n in (
                "engine.py",
                "forward_batch.py",
                "forward_score.py",
                "count_review.py",
                "direction.py",
                "specialist77/checkpoint.json",
                "base-lock.json",
            )
        ]
        + [
            root / n
            for n in ("score.py", "proof.py", "verify.py", "data/examples.json")
        ]
    )
    freeze(
        "lock.json",
        json.dumps({str(p.relative_to(root)): digest(p) for p in files}, indent=2),
    )
    check_lock()
    return rows


def review(text, ev, claim):
    proposed = candidate(text, ev, claim)
    if proposed:
        return dumps(proposed["facts"]), "count type"
    _, _, facts = evaluate(text, "translate")
    if facts is not None:
        fixed, change = resolve(facts, claim)
        if change:
            return dumps(fixed), "comparison direction"
    return text, None


def run(gold, raw):
    records = []
    for r, o in zip(gold, raw, strict=True):
        assert r["id"] == o["id"]
        fixed, rule = review(o["output"], r["evidence"], r["claim"])
        original = grade(r, o["output"], "translate")
        revised = grade(r, fixed, "translate")
        if revised["exact"]:
            verify(r["program"], evaluate(fixed, "translate")[1])
        records.append(
            dict(
                id=r["id"],
                original=original,
                reviewed=revised,
                rule=rule,
                proposal=fixed if rule else None,
            )
        )
    totals = {
        k: {
            m: sum(r[k][m] for r in records)
            for m in ["correct", "exact", "invalid", "false_approval", "proof"]
        }
        for k in ["original", "reviewed"]
    }
    totals.update(
        changed=sum(bool(r["rule"]) for r in records),
        regressed=sum(
            r["original"]["correct"] and not r["reviewed"]["correct"] for r in records
        ),
    )
    return dict(totals=totals, records=records)


if __name__ == "__main__":
    g = prepare()
    print(digest(folder / "lock.json"))
    if "--lock" in sys.argv:
        sys.exit(0)
    results = {
        name: run(g, read(folder / (name + ".jsonl")))
        for name in ["plain", "three", "specialist"]
    }
    for k, v in results.items():
        print(k, v["totals"])
    (folder / "report.json").write_text(json.dumps(results, indent=2) + "\n")
