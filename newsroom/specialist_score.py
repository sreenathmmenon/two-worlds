"""Score complete local runs only. Verify the row order and frozen inference parameters."""

import hashlib, json, sys
from score_field import root, here, locked, read, verify
from score import grade, metrics, evaluate
from check_direction import assess

folder = here / "specialist77"


def score(partial=False):
    _, g = locked()
    counts = [r for r in g if r["program"]["kind"] == "count"]
    gold = {
        "heldout": read(root / "data/gold.jsonl"),
        "direction": read(here / "direction120/gold.jsonl"),
        "counts": counts,
    }
    inputs = {
        "heldout": [
            dict(id=r["id"], prompt=r["translate"])
            for r in read(root / "data/inputs.jsonl")
        ],
        "direction": read(here / "direction120/prompts.jsonl"),
        "counts": read(here / "proof100/translate.jsonl"),
    }
    results = {}
    for task, labels in [
        ("heldout", ["plain", "three", "specialist"]),
        ("direction", ["plain", "three", "specialist"]),
        ("counts", ["specialist"]),
    ]:
        for label in labels:
            tag = task + "-" + label
            path = folder / (tag + ".jsonl")
            prior = tag == "direction-plain"
            if prior:
                path = here / "direction120/plain.jsonl"
            if partial and (not path.exists() or len(read(path)) != len(gold[task])):
                continue
            rows = read(path)
            demos = (
                json.loads((root / "data/examples.json").read_bytes())["translate"]
                if label == "three"
                else []
            )
            digest = hashlib.sha256(
                json.dumps(
                    [inputs[task], demos, label, 160, 8], sort_keys=True
                ).encode()
            ).hexdigest()
            assert all(
                (prior or r["run"] == digest) and r["id"] == i["id"] == ref["id"]
                for r, i, ref in zip(rows, inputs[task], gold[task], strict=True)
            )
            if task == "direction":
                results[tag] = assess(gold[task], rows)["totals"]
            else:
                marks = []
                for r, raw in zip(gold[task], rows, strict=True):
                    mark = grade(r, raw["output"], "translate")
                    if mark["exact"]:
                        _, answer, program = evaluate(raw["output"], "translate")
                        verify(program, answer)
                    marks.append(mark)
                results[tag] = metrics(marks)
                if task == "counts":
                    for k in ("perfect", "groups", "controls"):
                        results[tag].pop(k)
            print(tag, {k: v for k, v in results[tag].items() if type(v) == int})
    if not partial:
        assert len(results) == 7
        (folder / "scores.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    score("--partial" in sys.argv)
