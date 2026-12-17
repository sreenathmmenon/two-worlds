"""Build and verify the locked Census study, then score saved translations offline."""

import csv, hashlib, json, random, sys
from pathlib import Path
from fractions import Fraction as F

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "acs"
sys.path.insert(0, str(root))
from proof import SCHEMA, solve
from verify import read, verify, key
from score import grade


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lock():
    names = [
        "acs_score.py",
        "acs_batch.py",
        "engine.py",
        "base-lock.json",
        "specialist77/checkpoint.json",
        "specialist77/adapter_config.json",
        "Two-Worlds-Translator.csv",
        "requirements-mlx.txt",
    ]
    paths = (
        [here / n for n in names]
        + [
            root / n
            for n in ("data/examples.json", "score.py", "proof.py", "verify.py")
        ]
        + [
            folder / n
            for n in ("Protocol.md", "source.csv", "prompts.jsonl", "gold.jsonl")
        ]
    )
    return {str(p.relative_to(root)): digest(p) for p in paths}


def check_lock():
    assert __debug__ and lock() == json.loads((folder / "lock.json").read_text())


def build():
    with (folder / "source.csv").open() as f:
        data = list(csv.reader(f))[1:]
    assert len(data) == len(set(r[0] for r in data)) == 51
    rows = []
    for i, (area, p, q, _) in enumerate(data):
        a, b = F(p), F(q)
        assert 0 < a < 100 and 0 < b < 100
        evidence = [
            f"In {area}, the uninsured share was {p}% in 2023 and {q}% in 2024.",
            f"{area} recorded an uninsured rate of {p}% last year. This year it was {q}%.",
            f"In 2023, {p}% of people in {area} lacked health insurance. In 2024, the figure was {q}%.",
        ][i % 3]
        for j, kind in enumerate(("count", "points", "relative")):
            if not j:
                op = ">" if i % 2 else "<"
                value = None
                claim = [
                    ("Fewer people were uninsured.", "More people were uninsured."),
                    (
                        "The number of uninsured residents fell.",
                        "The number of uninsured residents rose.",
                    ),
                    (
                        "The uninsured population shrank.",
                        "The uninsured population grew.",
                    ),
                ][i % 3][i % 2]
                expected = "INSUFFICIENT"
            elif a == b:
                op, value = ("=", 0) if j == 1 else (">", 0.1)
                claim = (
                    "The change was exactly 0 percentage points."
                    if j == 1
                    else "The uninsured rate rose by more than 0.1%."
                )
                expected = "SUPPORTED" if j == 1 else "CONTRADICTED"
            else:
                up = b > a
                op = ">" if up else "<"
                amount = abs(b - a) * (1 if j == 1 else 100 / a)
                supported = (i + j) % 2 == 0
                threshold = round(amount * (F(1, 2) if supported else F(3, 2)), 2)
                assert threshold > 0 and (amount > threshold) == supported
                value = float(threshold if up else -threshold)
                expected = "SUPPORTED" if supported else "CONTRADICTED"
                subject = [
                    "The uninsured rate",
                    "The share without coverage",
                    "The uninsured share",
                ][i % 3]
                direction = "rose" if up else "fell"
                unit = (
                    (" percentage point" + ("s" if threshold != 1 else ""))
                    if j == 1
                    else "%"
                )
                over = "more than" if i % 3 else "over"
                claim = f"{subject} {direction} by {over} {float(threshold):g}{unit}."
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
                    id=f"{area}-{kind}",
                    group=area,
                    evidence=evidence,
                    claim=claim,
                    program=program,
                    answer=answer,
                )
            )
    rows.sort(key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest())
    return rows


def prompts(rows):
    return [
        dict(
            id=r["id"],
            prompt=SCHEMA + "\nEvidence: " + r["evidence"] + "\nClaim: " + r["claim"],
        )
        for r in rows
    ]


def freeze():
    rows = build()
    for name, records in [("gold", rows), ("prompts", prompts(rows))]:
        with (folder / (name + ".jsonl")).open("x") as f:
            for row in records:
                print(json.dumps(row), file=f)
    with (folder / "lock.json").open("x") as f:
        print(json.dumps(lock(), indent=2), file=f)


def score():
    check_lock()
    rows = build()
    assert rows == read(folder / "gold.jsonl") and prompts(rows) == read(
        folder / "prompts.jsonl"
    )
    with (here / "Two-Worlds-Translator.csv").open() as f:
        trained = {key(json.loads(r["completion"])) for r in csv.DictReader(f)}
    overlap = sorted({r["group"] for r in rows if key(r["program"]) in trained})
    groups = sorted({r["group"] for r in rows})
    summary = {"training_rate_pair_overlap": overlap}
    by_area = {}
    for tag in ("plain", "three", "specialist"):
        out = read(folder / (tag + ".jsonl"))
        assert [r["id"] for r in out] == [r["id"] for r in rows]
        marks = [
            grade(r, x["output"], "translate") for r, x in zip(rows, out, strict=True)
        ]
        by_area[tag] = [
            sum(m["correct"] for m in marks if m["group"] == g) for g in groups
        ]
        counts = {
            k: sum(m[k] for m in marks)
            for k in ("correct", "exact", "invalid", "false_approval")
        }
        counts["supported_approved"] = sum(
            m["correct"] and m["gold"] == "SUPPORTED" for m in marks
        )
        counts["complete"] = by_area[tag].count(3)
        counts["exact_proofs"] = sum(m["exact"] and m["proof"] for m in marks)
        counts["correct_by_task"] = {
            k: sum(m["correct"] for m in marks if m["family"] == k)
            for k in ("count", "points", "relative")
        }
        summary[tag] = counts
    for tag in ("plain", "three"):
        diff = [a - b for a, b in zip(by_area["specialist"], by_area[tag])]
        rng = random.Random(20261217)
        dist = sorted(sum(rng.choices(diff, k=51)) for _ in range(10000))
        summary["gain_over_" + tag] = dict(
            net=sum(diff),
            percentile_interval_net=[dist[249], dist[9749]],
            jurisdictions_ahead=sum(d > 0 for d in diff),
            tied=diff.count(0),
            behind=sum(d < 0 for d in diff),
        )
    return summary


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1:] == ["--freeze"]:
        freeze()
    else:
        result = score()
        print(json.dumps(result, indent=2))
        if (folder / "summary.json").exists():
            assert json.loads((folder / "summary.json").read_bytes()) == result
