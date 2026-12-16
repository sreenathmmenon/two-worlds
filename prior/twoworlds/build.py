"""Construct original, exact, counterfactual comparisons. Run from project root."""

import csv
import hashlib
import json
import random
from fractions import Fraction
from itertools import product
from math import lcm
from pathlib import Path

S, C, U = "SUPPORTED", "CONTRADICTED", "INSUFFICIENT"
LABELS = (S, C, U)
NAMES = ("counts", "units", "overlap")
SIZES = {"train": (300, 120, 80), "dev": (36, 12, 12), "holdout": (60, 24, 16)}
SHORT = (
    "Use only the given evidence. Figures are exact and populations are positive whole numbers. "
    "SUPPORTED means the claim must be true. CONTRADICTED means it must be false. "
    "INSUFFICIENT means either is possible. Check quantities, units and missing totals. "
    "Return exactly one label, without explanation."
)
FULL = (
    "Audit the draft against the supplied evidence only. Figures are exact and populations are positive whole numbers. "
    "Use SUPPORTED if it must hold, CONTRADICTED if it cannot hold, or INSUFFICIENT if both outcomes fit. "
    "Return JSON with keys check, missing, worlds, verdict, rewrite. For insufficient evidence give two "
    "hypothetical worlds, true first and false second. For other verdicts use an empty list. "
    "Write a short factual replacement based only on the evidence."
)
SCHEMA = {
    "counts": "Each world is [earlier total, later total, earlier count, later count].",
    "units": "Each world is [earlier total, later total, earlier count, later count].",
    "overlap": "Each world is [both, first only, second only, neither].",
}
CONTEXTS = {
    "train": """invoices|paid early;orders|collected;parcels|delivered on time;deliveries|delayed;books|renewed;members|active;voters|registered online;requests|resolved;seats|reserved;tickets|resold;seeds|sprouted;films|subtitled;shifts|filled;applications|approved;homes|connected;items|repaired;buildings|inspected;journeys|cancelled;visits|booked online;files|archived;entries|shortlisted;vacancies|filled;songs|downloaded;rentals|extended;classes|full;trains|late;rooms|occupied;machines|idle;cars|electric;payments|refunded;listings|verified;stations|staffed;articles|translated;stores|open;offers|accepted;reports|reviewed;flights|diverted;shipments|returned;records|digitized;matches|drawn""",
    "dev": """bicycles|rented;parcels at the depot|damaged;households|reached;parcels of land|cultivated;campgrounds|open;concerts|sold out;spaces|available;bridges|inspected""",
    "holdout": """exhibits|on loan;submissions|withdrawn;conference badges|collected;boats|chartered;buses|accessible;factories|certified;desks|occupied;workshops|cancelled;trainees|placed;districts|represented;precincts|counted;rewards|redeemed;libraries|renovated;plants|flowering;devices|recycled;routes|suspended;packages|repacked;restaurants|listed;positions|remote;sessions|recorded""",
}
PAIRS = {
    "train": "jazz|folk;sculpture|watercolors;tea|coffee;chess|tennis;dance|painting;drama|film;podcasts|radio;cycling|walking;camping|hiking;coding|writing;reading|cooking;jogging|swimming;baking|gardening;comedy|poetry;rugby|hockey;kites|drones",
    "dev": "piano|violin;crochet|knitting;skiing|skating;print|audio",
    "holdout": "opera|ballet;climbing|rowing;calligraphy|origami;animation|comics;sailing|kayaking;ceramics|photography;robotics|astronomy;badminton|squash",
}
PERIODS = {
    "train": [
        ("January", "April"),
        ("June", "July"),
        ("Q1", "Q3"),
        ("2021", "2024"),
        ("March", "May"),
        ("2022", "2025"),
        ("August", "December"),
        ("2019", "2020"),
    ],
    "dev": [("February", "October"), ("Q2", "Q4")],
    "holdout": [
        ("spring", "autumn"),
        ("2017", "2023"),
        ("week one", "week six"),
        ("September", "November"),
    ],
}
RESERVED = {
    (20, 25),
    (10, 20),
    (40, 50),
    (30, 40),
    (20, 40),
    (25, 30),
    (50, 60),
    (20, 30),
    (0, 25),
    (0, 2),
    (65, 70),
    (5, 8),
}


def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()


def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def cmp(a, b, op):
    return {"up": b > a, "down": b < a, "flat": b == a, "min": b >= a, "max": b <= a}[
        op
    ]


def prompt(r, short):
    schema = SCHEMA[r["family"]]
    if r["family"] == "overlap":
        x, y = r["context"]
        schema = f"Each world is [both, {x} only, {y} only, neither]."
    return (
        (SHORT if short else FULL + " " + schema)
        + "\nEvidence: "
        + r["evidence"]
        + "\nClaim: "
        + r["claim"]
    )


def context(rng, split, overlap=False):
    return rng.choice((PAIRS if overlap else CONTEXTS)[split].split(";")).split("|")


def render_rates(split, style, ctx, times, p, q, a, b):
    x, y = times
    noun, part = ctx

    def val(t):
        return str(t) if t is not None else "unreported"

    def long(t, k, v):
        if v is None:
            return f"In {t}, {k}% of the {noun} were {part}."
        return f"In {t}, {k}% of {v} {noun} were {part}."

    dates = f"{x} followed by {y}"
    if split == "dev":
        return [
            f"Across {x} and {y}, shares of {noun} that were {part} measured {p}% and {q}% respectively. Population sizes in that order: {val(a)}, {val(b)}.",
            f"Indicator: {noun} that were {part} (percent of all {noun}). {y}: {q} percent, base {val(b)}. Previous reading, {x}: {p} percent, base {val(a)}.",
        ][style % 2]
    if split == "holdout":
        return [
            f"The {y} bulletin puts the proportion of {noun} that were {part} at {q}%, compared with {p}% back in {x}. The underlying totals for {x} and {y} are {val(a)} and {val(b)}, respectively.",
            f"Of all {noun}, the fraction that were {part} was {p} in every 100 in {x} and {q} in every 100 in {y}. Total {noun} recorded: {x} = {val(a)}, {y} = {val(b)}.",
            f"An editor is comparing {noun} across two periods. The share that were {part} went from {p}% ({x}, total {val(a)}) to {q}% ({y}, total {val(b)}).",
            f"Coverage note for {noun}. Denominators, most recent first: {val(b)} in {y}, {val(a)} in {x}. Percentages that were {part}, oldest first: {p}%, {q}%.",
        ][style % 4]
    return [
        long(x, p, a) + " " + long(y, q, b),
        f"{noun.title()} | {x} | {y}\nTotal | {val(a)} | {val(b)}\nShare {part} | {p}% | {q}%",
        f"The share of {noun} that were {part} moved from {p}% in {x} to {q}% in {y}. Total {noun}: {val(a)} then {val(b)}.",
        f"Period,all {noun},percent {part}\n{y},{val(b)},{q}%\n{x},{val(a)},{p}%",
        long(y, q, b) + " Earlier figures: " + long(x, p, a),
        f"{dates}. Total {noun} in period order: {val(a)} and {val(b)}. The percentages that were {part} were {p}% and {q}%, in that order.",
        f"{x} -> {y}\nMeasure: {noun} that were {part}\nPercent: {p} -> {q}\nPopulation: {val(a)} -> {val(b)}",
        f"Of the {noun} in {y} (total {val(b)}), {q}% were {part}. The comparable fraction in {x} (total {val(a)}) was {p}%.",
    ][style % 8]


def count_claim(split, style, ctx, times, op):
    noun, part = ctx
    x, y = times
    simple = {
        "up": "rose",
        "down": "fell",
        "flat": "stayed the same",
        "min": "did not fall",
        "max": "did not rise",
    }[op]
    words = {
        "up": "higher than",
        "down": "lower than",
        "flat": "equal to",
        "min": "no smaller than",
        "max": "no larger than",
    }[op]
    if split == "dev":
        return f"The total count of {noun} that were {part} in {y} was {words} the figure in {x}."
    if split == "holdout":
        return [
            f"In absolute terms, the tally of {noun} that were {part} {simple} between {x} and {y}.",
            f"Looking at individual {noun} that were {part}, the {y} figure was {words} the {x} figure.",
            f"The actual number of {noun} that were {part} in {y} was {words} the earlier count in {x}.",
        ][style % 3]
    if style in (4, 9):
        verb = {
            "up": "outnumbered those",
            "down": "were fewer than those",
            "flat": "matched the number",
            "min": "were at least as numerous as those",
            "max": "were no more numerous than those",
        }[op]
        if op != "flat":
            return f"The {noun} that were {part} in {y} {verb} in {x}."
    if style == 7:
        return (
            f"In {y} the absolute number of {noun} that were {part} was {words} in {x}."
        )
    return [
        f"The number of {noun} that were {part} {simple} from {x} to {y}.",
        f"The tally of {noun} that were {part} in {y} was {words} the one in {x}.",
        f"Between {x} and {y}, the total number of {noun} that were {part} {simple}.",
        f"The count of {noun} that were {part} {simple} in {y} compared with {x}.",
    ][style % 4]


def answer(check, verdict, rewrite, worlds=None, missing=None):
    return dict(
        check=check,
        missing=missing,
        worlds=worlds or [],
        verdict=verdict,
        rewrite=rewrite,
    )


def rate_rewrite(ctx, times, p, q):
    return f"The share of {ctx[0]} that were {ctx[1]} was {p}% in {times[0]} and {q}% in {times[1]}."


def feasible(p, q):
    # Include an exact equality even for coprime rates.
    common = lcm(p, q)
    for a, b in list(product((100, 200, 300, 400, 500, 800, 1000, 2000), repeat=2)) + [
        (100 * common // p, 100 * common // q)
    ]:
        yield [a, b, p * a // 100, q * b // 100]


def witness(rng, p, q, op):
    options = list(feasible(p, q))
    yes = [w for w in options if cmp(w[2], w[3], op)]
    no = [w for w in options if not cmp(w[2], w[3], op)]
    if not yes or not no:
        return []
    # Sometimes fix the first total. Short proofs are easier for an editor to verify.
    if rng.random() < 0.55:
        yes.sort(key=lambda w: sum(w[:2]))
        no.sort(key=lambda w: sum(w[:2]))
        return [yes[0], no[0]]
    return [rng.choice(yes), rng.choice(no)]


def build_counts(rng, split, i, p, q, ctx, times):
    op = rng.choice(["up", "down", "up", "down", "flat", "min", "max"])
    w = witness(rng, p, q, op)
    if not w:
        return []
    style = rng.randrange(8)
    claim = count_claim(split, rng.randrange(12), ctx, times, op)
    rows = []
    for lab, world in [(U, None), (S, w[0]), (C, w[1])]:
        m, n = p, q
        a = b = None
        missing = None
        worlds = []
        if lab == U:
            worlds = w
            # A shared known denominator in both worlds can be disclosed.
            if i % 3 == 0:
                pairs = list(feasible(p, q))
                for k in [i % 2, 1 - i % 2]:
                    alt = next(
                        (
                            z
                            for z in pairs
                            if z[k] == w[0][k] and not cmp(z[2], z[3], op)
                        ),
                        None,
                    )
                    if alt:
                        worlds = [w[0], alt]
                        if k == 0:
                            a = w[0][0]
                        else:
                            b = w[0][1]
                        break
            missing = (
                "Total "
                + ctx[0]
                + " in "
                + (" and ".join(t for t, v in zip(times, (a, b)) if v is None))
                + "."
            )
            check = "Both hypothetical pairs of totals match the evidence but give different verdicts."
        elif (
            i % 7 == 2
            and (op != "flat" or lab == C)
            and min(p, q) < max(Fraction(p, 100).numerator, Fraction(q, 100).numerator)
        ):
            # Known small count plus an exact unknown-denominator rate. Integrality bounds the answer.
            rising = p < Fraction(q, 100).numerator
            if rising:
                a = 100
                bound = Fraction(q, 100).numerator
                check = f"{p} earlier. The later count is a positive multiple of {bound}, so it is larger."
            else:
                b = 100
                bound = Fraction(p, 100).numerator
                check = f"The earlier count is a positive multiple of {bound}, so it exceeds {q} later."
            if (cmp(0, 1, op) if rising else cmp(1, 0, op)) != (lab == S):
                a, b, v, z = world
                check = f"{p}% of {a} = {v}; {q}% of {b} = {z}."
        elif i % 5 == 0 and op != "flat":
            # One zero rate and one strictly positive rate settle a strict or weak direction.
            rising = (op in ("up", "min")) == (lab == S)
            m, n = (0, q) if rising else (p, 0)
            check = (
                "The earlier count is zero and the later count positive."
                if rising
                else "The earlier count is positive and the later count zero."
            )
        elif i % 5 == 1 and op == "flat" and lab == S:
            m = n = 0
            check = "Both counts must be zero."
        else:
            a, b, v, z = world
            check = f"{p}% of {a} = {v}; {q}% of {b} = {z}."
        evidence = render_rates(split, style, ctx, times, m, n, a, b)
        rewrite = rate_rewrite(ctx, times, m, n)
        if a and b:
            rewrite = f"The number of {ctx[0]} that were {ctx[1]} was {v} in {times[0]} and {z} in {times[1]}."
        rows.append(
            dict(
                family="counts",
                facts=[m, n, a, b],
                op=op,
                evidence=evidence,
                claim=claim,
                target=answer(check, lab, rewrite, worlds, missing),
            )
        )
    return rows


def build_units(rng, split, i, p, q, ctx, times):
    worlds = witness(rng, p, q, "up" if p < q else "down")
    if not worlds:
        return []
    evidence = render_rates(split, rng.randrange(8), ctx, times, p, q, None, None)
    points = abs(q - p)
    relative = 100 * points // p
    assert 100 * points % p == 0 and relative != points
    action = "rose" if q > p else "fell"
    direction = "increase" if q > p else "decrease"
    check = f"{points} percentage points; {points} / {p} x 100 = {relative}% relative {direction}."
    rewrite = f"The share of {ctx[0]} that were {ctx[1]} {action} by {points} percentage points."
    rows = []
    mode = "points" if i % 2 else "relative"
    for lab in [S, C, U]:
        op = mode
        num = None
        if lab == U:
            op = "up" if p < q else "down"
            claim = count_claim(split, rng.randrange(12), ctx, times, op)
            target = answer(
                "The rates permit either count comparison.",
                U,
                rewrite,
                worlds,
                "Total " + ctx[0] + " in each period.",
            )
        else:
            if lab == C and i % 3 == 0:
                op = "relative" if mode == "points" else "points"
            num = relative if op == "relative" else points
            if lab == C:
                num = (
                    (points if op == "relative" else relative)
                    if i % 3 != 1
                    else num + rng.randint(1, 4)
                )
            amount = (
                f"{num} percentage points"
                if op == "points"
                else f"{num}% relative to the earlier rate"
            )
            claim = {
                "train": rng.choice(
                    [
                        f"The rate {action} by {amount}.",
                        f"The measured {direction} in the share was {amount}.",
                        f"From {times[0]} to {times[1]}, the proportion {action} by {amount}.",
                    ]
                ),
                "dev": f"The published share {action} by precisely {amount}.",
                "holdout": f"Using {times[0]} as the baseline, the {direction} in this percentage came to {amount}.",
            }[split]
            target = answer(check, lab, rewrite)
        rows.append(
            dict(
                family="units",
                facts=[p, q, None, None],
                op=op,
                num=num,
                evidence=evidence,
                claim=claim,
                target=target,
            )
        )
    return rows


def build_overlap(rng, split, i, ctx, values):
    n, a, b = values
    low = max(0, a + b - n)
    high = min(a, b)
    if high - low < 3:
        return []
    x, y = ctx
    evidence = rng.choice(
        {
            "train": [
                f"Of {n} readers, {a} enjoy {x} and {b} enjoy {y}. Readers may like both or neither.",
                f"Survey participants: {n}. Multiple answers allowed. {x.title()}: {a}. {y.title()}: {b}.",
                f"In one sample of {n}, {a} selected {x}. In that same sample, {b} selected {y}. Selections can overlap.",
                f"Club of {n} people | likes {x}: {a} | likes {y}: {b} | overlap allowed",
            ],
            "dev": [
                f"The same {n} people answered two independent yes/no questions about interests. Yes to {y}: {b}. Yes to {x}: {a}. Both were allowed.".replace(
                    "independent ", ""
                )
            ],
            "holdout": [
                f"One panel supplied two totals. Out of {n} respondents, {a} named {x} as an interest, while {b} named {y}. Nobody was required to pick just one or to pick either.",
                f"An interest survey collected {n} responses, one per person. The {x} box received {a} ticks and the {y} box {b}. Either, both or neither box could be ticked.",
            ],
        }[split]
    )

    def cells(k):
        return [k, a - k, b - k, n - a - b + k]

    rows = []
    for lab in [S, C, U]:
        op = rng.choice(["ge", "le", "eq"] if lab != S else ["ge", "le"])
        if op == "ge" and low == 0 and lab == S:
            op = "le"
        if op == "le" and low == 0 and lab == C:
            op = "ge"
        if lab == S:
            k = low if op == "ge" else high
        elif lab == C:
            k = (
                low - 1
                if low and (op == "le" or op == "eq" and rng.random() < 0.5)
                else high + 1
            )
        else:
            k = (
                rng.randint(low + 1, high - 1)
                if op != "eq"
                else rng.choice([low, high, rng.randint(low, high)])
            )
        phrase = {"ge": f"At least {k}", "le": f"At most {k}", "eq": f"Exactly {k}"}[op]
        claim = {
            "train": rng.choice(
                [
                    f"{phrase} people indicated both interests.",
                    f"{phrase} people reported both {x} and {y}.",
                ]
            ),
            "dev": f"{phrase} respondents indicated an interest in both.",
            "holdout": f"The number reporting both interests was {phrase.lower()}.",
        }[split]
        worlds = []
        if lab == U:
            worlds = [
                cells(k),
                cells(low if op == "ge" or op == "eq" and k != low else high),
            ]
        check = f"Lower bound = max(0, {a} + {b} - {n}) = {low}. Upper bound = min({a}, {b}) = {high}."
        target = answer(
            check,
            lab,
            f"Between {low} and {high} people inclusive indicated both interests.",
            worlds,
            "The number who indicated both interests." if lab == U else None,
        )
        rows.append(
            dict(
                family="overlap",
                facts=[n, a, b],
                op=op,
                num=k,
                evidence=evidence,
                claim=claim,
                target=target,
            )
        )
    return rows


def create():
    seen = set()
    used = set()
    assignments = {}
    # Reserve numerical signatures across partitions before realizing the prose.
    for split, count in SIZES.items():
        rng = random.Random("tw2026-v1-" + split)
        result = []
        for family, size in zip(NAMES, count):
            short = (
                set(rng.sample(range(size), size // 5)) if split == "train" else set()
            )
            for i in range(size):
                for attempt in range(5000):
                    ctx = context(rng, split, family == "overlap")
                    times = rng.choice(PERIODS[split])
                    if family == "overlap":
                        n = rng.randrange(25, 401)
                        a, b = [rng.randrange(8, n - 2) for j in range(2)]
                        key = ("survey", n, min(a, b), max(a, b))
                        if key in used:
                            continue
                        group = build_overlap(rng, split, i, ctx, (n, a, b))
                    else:
                        p, q = rng.randrange(3, 100), rng.randrange(3, 100)
                        if family == "units":
                            if p == q or (q - p) * 100 % p or abs(p - q) == 1:
                                continue
                        elif i % 17 == 0:
                            q = p
                        key = ("rate", p, q)
                        if (p, q) in RESERVED or key in used:
                            continue
                        group = (build_counts if family == "counts" else build_units)(
                            rng, split, i, p, q, ctx, times
                        )
                    if not group:
                        continue
                    texts = {g["evidence"] + "\n" + g["claim"] for g in group}
                    if len(texts) != 3 or texts & seen:
                        continue
                    seen.update(texts)
                    used.add(key)
                    break
                else:
                    raise RuntimeError((split, family, i))
                for r in group:
                    r.update(
                        group=f"{split}-{family}-{i:03d}",
                        source=list(key),
                        context=ctx,
                        times=list(times),
                        mode="short" if i in short else "audit",
                    )
                    r["id"] = digest(r["evidence"] + "\n" + r["claim"])[:16]
                    result.append(r)
        rng.shuffle(result)
        assignments[split] = result
    return assignments


def save(data):
    for split, rows in data.items():
        dest = Path("data") / split
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "records.jsonl").write_text("".join(dump(r) + "\n" for r in rows))
        if split == "train":
            with (dest / "TwoWorlds-v1.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
                w.writeheader()
                for r in rows:
                    short = r["mode"] == "short"
                    w.writerow(
                        dict(
                            prompt=prompt(r, short),
                            completion=r["target"]["verdict"]
                            if short
                            else dump(r["target"]),
                        )
                    )
        else:
            (dest / "inputs.jsonl").write_text(
                "".join(
                    dump(
                        dict(id=r["id"], short=prompt(r, True), audit=prompt(r, False))
                    )
                    + "\n"
                    for r in rows
                )
            )
        print(split, len(rows), len({r["group"] for r in rows}))


if __name__ == "__main__":
    save(create())
