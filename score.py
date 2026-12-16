"""Paired scoring. No answer key available to any inference process."""

import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from proof import MAYBE, NO, YES, parse, solve, witness
from verify import read


def cohorts():
    return {
        name: read("data/" + name + ".jsonl") for name in ["gold", "sources", "bridge"]
    }


def strict_audit(obj):
    if type(obj) != dict or set(obj) != {
        "check",
        "missing",
        "worlds",
        "verdict",
        "rewrite",
    }:
        return False
    return (
        obj["verdict"] in (YES, NO, MAYBE)
        and type(obj["worlds"]) == list
        and all(type(obj[k]) == str and obj[k].strip() for k in ["check", "rewrite"])
        and (
            obj["missing"] is None
            or type(obj["missing"]) == str
            and obj["missing"].strip()
        )
    )


def evaluate(text, mode):
    # This function cannot see the reference.
    try:
        if mode == "short":
            return (
                (text.strip() if text.strip() in (YES, NO, MAYBE) else "INVALID"),
                None,
                None,
            )
        if mode == "native":
            labels = re.findall(r"(?im)^\s*VERDICT\s*:\s*(INCORRECT|CORRECT)\b", text)
            return (
                (
                    {"CORRECT": YES, "INCORRECT": NO}[labels[0].upper()]
                    if len(labels) == 1
                    else "INVALID"
                ),
                None,
                None,
            )
        obj = parse(text)
        if mode == "translate":
            a = solve(obj)
            return a["verdict"], a, obj
        if mode == "audit" and strict_audit(obj):
            return obj["verdict"], obj, None
    except (
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
        RecursionError,
        ZeroDivisionError,
    ):
        pass
    return "INVALID", None, None


def valid_proof(answer, d):
    try:
        return bool(
            answer
            and answer["verdict"] == MAYBE
            and answer["missing"]
            and [witness(d, w) for w in answer["worlds"]] == [True, False]
        )
    except (TypeError, ValueError, KeyError):
        return False


def grade(row, text, mode):
    lab, a, p = evaluate(text, mode)
    gold = row["answer"]["verdict"]
    return dict(
        id=row["id"],
        group=row["group"],
        family=row["program"]["kind"],
        gold=gold,
        pred=lab,
        correct=lab == gold,
        invalid=lab == "INVALID",
        exact=p == row["program"],
        proof=gold == MAYBE and valid_proof(a, row["program"]),
        false_approval=gold != YES and lab == YES,
        missed=gold == YES and lab != YES,
        control=row["group"].startswith("control-"),
    )


def metrics(marks):
    groups = defaultdict(list)
    for m in marks:
        if not m["control"]:
            groups[m["group"]].append(m["correct"])
    return dict(
        n=len(marks),
        **{
            k: sum(int(m[k]) for m in marks)
            for k in [
                "correct",
                "exact",
                "invalid",
                "proof",
                "false_approval",
                "missed",
            ]
        },
        positive=sum(m["gold"] == YES for m in marks),
        unknown=sum(m["gold"] == MAYBE for m in marks),
        groups=len(groups),
        perfect=sum(all(g) for g in groups.values()),
        controls=sum(m["control"] and m["correct"] for m in marks),
        confusion={
            k: dict(Counter(r["pred"] for r in marks if r["gold"] == k))
            for k in (YES, NO, MAYBE)
        },
    )


def interval(left, right, what):
    # Equal-weight groups for complete triples. Ratio of counts for per-row measures.
    pairs = defaultdict(list)
    for a, b in zip(left, right, strict=True):
        assert a["id"] == b["id"]
        if what == "proof" and a["gold"] != MAYBE:
            continue
        if what == "perfect" and a["control"]:
            continue
        pairs[a["group"]].append((a, b))
    if what == "perfect":
        values = [
            (
                int(all(a["correct"] for a, b in g))
                - int(all(b["correct"] for a, b in g)),
                1,
            )
            for g in pairs.values()
        ]
    else:
        values = [
            (sum(a[what] - b[what] for a, b in g), len(g)) for g in pairs.values()
        ]
    rng = random.Random(251887)

    def delta(v):
        return round(100 * sum(x for x, y in v) / sum(y for x, y in v), 2)

    draws = sorted(delta(rng.choices(values, k=len(values))) for i in range(10000))
    return [delta(values), draws[249], draws[9749]]


def load(model, mode, expected):
    path = Path("results") / (model + "-" + mode + ".jsonl")
    logs = read(path)
    assert [r["id"] for r in logs] == [r["id"] for r in expected]
    config = json.loads(path.with_suffix(".config.json").read_text())
    h = config.pop("run_hash")
    assert all(r["run_hash"] == h for r in logs)
    assert (
        h
        == hashlib.sha256(
            json.dumps(
                [
                    config,
                    [dict(id=r["id"], **{mode: r["input"][mode]}) for r in expected],
                ],
                sort_keys=True,
            ).encode()
        ).hexdigest()
    )
    return {r["id"]: r["output"] for r in logs}


def main():
    sets = cohorts()
    report = {}
    raw = {}
    for mode in ("translate", "short", "audit", "native"):
        chosen = (
            {"bridge": sets["bridge"]}
            if mode == "native"
            else {k: v for k, v in sets.items() if mode != "audit" or k != "bridge"}
        )
        allrows = sum(chosen.values(), [])
        for model in (
            ["rival"]
            if mode == "native"
            else ["plain", "three", "incumbent", "challenger"]
        ):
            if not Path("results", model + "-" + mode + ".jsonl").exists():
                continue
            out = load(model, mode, allrows)
            for name, rows in chosen.items():
                marks = [grade(r, out[r["id"]], mode) for r in rows]
                k = "-".join([name, model, mode])
                raw[k] = marks
                report[k] = metrics(marks)
                if name == "gold" and mode == "translate" and model == "challenger":
                    report[k]["deltas"] = {
                        baseline: {
                            m: interval(marks, raw[f"gold-{baseline}-translate"], m)
                            for m in ["perfect", "correct", "proof", "exact"]
                        }
                        for baseline in ["plain", "three", "incumbent"]
                    }
                print(
                    k,
                    *[
                        report[k][v]
                        for v in (
                            "correct",
                            "perfect",
                            "proof",
                            "false_approval",
                            "invalid",
                            "exact",
                        )
                    ],
                )
    Path("results/metrics.json").write_text(json.dumps(report, indent=2))
    Path("results/marks.json").write_text(json.dumps(raw))


if __name__ == "__main__":
    main()
