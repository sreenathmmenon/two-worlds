"""Replay a source-derived split and the original public comparison."""

from pathlib import Path
import json, sys, hashlib

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "transfer84"
sys.path.insert(0, str(root))
from verify import read, verify
from score import grade


def freeze(name, data):
    p = folder / name
    if p.exists():
        assert p.read_bytes() == data, name
    else:
        p.write_bytes(data)


def prepare():
    src = read(root / "data/sources.jsonl")
    table = read(root / "data/bridge.jsonl")
    assert (len(src), len(table)) == (36, 48)
    rows = src + table
    assert len({r["id"] for r in rows}) == 84
    for r in rows:
        verify(r["program"], r["answer"])
    freeze(
        "prompts.jsonl",
        "".join(
            json.dumps(dict(id=r["id"], prompt=r["input"]["translate"])) + "\n"
            for r in rows
        ).encode(),
    )
    files = [
        folder / "Protocol.md",
        folder / "prompts.jsonl",
        here / "transfer_batch.py",
        here / "specialist77/checkpoint.json",
        here / "engine.py",
        here / "base-lock.json",
        root / "score.py",
        root / "proof.py",
        root / "data/examples.json",
        root / "data/bridge.jsonl",
        root / "data/sources.jsonl",
        root / "results/rival-native.jsonl",
    ]
    freeze(
        "lock.json",
        json.dumps(
            {
                str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in files
            },
            indent=2,
        ).encode(),
    )
    return rows


def summarize(gold, outputs, mode):
    marks = []
    for r, o in zip(gold, outputs, strict=True):
        assert r["id"] == o["id"]
        marks.append(grade(r, o["output"], mode))
    groups = {m["group"] for m in marks}
    return dict(
        n=len(marks),
        correct=sum(m["correct"] for m in marks),
        exact=sum(m["exact"] for m in marks) if mode == "translate" else None,
        invalid=sum(m["invalid"] for m in marks),
        false_approvals=sum(m["false_approval"] for m in marks),
        groups=len(groups),
        complete=sum(
            all(m["correct"] for m in marks if m["group"] == k) for k in groups
        ),
    )


if __name__ == "__main__":
    rows = prepare()
    if "--lock" in sys.argv:
        print(hashlib.sha256((folder / "lock.json").read_bytes()).hexdigest())
        sys.exit(0)
    results = {}
    for name in ["specialist", "plain", "three"]:
        answers = read(folder / (name + ".jsonl"))
        results[name] = dict(
            sources=summarize(rows[:36], answers[:36], "translate"),
            tables=summarize(rows[36:], answers[36:], "translate"),
        )
    results["native"] = dict(
        tables=summarize(rows[36:], read(root / "results/rival-native.jsonl"), "native")
    )
    (folder / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    print(results)
