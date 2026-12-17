"""Make a one-shot synthetic boundary test, before running inference."""

import json, random, sys
from pathlib import Path
from fractions import Fraction
from operator import lt, le, gt, ge, eq

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from proof import SCHEMA, solve
from verify import verify, read


def make():
    rng = random.Random(137129)
    used = set()
    for f in (
        [
            here.parent / "data" / f"{n}.jsonl"
            for n in ["train", "gold", "bridge", "sources"]
        ]
        + sorted(here.glob("*/gold.jsonl"))
        + [here / "bls51/report.json"]
    ):
        for r in (
            read(f) if f.suffix == ".jsonl" else json.loads(f.read_bytes())["rows"]
        ):
            p = r["program"]
            if "before" in p:
                used.add(tuple(sorted([p["before"], p["after"]])))
    drafts = []
    subjects = [
        "solar installations",
        "on-time deliveries",
        "recycled cartons",
        "completed repairs",
        "returning visitors",
        "enrolled students",
        "inspected bridges",
        "digital tickets",
        "certified farms",
        "occupied apartments",
        "electric buses",
        "restored wetlands",
    ]
    for i in range(60):
        kind = "points" if i < 36 else "relative" if i < 48 else "count"
        up = i % 2 == 0
        while True:
            a = rng.randint(132, 840)
            b = a + (1 if up else -1) * rng.randint(4, 116)
            pair = tuple(sorted([a / 10, b / 10]))
            if pair not in used:
                break
        used.add(pair)
        x, y = a / 10, b / 10
        sub = subjects[(7 * i + i // 12) % 12]
        ev = rng.choice(
            [
                f"The share of {sub} was {x}% in 2016 and {y}% in 2024.",
                f"In 2018, {sub} accounted for {x}%. In 2025, their share was {y}%.",
                f"Last year the share of {sub} stood at {x}%. This year it reached {y}%.",
            ]
        )
        value = None
        if kind == "count":
            op = ">" if i % 4 < 2 else "<"
            verb = "increased" if op == ">" else "decreased"
            claim = f"The number of {sub} {verb}."
            expected = "INSUFFICIENT"
        else:
            delta = (
                Fraction(abs(b - a), 10)
                if kind == "points"
                else Fraction(abs(b - a) * 100, a)
            )
            j = (i // 2) % 6
            phrase, op, inverse, test = [
                ("more than", ">", "<", gt),
                ("at least", ">=", "<=", ge),
                ("under", "<", ">", lt),
                ("at most", "<=", ">=", le),
                ("exactly", "=", "=", eq),
                ("over", ">", "<", gt),
            ][j]
            threshold = round(delta, 2) + Fraction(
                ([0, 1, -1][i // 12] if kind == "points" else (-1 if i % 2 else 1)), 10
            )
            expected = "SUPPORTED" if test(delta, threshold) else "CONTRADICTED"
            if not up:
                op = inverse
            value = float(threshold if up else -threshold)
            verb = rng.choice(
                ["climbed", "increased", "rose", "grew"]
                if up
                else ["declined", "fell", "dropped", "decreased"]
            )
            unit = "percentage points" if kind == "points" else "%"
            claim = f"The share of {sub} {verb} by {phrase} {float(threshold)} {unit}.".replace(
                " %", "%"
            )
        p = dict(
            kind=kind, before=x, after=y, early_n=None, late_n=None, op=op, value=value
        )
        ans = solve(p)
        assert ans["verdict"] == expected
        verify(p, ans)
        drafts.append(
            dict(
                id=f"boundary-{i:02}",
                group=sub,
                program=p,
                answer=ans,
                evidence=ev,
                claim=claim,
            )
        )
    rng.shuffle(drafts)
    return drafts


if __name__ == "__main__":
    rows = make()
    for name, items in [
        ("gold", rows),
        (
            "prompts",
            [
                dict(
                    id=r["id"],
                    prompt=SCHEMA
                    + "\nEvidence: "
                    + r["evidence"]
                    + "\nClaim: "
                    + r["claim"],
                )
                for r in rows
            ],
        ),
    ]:
        with (here / "precision/fresh" / f"{name}.jsonl").open("x") as f:
            for row in items:
                print(json.dumps(row), file=f)
