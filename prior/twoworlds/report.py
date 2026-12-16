"""Build a portable, read-only development error explorer from observed outputs."""

import json
from pathlib import Path

from twoworlds.score import load_predictions, score
from twoworlds.seal import read
from twoworlds.verify import digest, require


def build(split="dev"):
    require(split in ("dev", "blind"), "unrecognized split")
    source = read(f"data/{split}/records.jsonl")
    inputs = read(f"data/{split}/inputs.jsonl")
    table = {}
    for r in source:
        table[r["id"]] = {
            k: r[k]
            for k in ["id", "family", "group", "claim", "evidence", "target", "context"]
        }
        table[r["id"]]["pred"] = {}
    models = []
    for key, name in [
        ("plain", "Base"),
        ("three", "Base + 3 examples"),
        ("adapted", "Adapted"),
    ]:
        f = Path("results", split) / (key + "-short.jsonl")
        if not f.exists():
            continue
        cfg = json.loads(f.with_suffix(".config.json").read_text())
        params = dict(cfg)
        expected = params.pop("run_hash")
        require(
            expected == digest(json.dumps([params, inputs], sort_keys=True).encode()),
            "prompt or config drift",
        )
        require(
            all(
                r["run_hash"] == expected and len(r["prompt_sha256"]) == 64
                for r in read(f)
            ),
            "log mismatch",
        )
        raw = load_predictions(f, source)
        require(len(raw) == len(source), "unfinished run")
        result, _, marks = score(source, raw, "short")
        models.append(dict(id=key, name=name, metrics=result, revision=cfg["revision"]))
        for uid, v in marks.items():
            table[uid]["pred"][key] = v
    require(models, "No predictions")
    audit_file = Path("evidence/proof-details.json")
    if split == "blind" and audit_file.exists():
        details = json.loads(audit_file.read_text())
        require(len(details) == 90 and set(details) <= set(table), "unmatched evidence")
        for uid, record in details.items():
            table[uid]["audit"] = record
    data = json.dumps(
        dict(rows=list(table.values()), models=models), ensure_ascii=False
    ).replace("<", "\\u003c")
    html = Path("scripts/report.html").read_text().replace("__PAYLOAD__", data)
    if split == "blind":
        html = (
            html.replace(" / &nbsp; Development", " / &nbsp; Blind test")
            .replace(
                "Private development results • 180 synthetic prompts",
                "Private blind results • 300 synthetic prompts",
            )
            .replace(
                "No blind examples appear here.",
                "All cases were held out from training. Prose marks separately written examples.",
            )
            .replace("replace('dev-','')", "replace('holdout-','')")
        )
        html = html.replace(
            "See the independent arithmetic in twoworlds.verify.definite.",
            "The reference checks feasible whole counts and survey limits using the disclosed evidence.",
        )
        result_path = Path("Two Worlds - Blind results.html")
    else:
        result_path = Path("Two Worlds.html")
    result_path.write_text(html)
    print("Built inspector for", len(source), "rows and", len(models), "runs.")


if __name__ == "__main__":
    build()
