"""Evaluate the same field checks for each saved output. This diagnostic is retrospective."""

from forward_score import run, read, here, root
from bls_score import prepare
import json


def replay():
    scores = {}
    for key, gold, folder, prefix in [
        ("jurisdictions", prepare(), "bls51", ""),
        ("stories", read(here / "switch36/gold.jsonl"), "switch36", ""),
        ("original", read(root / "data/gold.jsonl"), "specialist77", "heldout-"),
    ]:
        scores[key] = {}
        for name in ["plain", "three", "specialist"]:
            source = read(here / folder / (prefix + name + ".jsonl"))
            result = run(gold, source)
            scores[key][name] = result["totals"]
            if key == "jurisdictions":
                scores[key][name]["verified_after_review"] = sum(
                    m["reviewed"]["proof"] and m["reviewed"]["exact"]
                    for m in result["records"]
                )
            scores[key][name]["changes"] = [
                dict(id=m["id"], rule=m["rule"], proposed=m["proposal"])
                for m in result["records"]
                if m["rule"]
            ]
    (here / "bls51/replay.json").write_text(json.dumps(scores, indent=2) + "\n")
    print(
        "Verified after review",
        [(k, v["verified_after_review"]) for k, v in scores["jurisdictions"].items()],
    )


if __name__ == "__main__":
    replay()
