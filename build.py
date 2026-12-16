"""Build the second Two Worlds corpus. Tested with Python 3.15."""

import csv
import hashlib
import itertools
import json
import random
import re
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from proof import AUDIT, MAYBE, NO, OPS, SCHEMA, SHORT, YES, dumps, solve, witness

TRAIN = [
    "maps digitized",
    "bikes returned",
    "submissions shortlisted",
    "transcripts indexed",
    "tools repaired",
    "flyers redeemed",
    "requests resolved",
    "drawings framed",
    "tickets refunded",
    "sessions recorded",
    "orders exported",
    "bottles recovered",
    "courses accredited",
    "sensors calibrated",
    "builds deployed",
    "plots irrigated",
    "flights delayed",
    "packages collected",
    "recipes translated",
    "editions illustrated",
    "units refurbished",
    "toys donated",
    "entries withdrawn",
    "classes rescheduled",
    "shipments insured",
    "tables reserved",
    "loans renewed",
    "computers replaced",
    "routes electrified",
    "commutes shared",
    "bookings cancelled",
    "vouchers claimed",
]
TEST = [
    "manuscripts restored",
    "orchards inspected",
    "lanterns sold",
    "reels archived",
    "seats upgraded",
    "buses rerouted",
    "calls answered",
    "costumes rented",
    "stamps graded",
    "batches recalled",
]
CLUBS = [
    "kayaking",
    "football",
    "art",
    "jazz",
    "robotics",
    "photography",
    "coding",
    "archery",
    "gardening",
    "running",
    "design",
    "pottery",
    "chess",
    "cricket",
    "drama",
    "yoga",
    "cycling",
    "puzzles",
]
NEW = [
    "bouldering",
    "origami",
    "surfing",
    "poetry",
    "marbling",
    "salsa",
    "fencing",
    "rowing",
    "astronomy",
    "hiking",
]
TERMS = [
    "March June",
    "February July",
    "May August",
    "2016 2024",
    "Q1 Q3",
    "April September",
]
REL = {
    ">": ["rose", "increased", "grew"],
    "<": ["fell", "decreased", "declined"],
    "=": ["stayed the same", "held steady", "remained unchanged"],
    ">=": ["did not fall", "stayed level or increased", "did not decrease"],
    "<=": ["did not rise", "stayed level or fell", "did not increase"],
}
ALT = {
    ">": "exceeded",
    "<": "fell short of",
    "=": "matched",
    ">=": "was at least as high as",
    "<=": "was no higher than",
}
BOUND = {
    ">": "More than",
    "<": "Fewer than",
    "=": "Exactly",
    ">=": "At least",
    "<=": "At most",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def old_pairs():
    blocked = set()
    for file in ["reference/blind.jsonl", "reference/dev.jsonl"]:
        for l in Path(file).read_text().splitlines():
            s = json.loads(l)["short"].split("Evidence:")[-1]
            nums = [int(v) for v in re.findall(r"\d+", s) if int(v) <= 100]
            blocked.update(tuple(sorted(p)) for p in itertools.combinations(nums, 2))
    return blocked


def make(seed, testing, blocked):
    rng = random.Random(seed)
    pick = rng.choice
    rows = []

    def add(group, fact, text, claim, shape):
        ans = solve(fact)
        if ans["verdict"] == MAYBE:
            assert [witness(fact, w) for w in ans["worlds"]] == [True, False]
        tail = f"\nEvidence: {text}\nClaim: {claim}"
        z = {
            "id": sha(tail.encode())[:16],
            "group": group,
            "evidence": text,
            "claim": claim,
            "program": fact,
            "answer": ans,
        }
        z["input"] = {
            k: v + tail
            for k, v in [
                ("audit", AUDIT + shape),
                ("translate", SCHEMA),
                ("short", SHORT),
            ]
        }
        rows.append(z)

    targets = (36, 12, 12) if testing else (480, 160, 160)
    for i in range(sum(targets)):
        group = ("hold-" if testing else "learn-") + str(i)
        op = list(OPS)[i % 5]
        if i >= sum(targets[:2]):
            x, y = rng.sample(NEW if testing else CLUBS, 2)
            n = (4000 if testing else 1001) + i
            a, b = rng.sample(range(35, n - 34), 2)
            lo = max(0, a + b - n)
            hi = min(a, b)
            if testing:
                text = f"Registration lists cover a common pool of {n} members. On the {x} roster I count {a} names and on the {y} roster {b}. Memberships can overlap and some people may be on neither list."
            else:
                text = pick(
                    [
                        f"Of {n} people surveyed, {a} like {x} and {b} like {y}. Each person could choose either, both or neither.",
                        f"In a group of {n} people, the {x} club has {a} members and the {y} club has {b}. People can join zero, one or both clubs.",
                        f"One poll, {n} respondents. {x.capitalize()} got {a} votes and {y} got {b}. Respondents could select any number of options.",
                    ]
                )
            op = pick([">=", "<=", ">", "<"])
            cut = {
                ">=": [lo, hi + 1, hi],
                "<=": [hi, lo - 1 if lo else hi - 1, lo],
                ">": [lo - 1 if lo else 0, hi, hi - 1],
                "<": [hi + 1, lo, lo + 1],
            }
            if not lo and op in ("<=", ">"):
                op = pick([">=", "<"])
            for j, t in enumerate(cut[op]):
                if j == 2 and i % 2:
                    op = "="
                d = {"kind": "overlap", "n": n, "a": a, "b": b, "op": op, "value": t}
                add(
                    group,
                    d,
                    text,
                    f"{BOUND[op]} {t} people "
                    + ("appear on both rosters." if testing else "are in both groups."),
                    f"[both, {x} only, {y} only, neither].",
                )
        else:
            noun, verb = pick(TEST if testing else TRAIN).split()
            early, late = pick(
                ["January July", "2021 2025", "November December"] if testing else TERMS
            ).split()
            units = i >= targets[0]
            for _ in range(20000):
                if testing:
                    p, q = [
                        j / 10
                        for j in rng.sample([x for x in range(25, 980) if x % 10], 2)
                    ]
                elif i % 3:
                    p, q = rng.sample(range(4, 99), 2)
                else:
                    p, q = [
                        j / 10
                        for j in rng.sample([x for x in range(15, 998) if x % 10], 2)
                    ]
                if units and (F(str(q)) - F(str(p))) * 100 / F(str(p)) % F(1, 1000):
                    continue
                key = tuple(sorted([p, q]))
                if key not in blocked:
                    break
            else:
                raise RuntimeError("No match")
            blocked.add(key)
            style = rng.randrange(4)

            def render(
                a,
                b,
                early=early,
                late=late,
                p=p,
                q=q,
                noun=noun,
                verb=verb,
                i=i,
                style=style,
            ):
                u, v = a or "unknown", b or "unknown"
                if testing:
                    return [
                        f"From the {late} ledger, {q}% of {noun} were {verb} (volume {v}). For comparison, the {early} entry reads {p}% (volume {u}).",
                        f"Share of {noun} {verb} in {early} and {late}, respectively, was {p}% and {q}%. Corresponding totals were {u} and {v}.",
                        f"Our records list {p}% of {noun} as {verb} for {early}, then {q}% for {late}. Total {noun} in {early} = {u}. Total {noun} in {late} = {v}.",
                    ][i % 3]
                return [
                    f"In {early}, {p}% of {noun} were {verb}. In {late}, {q}% were {verb}. The total numbers of {noun} were {u} and {v}, respectively.",
                    f"{late} report on {noun} {verb} — {q}% (total {v}). Prior report for {early} — {p}% (total {u}).",
                    f"The share of {noun} that were {verb} changed from {p}% in {early} to {q}% in {late}. The {early} base is {u} and the {late} base is {v}.",
                    f"{noun.capitalize()} {verb}, by period. {early} = {p} percent of a total of {u}. {late} = {q} percent of a total of {v}.",
                ][style]

            shape = "[earlier total, later total, earlier count, later count]."

            def fact(a, b, kind="count", cmp=op, v=None, p=p, q=q):
                return {
                    "kind": kind,
                    "before": p,
                    "after": q,
                    "early_n": a,
                    "late_n": b,
                    "op": cmp,
                    "value": v,
                }

            if units:
                direction, sign = ("increased", 1) if q > p else ("decreased", -1)
                m = abs(F(str(q)) - F(str(p)))
                actual = m * 100 / F(str(p))
                v = m if i % 2 else actual
                for kind in ["points", "relative"]:
                    suffix = (
                        "percentage points"
                        if kind == "points"
                        else "percent relative to its initial level"
                    )
                    claim = f"The rate {direction} by {float(v):g} {suffix}."
                    claim = claim.replace(
                        f"{float(v):g} ", f"{str(float(v)).removesuffix('.0')} "
                    )
                    add(
                        group,
                        fact(None, None, kind, "=", float(v * sign)),
                        render(None, None),
                        claim,
                        shape,
                    )
                add(
                    group,
                    fact(None, None),
                    render(None, None),
                    f"The count of {noun} {verb} {pick(REL[op])}.",
                    shape,
                )
            else:
                claim = (
                    f"In absolute numbers, the {late} tally of {noun} {verb} {ALT[op]} the {early} tally."
                    if testing
                    else pick(
                        [
                            f"The number of {noun} {verb} {pick(REL[op])}.",
                            f"The count of {noun} {verb} in {late} {ALT[op]} that in {early}.",
                            f"From {early} to {late}, the absolute number of {noun} {verb} {pick(REL[op])}.",
                        ]
                    )
                )
                scale = 1000 if isinstance(p, float) else 100
                pa, pb = int(F(str(p)) * scale / 100), int(F(str(q)) * scale / 100)
                choices = list(itertools.product([1, 2, 3, 4, 5, 8, 10, 50], repeat=2))
                rng.shuffle(choices)
                if op == "=":
                    from math import gcd

                    g = gcd(pa, pb)
                    choices.append((pb // g, pa // g))
                for truth in (True, False):
                    c, e = next(
                        (c, e) for c, e in choices if OPS[op](e * pb, c * pa) == truth
                    )
                    add(
                        group,
                        fact(scale * c, scale * e),
                        render(scale * c, scale * e),
                        claim,
                        shape,
                    )
                opts = [(None, None), (None, scale * 10), (scale * 10, None)]
                if i % 4 in [0, 1] or op == "=":
                    a, b = None, None
                else:
                    a, b = opts[1 + i % 2]
                    if solve(fact(a, b))["verdict"] != MAYBE:
                        a, b = None, None
                add(group, fact(a, b), render(a, b), claim, shape)
        assert {r["answer"]["verdict"] for r in rows[-3:]} == {YES, NO, MAYBE}, rows[-1]
        mode = [
            "translate",
            "audit",
            "translate",
            "audit",
            "short",
            "audit",
            "translate",
        ][i % 7]
        for r in rows[-3:]:
            r["mode"] = mode
    # Answerable despite missing totals. Separate from triples, with both orientations.
    for j in range(12 if testing else 60):
        p = round((j + 2) * 0.9 + 0.1, 1)
        while (0, p) in blocked or p == int(p):
            p = round(p + 0.1, 1)
        blocked.add((0, p))
        u, v = (p, 0) if j % 2 else (0, p)
        x, y = pick(TEST if testing else TRAIN).split()
        ev = (
            f"Of all {x}, {u}% were {y} last winter versus {v}% this summer. Neither season has a published total."
            if testing
            else f"The share of {x} {y} went from {u}% to {v}%. Neither population size is available."
        )
        for op in ("<", ">"):
            d = {
                "kind": "count",
                "before": u,
                "after": v,
                "early_n": None,
                "late_n": None,
                "op": op,
                "value": None,
            }
            add(
                "control-" + str(j),
                d,
                ev,
                f"The actual number of {x} {y} {pick(REL[op])}.",
                "[earlier total, later total, earlier count, later count].",
            )
            rows[-1]["mode"] = ["audit", "translate", "short"][j % 3]
    assert len({r["id"] for r in rows}) == len(rows)
    rng.shuffle(rows)
    return rows


def export():
    blocked = old_pairs()
    train = make(412775, False, blocked)
    test = make(309816, True, blocked)
    assert not {x["id"] for x in train} & {x["id"] for x in test}
    for name, rows in [
        ("gold", test),
        ("train", train),
        ("inputs", [dict(id=r["id"], **r["input"]) for r in test]),
    ]:
        Path("data/" + name + ".jsonl").write_text(
            "".join(dumps(r) + "\n" for r in rows)
        )
    with open("data/TwoWorlds-Proof.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["prompt", "completion"])
        for r in train:
            mode = r["mode"]
            writer.writerow(
                [
                    r["input"][mode],
                    {
                        "translate": dumps(r["program"]),
                        "audit": dumps(r["answer"]),
                        "short": r["answer"]["verdict"],
                    }[mode],
                ]
            )
    print(
        Counter(r["mode"] for r in train),
        Counter(r["answer"]["verdict"] for r in train),
    )
    print(Counter(r["program"]["kind"] for r in test))
    print(*[r["input"][r["mode"]][-300:] for r in train[:3]], sep="\n")


if __name__ == "__main__":
    export()
