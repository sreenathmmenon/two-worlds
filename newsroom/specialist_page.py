"""A private offline report on the Adaption-trained translator."""

from specialist_score import score, folder, root, here, read, grade
from score import evaluate
import json, base64


def build():
    results = score()
    gold = read(root / "data/gold.jsonl")
    for tag in ("plain", "three", "specialist"):
        for r, pred in zip(
            gold, read(folder / ("heldout-" + tag + ".jsonl")), strict=True
        ):
            raw = pred["output"]
            mark = grade(r, raw, "translate")
            assert r["id"] == pred["id"]
            r.setdefault("models", {})[tag] = dict(
                raw=raw, mark=mark, decision=evaluate(raw, "translate")[1]
            )
    for r in gold:
        r.pop("input", None)
    # Diagnostics use the same rows for both systems. Conditioning on parseability
    # changes the population, so keep the full comparison in the primary table.
    pairs = [
        (r["models"]["specialist"]["mark"], r["models"]["three"]["mark"]) for r in gold
    ]
    valid = [(x, y) for x, y in pairs if not x["invalid"] and not y["invalid"]]
    diagnostic = dict(
        usable=len(valid),
        verdict=[sum(r[i]["correct"] for r in valid) for i in (0, 1)],
        fields=[sum(r[i]["exact"] for r in valid) for i in (0, 1)],
        gains=sum(x["correct"] and not y["correct"] for x, y in pairs),
        losses=sum(y["correct"] and not x["correct"] for x, y in pairs),
        format=sum(x["correct"] and y["invalid"] for x, y in pairs),
        meaning=sum(x["correct"] and not y["correct"] for x, y in valid),
    )
    assert diagnostic["gains"] == diagnostic["format"] + diagnostic["meaning"]
    assert (
        diagnostic["gains"] - diagnostic["losses"]
        == results["heldout-specialist"]["correct"]
        - results["heldout-three"]["correct"]
    )
    stories = {}
    questions = read(here / "switch36/gold.jsonl")
    responses = {
        k: read(here / ("switch36/" + k + ".jsonl"))
        for k in ("plain", "three", "specialist")
    }
    for index, r in enumerate(questions):
        decisions = {}
        for tag, outputs in responses.items():
            out = outputs[index]
            assert out["id"] == r["id"]
            decisions[tag] = dict(
                raw=out["output"], pred=grade(r, out["output"], "translate")["pred"]
            )
        stories.setdefault(r["group"], []).append(
            dict(
                evidence=r["evidence"],
                claim=r["claim"],
                truth=r["answer"]["verdict"],
                decisions=decisions,
            )
        )
    assert len(stories) == 12 and all(len(v) == 3 for v in stories.values())
    source = (here / "specialist.template").read_text()
    css = (
        (here / "explorer.template")
        .read_text()
        .split("<style>")[1]
        .split("</style>")[0]
    )
    data = json.dumps(
        dict(
            gold=gold,
            diagnostic=diagnostic,
            stories=stories,
            fallback=json.loads((here / "direction120/backup.json").read_bytes())[
                "totals"
            ],
            independent=json.loads((here / "direction120/summary.json").read_bytes())[
                "independent"
            ]["totals"],
            switch=json.loads((here / "switch36/summary.json").read_bytes()),
            summary=results,
            paired=json.loads((here / "proof100/paired-adaption.json").read_bytes())[
                "totals"
            ],
            proof=json.loads((here / "proof100/summary.json").read_bytes()),
        ),
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    page = (
        source.replace("INSERT_STYLE", css)
        .replace("INSERT_DATA", data)
        .replace(
            "INSERT_IMAGE",
            base64.b64encode((folder / "Platform.png").read_bytes()).decode(),
        )
    )
    (folder / "Judge walkthrough.html").write_text(page)


if __name__ == "__main__":
    build()
