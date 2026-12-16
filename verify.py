"""Independent arithmetic oracle. No use of proof.solve or its witness functions."""

import collections
import csv
import json
from fractions import Fraction as F
from pathlib import Path


def check(a, op, b):
    return {"<": a < b, "=": a == b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]


def verify(d, answer):
    k = d["kind"]
    op = d["op"]
    v = d["value"]
    if k == "overlap":
        n, a, b = d["n"], d["a"], d["b"]
        possible = {
            check(x, op, v)
            for x in range(n + 1)
            if x <= a and x <= b and a + b - x <= n
        }
    else:
        p, q = F(str(d["before"])) / 100, F(str(d["after"])) / 100
        a, b = d["early_n"], d["late_n"]
        assert not a or (a * p).denominator == 1
        assert not b or (b * q).denominator == 1
        if k == "count":
            if a and b:
                possible = {check(q * b, op, p * a)}
            elif not p or not q:
                possible = {check(q, op, p)}
            elif not a and not b:
                possible = {True, False}
            else:
                known = int(a * p if a else b * q)
                step = q.numerator if a else p.numerator
                possible = {
                    check(z, op, known) if a else check(known, op, z)
                    for z in [
                        step,
                        (known // step + 1) * step,
                        max(step, known // step * step),
                    ]
                }
        else:
            possible = {
                check(
                    (q - p) * 100 if k == "points" else (q / p - 1) * 100, op, F(str(v))
                )
            }
    lab = (
        "INSUFFICIENT"
        if len(possible) == 2
        else "SUPPORTED"
        if True in possible
        else "CONTRADICTED"
    )
    assert lab == answer["verdict"], (d, answer)
    if len(possible) == 1:
        assert answer["worlds"] == [] and answer["missing"] is None
        return
    assert answer["missing"] and len(answer["worlds"]) == 2
    for i, w in enumerate(answer["worlds"]):
        assert all(type(t) == int and t >= 0 for t in w)
        h, j, x, y = w
        if k == "overlap":
            assert (
                h + j == a
                and h + x == b
                and sum(w) == n
                and check(h, op, v) == (i == 0)
            )
        else:
            assert (
                h * j
                and x == h * p
                and y == j * q
                and (not a or a == h)
                and (not b or b == j)
                and check(y, op, x) == (i == 0)
            )


def key(d):
    return (
        (d["n"], *sorted([d["a"], d["b"]]))
        if d["kind"] == "overlap"
        else tuple(sorted([d["before"], d["after"]]))
    )


def read(p):
    return [json.loads(l) for l in Path(p).read_text().splitlines()]


def main():
    train = read("data/train.jsonl")
    test = read("data/gold.jsonl")
    prior = Path.home() / "Documents/ChatGPT/Two-Worlds/data"
    for run in [train, test]:
        groups = collections.defaultdict(set)
        for r in run:
            verify(r["program"], r["answer"])
            groups[r["group"]].add(r["answer"]["verdict"])
        assert all(
            len(v) == (2 if g.startswith("control") else 3) for g, v in groups.items()
        )
    s1, s2 = ({key(r["program"]) for r in run} for run in [train, test])
    assert not s1 & s2
    for name in ["blind/records", "dev/records", "editorial/audit"]:
        prev = read(prior / (name + ".jsonl"))
        old = {
            tuple(sorted(x["facts"][:2]))
            if x["family"] != "overlap"
            else (x["facts"][0], *sorted(x["facts"][1:]))
            for x in prev
        }
        print(name, len(old & s1), len(old & s2))
        assert not old & s2
        if name != "editorial/audit":
            assert not old & s1
    with open("data/TwoWorlds-Proof.csv") as f:
        data = list(csv.DictReader(f))
    assert len(data) == len({r["prompt"] for r in data}) == len(train)
    for r, out in zip(train, data, strict=True):
        assert r["input"][r["mode"]] == out["prompt"]
        if r["mode"] == "short":
            assert out["completion"] == r["answer"]["verdict"]
        else:
            assert (
                json.loads(out["completion"])
                == r["program" if r["mode"] == "translate" else "answer"]
            )
    print("Independently verified", len(train), len(test))


if __name__ == "__main__":
    main()
