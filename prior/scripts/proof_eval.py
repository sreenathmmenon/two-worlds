"""Freeze a sample and 3 training demonstrations for the independent audit endpoint."""

import csv
import hashlib
import json
from pathlib import Path

from twoworlds.score import compare, load_predictions, score
from twoworlds.seal import read
from twoworlds.verify import require


def prepare():
    rows = read("data/editorial/audit.jsonl")
    with Path("data/editorial/TwoWorlds-Editorial.csv").open(newline="") as f:
        train = list(csv.DictReader(f))
    demos = []
    for label, fam in [
        ("INSUFFICIENT", "counts"),
        ("SUPPORTED", "units"),
        ("CONTRADICTED", "overlap"),
    ]:
        sample = next(
            p
            for r, p in zip(rows, train, strict=True)
            if r["family"] == fam
            and r["mode"] == "audit"
            and r["target"]["verdict"] == label
        )
        demos += [
            dict(role="user", content=sample["prompt"]),
            dict(role="assistant", content=sample["completion"]),
        ]
    choice = json.loads(Path("evidence/audit-selection.json").read_text())
    payload = dict(indices=choice["indices"], demos=demos)
    f = Path("notebooks/audit-sample.json")
    f.write_text(json.dumps(payload))
    print(hashlib.sha256(f.read_bytes()).hexdigest())


def assess():
    subset = json.loads(Path("notebooks/audit-sample.json").read_text())
    records = read("data/blind/records.jsonl")
    prompts = read("data/blind/inputs.jsonl")
    rows = [records[i] for i in subset["indices"]]
    inputs = [prompts[i] for i in subset["indices"]]
    results = {}
    groups = {}
    hashes = {}
    for condition in ["plain", "three", "adapted"]:
        f = Path("results/blind", condition + "-audit.jsonl")
        cfg = json.loads(f.with_suffix(".config.json").read_text())
        h = cfg.pop("run_hash")
        require(
            hashlib.sha256(
                json.dumps([cfg, inputs], sort_keys=True).encode()
            ).hexdigest()
            == h,
            "different inputs",
        )
        require(
            cfg["demos"] == (subset["demos"] if condition == "three" else [])
            and cfg["mode"] == "audit",
            "wrong prompt variants",
        )
        direct = json.loads(
            Path("results/blind", condition + "-short.config.json").read_text()
        )
        require(
            all(
                cfg[k] == v
                for k, v in direct.items()
                if k not in ("mode", "run_hash", "batch", "limit", "demos")
            ),
            "wrong checkpoint",
        )
        require(cfg["limit"] == 320 and cfg["batch"] == 24, "wrong decoding settings")
        log = read(f)
        require(
            [r["id"] for r in log] == [r["id"] for r in rows]
            and all(r["run_hash"] == h for r in log),
            "missing replies",
        )
        hashes[condition] = [r["prompt_sha256"] for r in log]
        results[condition], groups[condition], _ = score(
            rows, load_predictions(f, rows), "audit"
        )
    require(hashes["plain"] == hashes["adapted"], "prompt drift")
    for name, m in results.items():
        print(name, m["accuracy"], m["opposite_worlds"], m["invalid_or_missing"])
    result = dict(
        cases=results,
        versus={
            k: compare(rows, groups[k], groups["adapted"]) for k in ("plain", "three")
        },
    )
    Path("evidence/audit-comparison.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )


if __name__ == "__main__":
    prepare()
