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
    summary = dict(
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
            "matched_retry": "newsroom/second51/Protocol.md",
        },
        sources={
            "US_2021_2022": "https://www.bls.gov/news.release/archives/union2_01192023.htm",
            "US_2023_2024": "https://www.bls.gov/news.release/archives/union2_01282025.htm",
        },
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
        dict(score=summary, bls=bls, receipts=load("second51/receipts.json")["rows"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    page = (
        (here / "decision.template")
        .read_text()
        .replace("EMBEDDED_EVIDENCE", payload)
        .replace("PAGE_LOGIC", (here / "decision.js").read_text())
    )
    (root / "Start here.html").write_text(page)
    print("Recomputed", paired_results, "Unseen", cleaned["specialist"])


if __name__ == "__main__":
    build()
