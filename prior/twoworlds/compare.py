"""Offline paired comparisons. Refuse mixed, incomplete or untraceable runs."""

import argparse
import json
from pathlib import Path

from twoworlds.score import compare, load_predictions, score
from twoworlds.seal import read
from twoworlds.verify import digest, require


def check_log(folder, name, inputs, references):
    path = folder / (name + "-short.jsonl")
    cfg = json.loads(path.with_suffix(".config.json").read_text())
    saved = cfg.pop("run_hash")
    require(
        saved == digest(json.dumps([cfg, inputs], sort_keys=True).encode()),
        "Run hash mismatch",
    )
    require(cfg["condition"] == name and cfg["mode"] == "short", "Wrong condition")
    log = read(path)
    require(len(log) == len(inputs) == len(references), "Incomplete run")
    for rec, x, r in zip(log, inputs, references, strict=True):
        require(
            rec["id"] == x["id"] == r["id"] and rec["run_hash"] == saved, "Mixed log"
        )
        require(len(rec["prompt_sha256"]) == 64, "Missing prompt digest")
    pred = load_predictions(path, references)
    metrics, groups, marks = score(references, pred, "short")
    metrics["log_sha256"] = digest(path.read_bytes())
    return cfg, [r["prompt_sha256"] for r in log], metrics, groups, marks


def difference(rows, old, new):
    result = compare(rows, old[3], new[3])
    changes = {"fixed": [], "regressed": []}
    for r in rows:
        key = r["id"]
        label = r["target"]["verdict"]
        before = old[4][key] == label
        after = new[4][key] == label
        if before != after:
            changes["fixed" if after else "regressed"].append(key)
    return dict(result, **changes)


def evaluate(split, controls_only=False):
    folder = Path("results") / split
    base = Path("data") / split
    manifest = "blind" if split == "blind" else "verification"
    hashes = json.loads(Path("evidence", manifest + ".json").read_text())["sha256"]
    for file in [base / "records.jsonl", base / "inputs.jsonl"]:
        require(hashes[str(file)] == digest(file.read_bytes()), "Split drift")
    if split == "blind":
        for path, h in hashes.items():
            require(digest(Path(path).read_bytes()) == h, "Scoring source changed")
    inputs = read(base / "inputs.jsonl")
    rows = read(base / "records.jsonl")
    cases = ["plain", "three"] if controls_only else ["plain", "three", "adapted"]
    logs = {name: check_log(folder, name, inputs, rows) for name in cases}
    defaults = logs["plain"][0]
    require(
        not defaults["demos"] and len(logs["three"][0]["demos"]) == 6,
        "Demonstration count",
    )
    conditions = (
        "name",
        "revision",
        "precision",
        "transformers",
        "sampling",
        "thinking",
        "batch",
        "limit",
    )
    for name, (cfg, _, _, _, _) in logs.items():
        for k in conditions:
            require(cfg[k] == defaults[k], "Unmatched " + name + " " + k)
    if "adapted" in logs:
        require(logs["adapted"][1] == logs["plain"][1], "Different tokenization prompt")
        require(
            not logs["adapted"][0]["demos"]
            and len(logs["adapted"][0]["adapter_sha256"]) == 64,
            "Missing adapter identity",
        )
    paired = {
        case: difference(rows, logs[case], logs[cases[-1]]) for case in cases[:-1]
    }
    result = dict(
        split=split,
        candidate=cases[-1],
        cases={k: v[2] for k, v in logs.items()},
        versus=paired,
    )
    if split == "blind":
        subset = [r for r in rows if r["group"].startswith("prose-")]
        result["prose"] = {k: score(subset, v[4], "short")[0] for k, v in logs.items()}
    out = Path("evidence") / (split + "-" + cases[-1] + "-comparison.json")
    out.write_text(json.dumps(result, indent=2) + "\n")
    print("Saved", out)
    for key, row in result["cases"].items():
        print(
            key,
            *(
                str(row[k]["count"]) + "/" + str(row[k]["total"])
                for k in [
                    "accuracy",
                    "complete_groups",
                    "false_approvals",
                    "invalid_or_missing",
                ]
            ),
        )
    for key, item in paired.items():
        print(
            "vs",
            key,
            "fixed",
            len(item["fixed"]),
            "lost",
            len(item["regressed"]),
            "complete group gain",
            item["gain_points"],
            "interval",
            item["bootstrap_95_points"],
        )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("split", choices=["dev", "blind"])
    p.add_argument("--controls-only", action="store_true")
    args = p.parse_args()
    evaluate(args.split, args.controls_only)
