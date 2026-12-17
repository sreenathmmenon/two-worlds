"""Build the first page and a machine-readable scorecard from saved predictions."""

import hashlib, json, sys
from pathlib import Path
from collections import defaultdict
from math import comb

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root))
from verify import read, key
from score import grade, metrics
from acs_score import score as census_score
import csv
from acs_rounding import examples


def inspect_study(study, models):
    cases = read(here / study / "gold.jsonl")
    for name in models:
        outputs = read(here / study / (name + ".jsonl"))
        for case, out in zip(cases, outputs, strict=True):
            assert case["id"] == out["id"]
            mark = grade(case, out["output"], "translate")
            case[name] = dict(
                raw=out["output"], verdict=mark["pred"], exact=mark["exact"]
            )
    return sorted(cases, key=lambda r: r["id"])


def approvals(records, models):
    report = {}
    for name in models:
        accepted = [r for r in records if r[name]["verdict"] == "SUPPORTED"]
        report[name] = dict(
            total=len(accepted),
            supported=sum(r["answer"]["verdict"] == "SUPPORTED" for r in accepted),
            exact=sum(r[name]["exact"] for r in accepted),
        )
    return report


def load(name):
    return json.loads((here / name).read_text())


def h(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def overlap(data, train):
    tx = {
        (r["evidence"].strip().casefold(), r["claim"].strip().casefold()) for r in train
    }
    keys = {key(t["program"]) for t in train}
    seen = [r["id"] for r in data if key(r["program"]) in keys]
    return dict(
        rows=len(data),
        identical_text=sum(
            (r["evidence"].strip().casefold(), r["claim"].strip().casefold()) in tx
            for r in data
        ),
        numeric_rows=len(seen),
        numeric_ids=seen,
    )


def paired(g, results, control="three"):
    bins = defaultdict(list)
    for i, r in enumerate(g):
        if not r["group"].startswith("control-"):
            bins[r["group"]].append(i)
    pairs = [
        tuple(
            all(results[k][i]["correct"] for i in idx) for k in ("specialist", control)
        )
        for idx in bins.values()
    ]
    gains = pairs.count((True, False))
    losses = pairs.count((False, True))
    diff = gains + losses
    p = min(1, 2 * sum(comb(diff, k) for k in range(min(gains, losses) + 1)) / 2**diff)
    return dict(
        groups=len(pairs),
        gained=gains,
        lost=losses,
        unchanged=len(pairs) - diff,
        descriptive_two_sided_sign_p=p,
    )


def build():
    models = ["plain", "three", "specialist"]
    m = load("specialist77/scores.json")
    bls = load("bls51/report.json")
    train = read(root / "data/train.jsonl")
    g = read(here / "switch36/gold.jsonl")
    orig = read(root / "data/gold.jsonl")
    sets = dict(
        heldout=orig,
        switch36=g,
        sources=read(root / "data/sources.jsonl"),
        tables=read(root / "data/bridge.jsonl"),
        signed=read(here / "direction120/gold.jsonl"),
        bls=bls["rows"],
        forward51=read(here / "forward51/gold.jsonl"),
    )
    leakage = {k: overlap(v, train) for k, v in sets.items()}
    assert all(x["identical_text"] == 0 for x in leakage.values())
    banned = {r["group"] for r in g if r["id"] in leakage["switch36"]["numeric_ids"]}
    assert sorted(banned) == ["story-11", "story-3"]
    cleaned = {}
    paired_results = {}
    for label, records in [("heldout", orig), ("switch36", g)]:
        marks = {}
        for name in models:
            file = here / (
                "specialist77/heldout-" + name + ".jsonl"
                if label == "heldout"
                else "switch36/" + name + ".jsonl"
            )
            predictions = read(file)
            assert [r["id"] for r in records] == [r["id"] for r in predictions]
            marks[name] = [
                grade(r, o["output"], "translate")
                for r, o in zip(records, predictions, strict=True)
            ]
            if label == "switch36":
                a = metrics([r for r in marks[name] if r["group"] not in banned])
                cleaned[name] = {k: v for k, v in a.items() if type(v) == int}
        paired_results[label] = paired(records, marks)
    census = census_score()
    assert census == load("acs/summary.json")
    later = inspect_study("forward51", models)
    fresh = inspect_study("acs", models)
    review = load("acs_review/receipts.json")
    lookup = {k: {r["id"]: r for r in review[k]} for k in models}
    for case in fresh:
        for k in models:
            r = lookup[k][case["id"]]
            reading = r["reading"]
            assert reading.get("first_attempt", reading["raw"]) == case[k]["raw"]
            case[k]["review"] = dict(
                verdict=r["verdict"],
                changes=reading["changes"],
                retry=reading["raw"] if "first_attempt" in reading else None,
                hold=reading.get("hold"),
                exact=r["exact"],
            )
    with (here / "acs/source.csv").open() as f:
        published = {
            r["jurisdiction"]: r["published_difference"] for r in csv.DictReader(f)
        }
    summary = dict(
        acs=census,
        acs_review=load("acs_review/summary.json"),
        rounding_discrepancies=sum(x["different"] for x in examples().values()),
        forward_approvals=approvals(later, models),
        project="Two Worlds",
        model="Qwen3.5-4B Adaption C",
        precision="MLX 4-bit, greedy",
        training_rows=1069,
        adapter_sha256=load("specialist77/checkpoint.json")[
            "adapter_model.safetensors"
        ],
        training_csv_sha256=h(here / "Two-Worlds-Translator.csv"),
        platform_preference_percent=dict(
            base=23,
            specialist=77,
            chart="newsroom/specialist77/Platform.png",
            meaning="Platform preference on the training task, separate from independent correctness.",
        ),
        heldout={
            k: {a: b for a, b in m["heldout-" + k].items() if type(b) == int}
            for k in models
        },
        switch36=load("switch36/summary.json"),
        unseen_pairs_only=cleaned,
        paired_groups_vs_three=paired_results,
        numeric_overlap=leakage,
        later_vs_first_source=overlap(sets["forward51"], bls["rows"]),
        protocols={
            "training": "newsroom/specialist77/README.md",
            "same_checker": "newsroom/specialist77/Protocol.md",
            "new_stories": "newsroom/switch36/Protocol.md",
            "tables": "newsroom/transfer84/Protocol.md",
            "ambiguity": "newsroom/bls51/Protocol.md",
            "balanced": "newsroom/forward51/Protocol.md",
            "external": "newsroom/acs/Protocol.md",
            "matched_retry": "newsroom/second51/Protocol.md",
        },
        sources={
            "ACS": "https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8",
            "US_2021_2022": "https://www.bls.gov/news.release/archives/union2_01192023.htm",
            "US_2023_2024": "https://www.bls.gov/news.release/archives/union2_01282025.htm",
        },
        latest_review=dict(report="Review.md", interactive="review.html", records="newsroom/precision/final-receipts.json", studies={k:v["all"]["candidate"] for k,v in load("precision/final-summary.json").items() if k.endswith("-specialist")}),
        bls51=bls["counts"],
        forward51={k: v["totals"] for k, v in load("forward51/report.json").items()},
        review_replay={
            study: {
                k: {a: b for a, b in v.items() if a != "changes"}
                for k, v in models.items()
            }
            for study, models in load("bls51/replay.json").items()
        },
        transfer=load("transfer84/summary.json"),
        direction={k: m["direction-" + k] for k in models},
        retry=load("retry/summary.json"),
        optional_retry=load("second51/summary.json"),
        production_replay=load("second51/receipts.json")["totals"],
        scope=[
            "Census tests 153 constructed claims in 51 groups on an unused publication. Rates are displayed estimates. No repairs.",
            "Each study is separate. Do not pool rows or rank entrants from these scores.",
            "Reused synthetic holdout includes 24 controls beyond the 60 triples. Invalid outputs are counted as errors.",
            "The 36 new questions reuse two numeric pairs. The sensitivity check excludes those six claims.",
            "The original table test gives the external model its native interface. Equal-tool comparisons use only the three Qwen3.5 runs.",
            "All 51 BLS inputs withhold totals. Only exact fields with verified proofs earn credit. Rounding is assessed separately.",
            "The 2023–24 follow-up uses 17 instances of each verdict. Raw outputs and rule-assisted proposals are separate.",
            "The retry is retrospective. It is excluded from all primary scores. Sign tests are descriptive and assume independent groups.",
        ],
    )
    (root / "scorecard.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    )
    payload = json.dumps(
        dict(
            score=summary,
            bls=bls,
            later=later,
            census=fresh,
            published=published,
            witness=examples(),
            receipts=load("second51/receipts.json")["rows"],
        ),
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    page = (
        (here / "decision.template")
        .read_text()
        .replace("EMBEDDED_EVIDENCE", payload)
        .replace("COUNTEREXAMPLES", (here / "counterexamples.js").read_text())
        .replace("PAGE_LOGIC", (here / "decision.js").read_text())
    )
    (root / "Start here.html").write_text(page)
    (root / "index.html").write_text(page)
    print("Recomputed", paired_results, "Unseen", cleaned["specialist"])


if __name__ == "__main__":
    build()
