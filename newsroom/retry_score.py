from pathlib import Path
import csv, hashlib, json, sys

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "retry"
sys.path.insert(0, str(root))
from score import evaluate, grade
from verify import read
from check_direction import assess


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(name, text):
    p = folder / name
    if p.exists():
        assert p.read_text() == text
    else:
        p.write_text(text)


def check_lock():
    for name, h in json.loads((folder / "lock.json").read_bytes()).items():
        assert digest(root / name) == h


def prepare():
    csvpath = here / "Two-Worlds-Translator.csv"
    with csvpath.open() as f:
        prefixes = {r["prompt"].split("\nEvidence:")[0] for r in csv.DictReader(f)}
    assert len(prefixes) == 1
    instruction = prefixes.pop()
    freeze("training-prompt.txt", instruction)
    tasks = {}
    prompts = []
    files = [
        csvpath,
        here / "retry_batch.py",
        here / "retry_score.py",
        here / "specialist77/checkpoint.json",
        here / "engine.py",
        folder / "Protocol.md",
        folder / "training-prompt.txt",
        here / "direction.py",
        root / "score.py",
        root / "proof.py",
    ]
    for task, g, o in [
        (
            "heldout",
            root / "data/gold.jsonl",
            here / "specialist77/heldout-specialist.jsonl",
        ),
        ("switch", here / "switch36/gold.jsonl", here / "switch36/specialist.jsonl"),
        (
            "direction",
            here / "direction120/gold.jsonl",
            here / "specialist77/direction-specialist.jsonl",
        ),
    ]:
        files.extend([g, o])
        rows = read(g)
        raw = read(o)
        tasks[task] = (rows, raw)
        for r, x in zip(rows, raw, strict=True):
            assert r["id"] == x["id"]
            if evaluate(x["output"], "translate")[0] == "INVALID":
                prompts.append(
                    dict(
                        id=r["id"],
                        prompt=instruction
                        + "\nEvidence: "
                        + r["evidence"]
                        + "\nClaim: "
                        + r["claim"],
                    )
                )
    assert len(prompts) == len({r["id"] for r in prompts}) == 55
    freeze("prompts.jsonl", "".join(json.dumps(r) + "\n" for r in prompts))
    files.append(folder / "prompts.jsonl")
    freeze(
        "lock.json",
        json.dumps({str(f.relative_to(root)): digest(f) for f in files}, indent=2),
    )
    return tasks


if __name__ == "__main__":
    tasks = prepare()
    print(digest(folder / "lock.json"))
    if "--lock" in sys.argv:
        sys.exit(0)
    replies = read(folder / "specialist.jsonl")
    assert [r["id"] for r in replies] == [
        r["id"] for r in read(folder / "prompts.jsonl")
    ]
    idx = {r["id"]: r for r in replies}
    result = {}
    for task, (gold, outputs) in tasks.items():
        revised = [idx.get(r["id"], r) for r in outputs]
        marks = [
            grade(dict(r, group=r.get("group", r["id"])), o["output"], "translate")
            for r, o in zip(gold, revised, strict=True)
        ]
        extra = [m for m in marks if m["id"] in idx]
        result[task] = dict(
            total=len(marks),
            retries=len(extra),
            correct=sum(m["correct"] for m in marks),
            exact=sum(m["exact"] for m in marks),
            recovered=sum(m["correct"] for m in extra),
            new_errors=sum(not m["correct"] and not m["invalid"] for m in extra),
            unusable=sum(m["invalid"] for m in extra),
            new_false_approvals=sum(m["false_approval"] for m in extra),
        )
        if task == "direction":
            result[task]["direction_rule"] = assess(gold, revised)["totals"]
    print(result)
    (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
