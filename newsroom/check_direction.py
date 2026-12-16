"""Report post-hoc versus fresh sign checks separately, with every changed item."""

from pathlib import Path
import json, zipfile, hashlib
from direction import resolve
from score_field import folder, locked, record, read, parse, solve, verify

here = Path(__file__).resolve().parent
path = here / "direction120"


def assess(gold, replies):
    assert len(replies) == len(gold)
    rows = []
    for r, out in zip(gold, replies, strict=True):
        assert r["id"] == out["id"]
        text = out["output"]
        tag = dict(r, group=r.get("group", r["id"]))
        old = record(tag, text, "translate")
        changed = None
        if old["predicted"] != "INVALID":
            p, changed = resolve(parse(text), r["claim"])
            if changed:
                text = json.dumps(p)
        revised = record(tag, text, "translate")
        if revised["exact"]:
            verify(r["program"], solve(r["program"]))
        rows.append(
            dict(
                id=r["id"],
                old=old["correct"],
                new=revised["correct"],
                changed=bool(changed),
                exact=revised["exact"],
                before=old["false_approval"],
                after=revised["false_approval"],
                invalid=revised["predicted"] == "INVALID",
                group=tag["group"],
            )
        )
    result = {
        k: sum(r[k] for r in rows)
        for k in ["old", "new", "changed", "exact", "before", "after", "invalid"]
    }
    result.update(
        n=len(rows),
        fixed=sum(r["new"] > r["old"] for r in rows),
        regressed=sum(r["new"] < r["old"] for r in rows),
        all_correct_groups=sum(
            all(r["new"] for r in rows if r["group"] == g)
            for g in {r["group"] for r in rows}
        ),
    )
    return dict(totals=result, rows=rows)


def fresh():
    for name, digest in json.loads((path / "lock.json").read_bytes()).items():
        assert hashlib.sha256((path / name).read_bytes()).hexdigest() == digest
    gold = read(path / "gold.jsonl")
    results = {}
    for label in ["plain", "independent"]:
        results[label] = assess(gold, read(path / (label + ".jsonl")))
        print(label, results[label]["totals"])
    (path / "summary.json").write_text(json.dumps(results, indent=2) + "\n")


def posthoc():
    _, gold = locked()
    archive = folder / "tw2-Field500.zip"
    results = {}
    with zipfile.ZipFile(archive) as z:
        for tag in ["plain", "three", "large", "rescue"]:
            raw = [json.loads(t) for t in z.read(tag + "-translate.jsonl").splitlines()]
            results[tag] = assess(gold, raw)
            print(tag, results[tag]["totals"])
    (folder / "posthoc.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    fresh()
    if (folder / "tw2-Field500.zip").exists():
        posthoc()
