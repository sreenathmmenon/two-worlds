"""Rephrase only the original audit training rows as short, grounded editorial notes."""

import csv, hashlib, sys
from pathlib import Path
from collections import Counter

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root))
from proof import solve
from verify import read, verify


def prompt(ev, claim):
    return (
        "You are the numbers editor. Use only the evidence below. Treat rates as exact and populations as positive whole numbers. Start with SUPPORTED, CONTRADICTED or INSUFFICIENT. Show the decisive calculation. If the claim cannot be settled, show two hypothetical cases, true first and false second, and ask for the missing fact. End with a defensible replacement sentence.\nEvidence: "
        + ev
        + "\nHeadline: "
        + claim
    )


def answer(p):
    d = solve(p)
    verify(p, d)
    out = [d["verdict"]]
    if p["kind"] == "count" and d["worlds"]:
        for label, (a, b, x, y) in zip(["True", "False"], d["worlds"], strict=True):
            out.append(
                f"{label} case (hypothetical). {p['before']}% of {a} is {x}. {p['after']}% of {b} is {y}."
            )
    elif p["kind"] == "overlap" and d["worlds"]:
        out.append(d["check"])
        for label, (both, left, right, neither) in zip(
            ["True", "False"], d["worlds"], strict=True
        ):
            out.append(
                f"{label} case (hypothetical). {both} in both, {left} in the first only, {right} in the second only and {neither} in neither."
            )
    elif p["kind"] == "count" and p["early_n"] and p["late_n"]:
        a, b = p["early_n"], p["late_n"]
        out.append(
            f"{p['before']}% of {a} is {round(p['before'] * a / 100)}. {p['after']}% of {b} is {round(p['after'] * b / 100)}."
        )
    else:
        out.append(d["check"])
    if d["missing"]:
        out.append(d["missing"])
    out.append("Suggested wording. " + d["rewrite"])
    return "\n".join(out)


if __name__ == "__main__":
    rows = read(root / "data/train.jsonl")
    out = [
        (prompt(r["evidence"], r["claim"]), answer(r["program"]))
        for r in rows
        if r["mode"] == "audit"
    ]
    assert len(out) == 1069 == len(set(a for a, b in out))
    assert all("{" not in a + b and "}" not in a + b for a, b in out)
    path = here / "Two-Worlds-Editorial-Notes.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prompt", "completion"])
        w.writerows(out)
    print(
        Counter(b.splitlines()[0] for a, b in out),
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )
    print(out[2][1])
