"""Private evaluation with public figures. Source statements and hypothetical claims are separate."""

import csv
import json
import random
from fractions import Fraction as F
from pathlib import Path

from build import sha
from proof import AUDIT, SCHEMA, SHORT, dumps, solve
from verify import key, read, verify

ONS = "https://www.ons.gov.uk/peoplepopulationandcommunity/housing/bulletins/housingenglandandwales/census2021"
PEW = "https://www.pewresearch.org/internet/wp-content/uploads/sites/9/2023/12/PI_2023.12.11-Teens-Social-Media-Tech_FINAL.pdf#page=3"
figures = [
    ("living in a house or bungalow", 78.6, 77.9),
    ("living in a flat, apartment or maisonette", 21, 21.7),
    ("owning their home", 64.3, 62.5),
    ("renting their home", 34.3, 37.3),
    ("owning outright", 30.8, 32.8),
    ("owning with a mortgage, loan or shared ownership", 33.5, 29.7),
    ("renting privately", 16.7, 20.3),
    ("in social renting", 17.6, 17.1),
    ("with no car or van", 25.6, 23.3),
    ("using Facebook", 71, 33),
    ("using Instagram", 52, 59),
    ("using Snapchat", 41, 60),
]


def row(prefix, group, ev, claim, d, source=None, native=None):
    verify(d, solve(d))
    ident = sha((prefix + ev + claim).encode())[:16]
    tail = f"\nEvidence: {ev}\nClaim: {claim}"
    inputs = dict(
        translate=SCHEMA + tail,
        short=SHORT + tail,
        audit=AUDIT
        + "[earlier total, later total, earlier count, later count]."
        + tail,
    )
    if native:
        inputs["native"] = native
    return dict(
        id=ident,
        group=prefix + str(group),
        evidence=ev,
        claim=claim,
        program=d,
        answer=solve(d),
        source=source,
        input=inputs,
    )


def create():
    field, bridge = [], []
    rng = random.Random(98162)
    for i, (topic, p, q) in enumerate(figures):
        source, who, u, v = (
            (ONS, "households in England and Wales", "2011", "2021")
            if i < 9
            else (PEW, "U.S. teenagers", "2014–15", "2023")
        )
        ev = (
            [
                f"The reported share of {who} {topic} stood at {q}% in {v}, versus {p}% in {u}.",
                f"In {u}, {p}% of {who} were {topic}. The {v} estimate was {q}%.",
                f"Share of {who} {topic} — {u} at {p}%, {v} at {q}%.",
            ][i % 3]
            + " Only the displayed rates are supplied. Treat them as exact for this exercise."
        )
        diff = round(q - p, 1)
        change = "increased" if diff > 0 else "decreased"
        for kind, claim in [
            ("points", f"The share {change} by {abs(diff)} percentage points."),
            ("relative", f"The share {change} by {abs(diff)}% relative to {u}."),
            ("count", f"The absolute number of {who} {topic} {change}."),
        ]:
            d = dict(
                kind=kind,
                before=p,
                after=q,
                early_n=None,
                late_n=None,
                op=(">" if diff > 0 else "<") if kind == "count" else "=",
                value=None if kind == "count" else diff,
            )
            field.append(row("source-", i, ev, claim, d, source))
        for kind in ["points", "relative"]:
            if kind == "points":
                x, y, expected, name, at, bt = p, q, diff, who + " " + topic, u, v
                unit = "percentage points"
                wrong = round(
                    diff + (1 if diff > 0 else -1) * rng.choice([0.1, 0.3, 0.6, -0.1]),
                    1,
                )
            else:
                # Original business cases, exact percent change with no rounding ambiguity.
                x = [
                    12.4,
                    16.8,
                    28.4,
                    32.4,
                    42.8,
                    48.4,
                    56.8,
                    63.6,
                    72.4,
                    79.2,
                    81.6,
                    88.8,
                ][i]
                expected = [25, -25, 50, -50, 25, -50, 25, -25, 25, -25, -50, -25][i]
                y = round(x * (100 + expected) / 100, 1)
                name = [
                    "return",
                    "renewal",
                    "booking",
                    "cancellation",
                    "redemption",
                    "conversion",
                    "occupancy",
                    "retention",
                    "utilization",
                    "delivery",
                    "attendance",
                    "enrollment",
                ][i] + " rate"
                at, bt = "Q1", "Q2"
                unit = "percent"
                wrong = round(y - x, 1)
                assert (F(str(y)) / F(str(x)) - 1) * 100 == expected
            verb = "increase" if expected > 0 else "decrease"
            table = (
                f"| Period | {name} (%) |\n|---|---|\n| {at} | {x} |\n| {bt} | {y} |"
            )
            question = (
                f"By how many percentage points did the share {verb} from {at} to {bt}?"
                if kind == "points"
                else f"By what percentage did the rate {verb} from {at} to {bt}, relative to {at}?"
            )
            for guess in [expected, wrong]:
                numerical = (
                    f"{abs(guess)} percentage points"
                    if unit != "percent"
                    else f"{abs(guess)}%"
                )
                claim = (
                    f"The share {'increased' if expected > 0 else 'decreased'} by {numerical}"
                    + ("." if kind == "points" else f" relative to {at}.")
                )
                d = dict(
                    kind=kind,
                    before=x,
                    after=y,
                    early_n=None,
                    late_n=None,
                    op="=",
                    value=guess,
                )
                native = f"SOURCE:\n{table}\n\nQUESTION: {question}\nCLAIMED ANSWER: {numerical}"
                bridge.append(
                    row(
                        "bridge-" + kind + "-",
                        i,
                        table,
                        claim,
                        d,
                        source if kind == "points" else None,
                        native,
                    )
                )
    for label, rows in [("sources", field), ("bridge", bridge)]:
        rng.shuffle(rows)
        assert len(rows) == len({r["id"] for r in rows})
        Path("data/" + label + ".jsonl").write_text(
            "".join(dumps(r) + "\n" for r in rows)
        )
    old = read(Path.home() / "Documents/ChatGPT/Two-Worlds/data/editorial/audit.jsonl")
    used = {tuple(sorted(r["facts"][:2])) for r in old if r["family"] != "overlap"} | {
        key(r["program"]) for r in read("data/train.jsonl")
    }
    assert not used & {key(r["program"]) for r in field + bridge}
    for r in field:
        assert (
            r["answer"]["verdict"]
            == dict(count="INSUFFICIENT", relative="CONTRADICTED", points="SUPPORTED")[
                r["program"]["kind"]
            ]
        )
    print("Verified source and bridge cases", len(field), len(bridge))


def select():
    rows = read("data/train.jsonl")
    demos = {}
    for mode in ["translate", "short", "audit"]:
        demos[mode] = []
        for kind, verdict in [
            ("count", "INSUFFICIENT"),
            ("relative", "CONTRADICTED"),
            ("overlap", "SUPPORTED"),
        ]:
            z = next(
                r
                for r in rows
                if r["mode"] == mode
                and r["program"]["kind"] == kind
                and r["answer"]["verdict"] == verdict
                and (kind != "relative" or r["program"]["value"] < 0)
            )
            target = {
                "translate": dumps(z["program"]),
                "short": verdict,
                "audit": dumps(z["answer"]),
            }[mode]
            demos[mode].extend(
                [
                    dict(role="user", content=z["input"][mode]),
                    dict(role="assistant", content=target),
                ]
            )
    train = dict(
        (r["prompt"], r["completion"])
        for r in csv.DictReader(open("data/TwoWorlds-Proof.csv"))
    )
    for msgs in demos.values():
        for a, b in zip(msgs[::2], msgs[1::2], strict=True):
            assert train[a["content"]] == b["content"]
    Path("data/examples.json").write_text(json.dumps(demos, indent=2))


if __name__ == "__main__":
    create()
    select()
