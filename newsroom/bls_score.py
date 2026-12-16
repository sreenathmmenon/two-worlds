"""Check a complete BLS cross-section with exact rational arithmetic."""

import csv, json, hashlib, sys, math
from pathlib import Path
from fractions import Fraction as F

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "bls51"
sys.path.insert(0, str(root))
from proof import solve, SCHEMA
from score import grade, evaluate
from verify import verify, read


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fixed(name, text):
    p = folder / name
    if p.exists():
        assert p.read_text() == text, name
    else:
        p.write_text(text)


def check_lock():
    lock = json.loads((folder / "lock.json").read_bytes())
    for path, h in lock.items():
        assert digest(root / path) == h, path


def bounds(rate, total):
    x, n = F(str(rate)), F(str(total)) * 1000
    assert 0 <= x <= 100 and n >= 500
    return (
        max(0, x - F(1, 20)) * (n - 500) / 100,
        min(100, x + F(1, 20)) * (n + 500) / 100,
    )


def direction(a, b):
    return 1 if b[0] > a[1] else -1 if b[1] < a[0] else 0


def sign(x):
    return (x > 0) - (x < 0)


def source_record(area, a, x, p, b, y, q):
    a, b, x, y = map(int, (a, b, x, y))
    u, v = bounds(p, a), bounds(q, b)
    for n, interval in [(x, u), (y, v)]:
        assert interval[0] <= n * 1000 + 500 and interval[1] >= n * 1000 - 500
    movement = sign(y - x)
    resolved = direction(u, v)
    assert not resolved or movement == resolved
    return dict(
        area=area,
        workers=[a, b],
        members=[x, y],
        rates=[float(p), float(q)],
        ranges=[[math.floor(z[0]), math.ceil(z[1])] for z in (u, v)],
        resolved=resolved,
        change=movement,
        reversal=sign(F(q) - F(p)) * movement < 0,
    )


def prepare():
    with (folder / "table.csv").open() as f:
        rows = list(csv.reader(f))[1:]
    assert len(rows) == len(set(r[0] for r in rows)) == 51
    gold = []
    for i, row in enumerate(rows):
        area, a, x, p, b, y, q = row
        src = source_record(*row)
        ev = [
            f"In {area}, union membership among wage and salary workers was {p}% in 2021 and {q}% in 2022.",
            f"{area} reported a union membership rate of {p}% for 2021. The corresponding figure for 2022 was {q}%.",
            f"Of wage and salary workers in {area}, {p}% belonged to a union in 2021, compared with {q}% in 2022.",
        ][i % 3]
        up = i % 2 == 0
        claim = [
            f"The number of union members {'rose' if up else 'fell'}.",
            f"{'More' if up else 'Fewer'} workers belonged to a union in 2022.",
            f"Union members were {'more' if up else 'less'} numerous in 2022 than in 2021.",
        ][i % 3]
        program = dict(
            kind="count",
            before=float(p),
            after=float(q),
            early_n=None,
            late_n=None,
            op=">" if up else "<",
            value=None,
        )
        answer = solve(program)
        verify(program, answer)
        assert answer["verdict"] == "INSUFFICIENT"
        gold.append(
            dict(
                id=area,
                group=area,
                claim=claim,
                evidence=ev,
                program=program,
                answer=answer,
                source=src,
            )
        )
    fixed(
        "prompts.jsonl",
        "".join(
            json.dumps(
                dict(
                    id=r["id"],
                    prompt=SCHEMA
                    + "\nEvidence: "
                    + r["evidence"]
                    + "\nClaim: "
                    + r["claim"],
                )
            )
            + "\n"
            for r in gold
        ),
    )
    files = (
        [folder / n for n in ("table.csv", "Protocol.md", "prompts.jsonl")]
        + [
            here / n
            for n in (
                "bls_batch.py",
                "bls_score.py",
                "engine.py",
                "base-lock.json",
                "specialist77/checkpoint.json",
            )
        ]
        + [
            root / n
            for n in ("score.py", "verify.py", "proof.py", "data/examples.json")
        ]
    )
    fixed(
        "lock.json",
        json.dumps({str(p.relative_to(root)): digest(p) for p in files}, indent=2),
    )
    check_lock()
    return gold


def assess(rows):
    for label in ["specialist", "plain", "three"]:
        for r, out in zip(rows, read(folder / (label + ".jsonl")), strict=True):
            assert r["id"] == out["id"]
            m = grade(r, out["output"], "translate")
            ok = m["exact"] and m["proof"]
            if ok:
                verify(r["program"], evaluate(out["output"], "translate")[1])
            r.setdefault("models", {})[label] = dict(
                verified=bool(ok),
                exact=m["exact"],
                invalid=m["invalid"],
                pred=m["pred"],
                raw=out["output"],
            )
    counts = {
        k: {
            m: sum(r["models"][k][m] for r in rows)
            for m in ["verified", "exact", "invalid"]
        }
        for k in ["specialist", "plain", "three"]
    }
    counts.update(
        reversals=sum(r["source"]["reversal"] for r in rows),
        resolved=sum(bool(r["source"]["resolved"]) for r in rows),
        ties=sum(r["source"]["change"] == 0 for r in rows),
    )
    report = dict(
        national=source_record(
            "United States", 136393, 14012, "10.3", 141673, 14285, "10.1"
        ),
        counts=counts,
        rows=rows,
    )
    (folder / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(counts)


if __name__ == "__main__":
    gold = prepare()
    print(digest(folder / "lock.json"))
    if "--lock" not in sys.argv:
        assess(gold)
