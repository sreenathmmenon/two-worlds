"""Exact proof engine. Its only input is the model's translation, never a label."""

import json
import operator
from fractions import Fraction as F
from math import lcm

OPS = {
    ">": operator.gt,
    "<": operator.lt,
    "=": operator.eq,
    ">=": operator.ge,
    "<=": operator.le,
}
YES, NO, MAYBE = "SUPPORTED", "CONTRADICTED", "INSUFFICIENT"
SCHEMA = """Translate this evidence and headline to a single JSON object for an exact checker. Use only these fields. For counts, percentage-point differences or relative percent changes use {"kind":"count" or "points" or "relative","before":earlier percent,"after":later percent,"early_n":earlier total or null,"late_n":later total or null,"op":"<" or ">" or "=" or "<=" or ">=","value":null for counts or signed claimed change}. Compare later count to earlier count, or signed change to value. For two sets use {"kind":"overlap","n":population,"a":first set size,"b":second set size,"op":comparison,"value":claimed intersection threshold}. Preserve the order of the named sets. Use numeric percentages on the 0 to 100 scale. No extra fields or prose."""
AUDIT = """Audit the draft against the supplied evidence only. Figures are exact and populations are positive whole numbers. Use SUPPORTED if it must hold, CONTRADICTED if it cannot hold, or INSUFFICIENT if both outcomes fit. Return JSON with keys check, missing, worlds, verdict, rewrite. For insufficient evidence give two hypothetical worlds, true first and false second. For other verdicts use an empty list. Write a short factual replacement based only on the evidence. Each world is """
SHORT = """Use only the given evidence. Figures are exact and populations are positive whole numbers. SUPPORTED means the claim must be true. CONTRADICTED means it must be false. INSUFFICIENT means either is possible. Check quantities, units and missing totals. Return exactly one label, without explanation."""


def dumps(x):
    return json.dumps(x, separators=(",", ":"), ensure_ascii=False)


def parse(s):
    def unique(pairs):
        d = dict(pairs)
        if len(d) != len(pairs):
            raise ValueError("Duplicate fields")
        return d

    return json.loads(
        s,
        object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)),
    )


def num(x):
    if type(x) not in (int, float) or abs(x) > 10**9:
        raise ValueError("Use a finite number")
    return F(str(x))


def integer(x, lo=0):
    if type(x) != int or not lo <= x <= 10**8:
        raise ValueError("Invalid whole number")
    return x


def require(v):
    if not v:
        raise ValueError("Unsupported or inconsistent evidence")


def fmt(v):
    v = F(v)
    return str(v) if 10**6 % v.denominator else str(float(v)).rstrip("0").rstrip(".")


def rates(d):
    return num(d["before"]) / 100, num(d["after"]) / 100


def validate(d):
    require(type(d) == dict and d.get("op") in OPS)
    k = d["kind"]
    if k == "overlap":
        require(set(d) == {"kind", "n", "a", "b", "op", "value"})
        n = integer(d["n"], 1)
        for key in ["a", "b", "value"]:
            require(integer(d[key]) <= n)
        return
    require(
        k in ("count", "points", "relative")
        and set(d) == {"kind", "before", "after", "early_n", "late_n", "op", "value"}
    )
    p, q = rates(d)
    for r, t in [(p, d["early_n"]), (q, d["late_n"])]:
        require(0 <= r <= 1)
        if t is not None:
            require((r * integer(t, 1)).denominator == 1)
    if k == "count":
        require(d["value"] is None)
    else:
        num(d["value"])
        if k == "relative":
            require(p > 0)


def witness(d, w):
    if (
        not isinstance(w, list)
        or len(w) != 4
        or any(type(x) != int or x < 0 for x in w)
    ):
        raise ValueError("Invalid world")
    a, b, x, y = w
    op = OPS[d["op"]]
    if d["kind"] == "overlap":
        require(a + b == d["a"] and a + x == d["b"] and sum(w) == d["n"])
        return op(a, d["value"])
    require(
        d["kind"] == "count"
        and a > 0
        and b > 0
        and d["early_n"] in (None, a)
        and d["late_n"] in (None, b)
    )
    require((F(x, a), F(y, b)) == rates(d))
    return op(y, x)


def count_worlds(d):
    p, q = rates(d)
    A, B = d["early_n"], d["late_n"]
    # Positive integer multiples of reduced fractions. Sample each possible order,
    # including equality even when the common numerator is far from the minimum.
    a, b = A or p.denominator, B or q.denominator
    x, y = int(a * p), int(b * q)
    pairs = [(a, b)]
    if A is None and p:
        pairs.append(((y // p.numerator + 1) * p.denominator, b))
        if y and y % p.numerator == 0:
            pairs.append((int(y / p), b))
    if B is None and q:
        pairs.append((a, (x // q.numerator + 1) * q.denominator))
        if x and x % q.numerator == 0:
            pairs.append((a, int(x / q)))
    if not A and not B and p and q:
        z = lcm(p.numerator, q.numerator)
        pairs.append((int(z / p), int(z / q)))
    # Prefer powers of ten for readable, easily checked witnesses.
    regular = []
    for scale in [100, 1000, 10000]:
        u, v = A or scale, B or scale
        for c, e in [
            (u, v),
            (u, B or v * 10),
            (A or u * 10, v),
            (u, B or v * 100),
            (A or u * 100, v),
        ]:
            if (c * p).denominator == (e * q).denominator == 1:
                regular.append((c, e))
    return [[c, e, int(c * p), int(e * q)] for c, e in regular + pairs]


def solve(d):
    validate(d)
    k, op, v = d["kind"], d["op"], d["value"]
    missing = None
    if k == "overlap":
        n, a, b = d["n"], d["a"], d["b"]
        lo, hi = max(0, a + b - n), min(a, b)
        worlds = [
            [t, a - t, b - t, n - a - b + t]
            for t in dict.fromkeys((lo, hi, v))
            if lo <= t <= hi
        ]
        check = f"At least max(0, {a} + {b} − {n}) = {lo} belong to both. At most min({a}, {b}) = {hi} do."
        rewrite = f"Between {lo} and {hi} of the {n} people are in both sets."
        ask = "Request the number who belong to both sets."
    else:
        p, q = rates(d)
        a, b = d["early_n"], d["late_n"]
        rewrite = f"The share moved from {d['before']}% to {d['after']}%."
        if k != "count":
            delta = (q - p) * 100
            actual = delta if k == "points" else delta / (p * 100) * 100
            unit = (
                "percentage points"
                if k == "points"
                else "percent relative to the starting rate"
            )
            check = f"The signed difference is {fmt(delta)} percentage points."
            if k == "relative":
                check += f" Dividing by {d['before']} and multiplying by 100 gives {fmt(actual)}%."
            rewrite += f" The signed change was {fmt(actual)} {unit}."
            return {
                "check": check,
                "missing": None,
                "worlds": [],
                "verdict": YES if OPS[op](actual, num(v)) else NO,
                "rewrite": rewrite,
            }
        worlds = count_worlds(d)
        ask = "Request " + (
            "both population totals."
            if not a and not b
            else "the earlier total."
            if not a
            else "the later total."
        )
        if a and b:
            x, y = int(a * p), int(b * q)
            check = f"Earlier = {d['before']}% of {a} = {x}. Later = {d['after']}% of {b} = {y}. Compare {y} {op} {x}."
            rewrite = f"The count went from {x} to {y}."
        else:
            check = "Compare the possible whole-number counts at the two exact rates."
            if a:
                check += f" The earlier count is {int(a * p)}."
            if b:
                check += f" The later count is {int(b * q)}."
            if not p or not q:
                check += " A zero rate fixes the count at zero. A positive rate implies at least one."
    by_truth = {}
    for w in worlds:
        by_truth.setdefault(witness(d, w), w)
    if len(by_truth) == 2:
        missing = ask
        pair = [by_truth[True], by_truth[False]]
        if k == "count":
            u, t = pair
            check = f"With totals {u[0]} and {u[1]}, counts go from {u[2]} to {u[3]}. With totals {t[0]} and {t[1]}, they go from {t[2]} to {t[3]}. Both preserve the rates."
        verdict = MAYBE
    else:
        pair = []
        verdict = YES if True in by_truth else NO
    return {
        "check": check,
        "missing": missing,
        "worlds": pair,
        "verdict": verdict,
        "rewrite": rewrite,
    }
