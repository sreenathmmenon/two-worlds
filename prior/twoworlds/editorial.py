"""An editorial pass adds realistic user requests, linked populations, and explicit proofs."""

import csv
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from twoworlds.build import (
    RESERVED,
    C,
    S,
    U,
    answer,
    cmp,
    create,
    digest,
    dump,
    prompt,
    witness,
)
from twoworlds.verify import proof_ok, require, verify, verify_record

STYLES = [
    "Can I publish this sentence? Check the exact numbers below and give me the strongest sentence the evidence supports.",
    "I'm preparing the morning briefing. Review the draft carefully. If the evidence is inconclusive, show two possible cases that explain why.",
    "Which of SUPPORTED, CONTRADICTED or INSUFFICIENT applies to this line in our report? Explain the decisive calculation. Do not infer any missing facts.",
    "Please audit this caption. Keep every observed quantity fixed and give me a publication-ready correction.",
    "A colleague proposed the following sentence. What can readers legitimately infer? Include the calculation and flag any missing information.",
    "Check this summary against the numbers. I need a short editorial ruling with evidence and a safe alternative.",
    "Does the claim follow, fail, or depend on information we don't have? Show how to verify your decision.",
    "A reviewer challenged this headline. Settle the question using only the facts below. Any alternative populations must be identified as hypothetical.",
]
PHRASE = {
    "up": "rose",
    "down": "fell",
    "min": "did not decrease",
    "max": "did not increase",
    "flat": "remained unchanged",
}
DESK = [
    ("maintenance calls", "resolved"),
    ("subscriptions", "renewed"),
    ("permits", "granted"),
    ("event passes", "used"),
    ("loans of equipment", "extended"),
    ("guest seats", "occupied"),
    ("bus journeys", "delayed"),
    ("proposal drafts", "revised"),
    ("project milestones", "met"),
    ("reservations", "confirmed"),
    ("museum passes", "sold online"),
    ("garden plots", "occupied"),
    ("review requests", "completed"),
    ("reusable cups", "returned"),
    ("lake surveys", "completed"),
    ("footpaths", "resurfaced"),
]


def linked(rng, excluded):
    for i in range(200):
        op = rng.choice(list(PHRASE))
        while True:
            p, q = rng.randrange(4, 92), rng.randrange(4, 92)
            if p == q or (p, q) in RESERVED or ("rate", p, q) in excluded:
                continue
            worlds = witness(rng, p, q, op)
            if not worlds:
                continue
            # Pick integer volume ratios that reverse the truth while retaining the exact two rates.
            candidates = [
                (a, b)
                for a, b in [
                    (1, 1),
                    (1, 2),
                    (2, 1),
                    (1, 3),
                    (3, 1),
                    (3, 2),
                    (2, 3),
                    (q, p),
                ]
            ]
            alternatives = [
                [
                    pair
                    for pair in candidates
                    if cmp(p * pair[0], q * pair[1], op) == truth
                ]
                for truth in (True, False)
            ]
            if all(alternatives):
                break
        key = ("rate", p, q)
        excluded.add(key)
        noun, status = rng.choice(DESK)
        when = rng.choice(
            [
                ("the first survey", "the follow-up"),
                ("the old report", "the update"),
                ("the opening week", "the closing week"),
            ]
        )
        x, y = when
        intro = rng.choice(
            [
                f"In {x}, {p}% of {noun} were {status}. In {y} the share was {q}%.",
                f"We recorded the share of {noun} that were {status}. It was {q}% in {y}, compared with {p}% in {x}.",
                f"The two reports cover {noun}. The percentage that were {status} changed from {p}% to {q}% in chronological order.",
            ]
        )
        claim = f"The actual number of {noun} that were {status} {PHRASE[op]}."
        rewrite = f"The share of {noun} that were {status} changed from {p}% to {q}%."
        for lab in [S, C, U]:
            ratio = None
            if lab == U:
                note = rng.choice(
                    [
                        "The source gives neither total.",
                        "The reports do not say how their total volumes compare.",
                        "The underlying totals were omitted.",
                    ]
                )
                check = "A rate alone does not determine the number. The two hypothetical pairs of totals yield opposite answers."
                target = answer(
                    check, U, rewrite, worlds, "The total volumes or their ratio."
                )
            else:
                a, b = rng.choice(alternatives[int(lab == C)])
                ratio = [a, b]
                note = rng.choice(
                    [
                        f"The ratio of total {noun} in the earlier period to those in the later period was {a} to {b}.",
                        f"For every {a} {noun} in the earlier total there were {b} in the later total."
                        if a != 1
                        else (
                            f"Total volume in the later period was {b} times the earlier volume."
                            if b != 1
                            else "The two totals were equal."
                        ),
                        f"The absolute totals were omitted. Their ratio, earlier to later, was {a}:{b}.",
                    ]
                )
                check = f"Use proportional totals of {100 * a} and {100 * b}. The corresponding counts are {p * a} and {q * b}. Scaling both by the same positive factor preserves their ordering."
                target = answer(check, lab, rewrite)
            ev = intro + " " + note
            yield dict(
                family="counts",
                facts=[p, q, None, None],
                ratio=ratio,
                context=[noun, status],
                times=list(when),
                op=op,
                evidence=ev,
                claim=claim,
                target=target,
                id=digest(ev + "\n" + claim)[:16],
                source=list(key),
                mode="editor",
                group=f"train-linked-{i:03d}",
            )


def check_linked(r):
    p, q, _, _ = r["facts"]
    ratio = r["ratio"]
    t = r["target"]
    require(f"{p}%" in r["evidence"] and f"{q}%" in r["evidence"], "rate text")
    require(PHRASE[r["op"]] in r["claim"], "claim")
    if ratio is None:
        require(proof_ok(r, t), "invalid unknown proof")
    else:
        a, b = ratio
        require(a > 0 and b > 0, "ratio")
        # Independent comparison by rational multiplier, without using the generator comparator.
        from fractions import Fraction

        delta = Fraction(q * b, a) - p
        true = {
            "up": delta > 0,
            "down": delta < 0,
            "min": delta >= 0,
            "max": delta <= 0,
            "flat": delta == 0,
        }[r["op"]]
        require(
            t["verdict"] == (S if true else C) and t["worlds"] == [], "ratio result"
        )
        require(
            f"{a}:{b}" in r["evidence"]
            or f"{a} to {b}" in r["evidence"]
            or f"every {a} " in r["evidence"]
            and f"there were {b} " in r["evidence"]
            or a == b == 1
            and "two totals were equal" in r["evidence"]
            or a == 1
            and f"was {b} times" in r["evidence"],
            "volume wording",
        )
        require(
            f"{100 * a} and {100 * b}." in t["check"]
            and f"{p * a} and {q * b}." in t["check"],
            "calculation",
        )
    require(f"from {p}% to {q}%" in t["rewrite"], "rewrite")


def explain(r):
    t = r["target"]
    if r["family"] == "overlap":
        l, h = t["rewrite"].split()[1:4:2]
        if t["worlds"]:
            w, z = t["worlds"]
            extra = f"The overlap can be {w[0]} or {z[0]}. Both tables preserve the survey totals."
        else:
            extra = f"The possible overlap is the entire interval from {l} through {h}. The claim must be checked against both endpoints."
    elif t["worlds"]:
        a, b = t["worlds"]
        extra = (
            f"In one possible case the counts move from {a[2]} to {a[3]}, making the draft true. "
            f"In another they move from {b[2]} to {b[3]}, making it false. Neither population is asserted as observed."
        )
    elif r["family"] == "units":
        extra = "The point change is the difference in rates. Relative change divides that difference by the starting rate."
    elif "ratio" in r:
        extra = "Knowing the ratio of the totals is enough even though the actual totals are absent."
    else:
        extra = "This draft concerns the number of cases. A change in the rate can differ from a change in the count."
    decision = {
        U: "The evidence leaves the claim open.",
        C: "The claim conflicts with the figures.",
        S: "The figures support the claim.",
    }[t["verdict"]]
    return f"{t['check']} {extra} {decision}"


def render(r, rng):
    if r["mode"] == "short":
        return prompt(r, True), r["target"]["verdict"]
    t = r["target"]
    explanation = explain(r)
    if r["mode"] == "audit":
        obj = dict(t, check=explanation)
        return prompt(r, False), json.dumps(obj, ensure_ascii=False)
    instruction = rng.choice(STYLES)
    query = f"{instruction} Treat the data as exact. Each population is a positive whole number.\n\nSource\n{r['evidence']}\n\nDraft\n{r['claim']}"
    response = explanation
    if t["worlds"]:
        w, z = t["worlds"]
        if r["family"] == "overlap":
            more = f"In the order both, {r['context'][0]} only, {r['context'][1]} only, neither, the two hypothetical tables are {w} and {z}."
        else:
            p, q, _, _ = r["facts"]
            more = (
                f"Possible case A: {p}% of {w[0]} gives {w[2]}, and {q}% of {w[1]} gives {w[3]}. "
                f"Possible case B: {p}% of {z[0]} gives {z[2]}, and {q}% of {z[1]} gives {z[3]}."
            )
        response += f"\n\n{more}\n\nMissing evidence: {t['missing']}"
    return (
        query,
        response + f"\n\nVerdict: {t['verdict']}\nSuggested wording: {t['rewrite']}",
    )


def generate():
    verify()
    data = create()
    rows = data["train"]
    rng = random.Random(702617)
    excluded = {tuple(r["source"]) for rr in data.values() for r in rr}
    rows.extend(linked(rng, excluded))
    # Keep a majority of the original full structured targets. Add prose for natural editorial requests.
    natural = set(
        rng.sample(sorted({r["group"] for r in rows if r["mode"] == "audit"}), 100)
    )
    for r in rows:
        if "ratio" in r:
            check_linked(r)
        else:
            verify_record(r)
        if r["group"] in natural:
            r["mode"] = "editor"
    rng.shuffle(rows)
    pairs = [dict(zip(["prompt", "completion"], render(r, rng))) for r in rows]
    require(
        len({r["id"] for r in rows}) == len(set(p["prompt"] for p in pairs)) == 2100,
        "duplicates",
    )
    require(
        all(
            set(r["id"] for r in data[s]).isdisjoint(r["id"] for r in rows)
            for s in ["dev", "holdout"]
        ),
        "leak",
    )
    for r, pair in zip(rows, pairs):
        require(
            r["target"]["verdict"] in pair["completion"]
            and r["claim"] in pair["prompt"]
            and r["evidence"] in pair["prompt"],
            "text",
        )
        if r["mode"] == "audit":
            decoded = json.loads(pair["completion"])
            require(proof_ok(r, decoded), "bad json proof")
    return rows, pairs


def save():
    rows, pairs = generate()
    d = Path("data/editorial")
    d.mkdir(exist_ok=True)
    path = d / "TwoWorlds-Editorial.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(pairs)
    with path.open(newline="") as f:
        require(list(csv.DictReader(f)) == pairs, "csv roundtrip")
    (d / "audit.jsonl").write_text("".join(dump(r) + "\n" for r in rows))
    summary = dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        rows=len(rows),
        groups=len(set(r["group"] for r in rows)),
        worlds=sum(len(r["target"]["worlds"]) for r in rows),
        modes=dict(Counter(r["mode"] for r in rows)),
        labels=dict(Counter(r["target"]["verdict"] for r in rows)),
    )
    print(summary)
    Path("evidence/editorial.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    save()
