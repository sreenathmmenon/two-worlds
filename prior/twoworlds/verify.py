"""Independently evaluate the math, source constraints and exported model inputs."""

import csv
import hashlib
import json
import operator
import re
from collections import Counter, defaultdict
from math import gcd
from pathlib import Path

S, C, U = "SUPPORTED", "CONTRADICTED", "INSUFFICIENT"
OPS = {
    "up": operator.gt,
    "down": operator.lt,
    "flat": operator.eq,
    "min": operator.ge,
    "max": operator.le,
    "ge": operator.ge,
    "le": operator.le,
    "eq": operator.eq,
}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def seen_count(rate, total):
    if total is None:
        return None
    require(total > 0 and (total * rate) % 100 == 0, "invalid population")
    return rate * total // 100


def definite(r):
    """Finite enumeration for surveys. For counts with unknowns use divisibility and witnesses."""
    op = r["op"]
    if r["family"] == "overlap":
        n, a, b = r["facts"]
        possible = [
            i for i in range(n + 1) if a - i >= 0 and b - i >= 0 and n - a - b + i >= 0
        ]
        require(possible, "no feasible survey")
        outcomes = {OPS[op](i, r["num"]) for i in possible}
        return (S if True in outcomes else C) if len(outcomes) == 1 else U
    p, q, w, z = r["facts"]
    require(0 <= p <= 100 and 0 <= q <= 100, "invalid percentage")
    if op in ("points", "relative"):
        require(p > 0 and p != q, "unit change undefined")
        return (
            S
            if abs(q - p) * (100 if op == "relative" else 1)
            == r["num"] * (p if op == "relative" else 1)
            else C
        )

    # Unknown counts = all positive multiples of the reduced numerator, or {0}.
    def interval(rate, t):
        if rate == 0:
            return 0, 0
        if t is None:
            return rate // gcd(rate, 100), float("inf")
        v = seen_count(rate, t)
        return v, v

    low1, hi1 = interval(p, w)
    low2, hi2 = interval(q, z)
    if op == "flat":
        if hi1 == low1 == hi2 == low2:
            return S
        if hi1 < low2 or hi2 < low1:
            return C
        if hi1 == low1 and low1 % low2 != 0:
            return C
        if hi2 == low2 and low2 % low1 != 0:
            return C
        return U
    lo = OPS[op](low2, hi1)
    hi = OPS[op](hi2, low1)
    return U if lo != hi else S if lo else C


def world_truth(r, v):
    require(
        isinstance(v, list)
        and len(v) == 4
        and all(type(x) is int and x >= 0 for x in v),
        "invalid world",
    )
    if r["family"] == "overlap":
        n, a, b = r["facts"]
        require(
            sum(v) == n and v[0] + v[1] == a and v[0] + v[2] == b, "survey marginals"
        )
        return OPS[r["op"]](v[0], r["num"])
    p, q, left, right = r["facts"]
    a, b, x, y = v
    require(
        (left is None or a == left) and (right is None or b == right),
        "changed supplied totals",
    )
    require(
        a > 0 and b > 0 and p * a == 100 * x and q * b == 100 * y,
        "counts violate rates",
    )
    return OPS[r["op"]](y, x)


def proof_ok(r, answer):
    if not isinstance(answer, dict) or answer.get("verdict") != definite(r):
        return False
    if answer["verdict"] != U:
        return answer.get("worlds") == [] and answer.get("missing") is None
    try:
        return bool(answer["missing"]) and [
            world_truth(r, w) for w in answer["worlds"]
        ] == [True, False]
    except (TypeError, ValueError, KeyError):
        return False


def audit_text(r):
    e, claim, t = r["evidence"], r["claim"], r["target"]
    op = r["op"]
    nums = lambda s: list(map(int, re.findall(r"\d+", s)))
    if r["family"] == "overlap":
        n, a, b = r["facts"]
        require(sorted(nums(e)) == sorted([n, a, b]), "survey inputs")
        require(
            nums(claim) == [r["num"]]
            and {"eq": "exactly", "ge": "at least", "le": "at most"}[op]
            in claim.lower(),
            "survey operator",
        )
        require(nums(t["rewrite"]) == [max(0, a + b - n), min(a, b)], "bounds rewrite")
        require(
            nums(t["check"]) == [0, a, b, n, max(0, a + b - n), a, b, min(a, b)],
            "bounds check",
        )
        return
    p, q, a, b = r["facts"]
    for time in r["times"]:
        e = e.replace(time, "")
    require(
        sorted(nums(e.replace("in every 100", "")))
        == sorted(k for k in [p, q, a, b] if k is not None),
        "evidence numbers",
    )
    if op in ("points", "relative"):
        require(
            (
                f"{r['num']} percentage points"
                if op == "points"
                else f"{r['num']}% relative"
            )
            in claim,
            "amount",
        )
        require(("rose" in claim or "increase" in claim) == (p < q), "direction")
    else:
        choices = {
            "up": [" outnumbered those ", " rose ", " higher than "],
            "down": [" were fewer than those ", " fell ", " lower than "],
            "flat": [" stayed the same ", " equal to "],
            "max": [
                " were no more numerous than those ",
                " did not rise ",
                " no larger than ",
            ],
            "min": [
                " were at least as numerous as those ",
                " did not fall ",
                " no smaller than ",
            ],
        }
        require(
            any(v in claim.replace(".", " ") for v in choices[op]), "operator surface"
        )
    rewrite = t["rewrite"]
    for time in r["times"]:
        rewrite = rewrite.replace(time, "")
    if r["family"] == "units":
        require(
            nums(rewrite) == [abs(p - q)] and ("rose" in rewrite) == (q > p),
            "point change rewrite",
        )
        if op in ("points", "relative"):
            require(
                nums(t["check"])
                == [abs(q - p), abs(q - p), p, 100, abs(q - p) * 100 // p],
                "relative math",
            )
    elif a and b:
        val1, val2 = seen_count(p, a), seen_count(q, b)
        require(
            nums(rewrite) == [val1, val2]
            and nums(t["check"]) == [p, a, val1, q, b, val2],
            "count computation",
        )
    else:
        require(nums(rewrite) == [p, q], "rate rewrite")
        if a and t["verdict"] != U:
            require(nums(t["check"]) == [p, q // gcd(q, 100)], "first fixed")
        if b and t["verdict"] != U:
            require(nums(t["check"]) == [p // gcd(p, 100), q], "second fixed")


def verify_record(r):
    require(proof_ok(r, r["target"]), "wrong label or proof")
    require(
        digest((r["evidence"] + "\n" + r["claim"]).encode())[:16] == r["id"],
        "prompt hash",
    )
    audit_text(r)


def verify():
    root = Path("data")
    ids, src, ctx = set(), set(), set()
    totals = {}
    for phase, count in [("train", 1500), ("dev", 180), ("holdout", 300)]:
        folder = root / phase
        rows = list(
            map(json.loads, (folder / "records.jsonl").read_text().splitlines())
        )
        require(len(rows) == count, "row count")
        groups = defaultdict(list)
        for r in rows:
            try:
                verify_record(r)
            except Exception as exc:
                raise ValueError((phase, r["id"], str(exc))) from exc
            require(r["id"] not in ids, "duplicate input")
            ids.add(r["id"])
            groups[r["group"]].append(r["target"]["verdict"])
        require(
            all(sorted(v) == sorted([S, C, U]) for v in groups.values()),
            "unbalanced groups",
        )
        sources = {tuple(r["source"]) for r in rows}
        contexts = {tuple(r["context"]) for r in rows}
        require(not (sources & src or contexts & ctx), "split collision")
        src.update(sources)
        ctx.update(contexts)
        if phase == "train":
            with open(folder / "TwoWorlds-v1.csv", newline="") as f:
                train = list(csv.DictReader(f))
            require(len(train) == len(rows), "upload length")
            for r, line in zip(rows, train):
                require(set(line) == {"prompt", "completion"}, "schema")
                require(
                    line["prompt"].endswith(
                        "Evidence: " + r["evidence"] + "\nClaim: " + r["claim"]
                    ),
                    "prompt",
                )
                if r["mode"] == "short":
                    require(line["completion"] == r["target"]["verdict"], "label")
                else:
                    require(json.loads(line["completion"]) == r["target"], "target")
        else:
            inputs = list(
                map(json.loads, (folder / "inputs.jsonl").read_text().splitlines())
            )
            require(len(inputs) == len(rows), "eval length")
            for r, m in zip(rows, inputs):
                require(
                    set(m) == {"id", "short", "audit"} and m["id"] == r["id"],
                    "label leak",
                )
                require(
                    all(
                        m[k].endswith(
                            "Evidence: " + r["evidence"] + "\nClaim: " + r["claim"]
                        )
                        for k in ["audit", "short"]
                    ),
                    "eval prompt",
                )
        totals[phase] = dict(
            examples=len(rows),
            groups=len(groups),
            labels=dict(Counter(r["target"]["verdict"] for r in rows)),
            families=dict(Counter(r["family"] for r in rows)),
            modes=dict(Counter(r["mode"] for r in rows)),
            worlds=sum(len(r["target"]["worlds"]) for r in rows),
        )
    totals["sha256"] = {
        str(p): digest(p.read_bytes())
        for p in sorted(root.glob("*/*"))
        if p.is_file() and p.parent.name in ("train", "dev", "holdout")
    }
    return totals


if __name__ == "__main__":
    result = verify()
    Path("evidence/verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
