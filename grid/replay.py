"""Offline replay with a separate feasibility test and byte-for-byte page check."""
import csv
import hashlib
import json
import operator
import sys
from design import HERE, ROOT, examples, questions
from score_grid import ROWS, SEASON, metrics, results
from render import render, NAMES


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(rows):
    return "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows).encode()


def locks():
    manifest = json.loads((HERE / "inputs.json").read_bytes())
    for name, value in manifest.items():
        if name.startswith("../publishing/repo/grid/"):
            data = (HERE / name.split("/")[-1]).read_bytes()
        elif name.startswith("../") and "/models/base/" not in name:
            data = (ROOT / name[3:]).read_bytes()
        elif name == "gold.jsonl":
            data = encoded(ROWS)
        elif name == "questions.jsonl":
            data = encoded(questions(ROWS))
        elif name in ("run.py", "run.sh", "build.py", "lock.py"):
            data = (HERE / "original" / name).read_bytes()
        else:
            # Local base weights and raw API pages are not part of the offline replay.
            continue
        assert digest(data) == value, name
    assert examples() == json.loads((HERE / "matched.json").read_bytes())
    assert digest((HERE / "original/repeat.py").read_bytes()) == json.loads(
        (HERE / "repeats.json").read_bytes())["repeat.py"]


def independently_check():
    ops = {"<": operator.lt, ">": operator.gt, "=": operator.eq,
           "<=": operator.le, ">=": operator.ge}
    observed = {}
    for r in ROWS:
        e = SEASON[r["group"] - 1]
        v = r["ref"]
        n, a, b = e["n"], e["a"], e["b"]
        assert (v["n"], v["a"], v["b"]) == (n, a, b)
        possible = [x for x in range(n + 1) if min(x, a-x, b-x, n-a-b+x) >= 0]
        assert e["actual"] in possible
        value = v["value"]
        test = ops[v["op"]]
        outcomes = {test(x, value) for x in possible}
        label = "INSUFFICIENT" if len(outcomes) == 2 else "SUPPORTED" if True in outcomes else "CONTRADICTED"
        assert label == r["label"]
        observed[r["id"]] = test(e["actual"], value)
    assert observed["gp-01-2"] and not observed["gp-05-2"]
    assert len({r["group"] for r in ROWS}) == 24
    for i in range(1, 25):
        assert sorted(r["label"] for r in ROWS if r["group"] == i) == [
            "CONTRADICTED", "INSUFFICIENT", "SUPPORTED"]
    with (HERE / "cross.csv").open() as f:
        for e, x in zip(SEASON, csv.DictReader(f), strict=True):
            counts = tuple(int(x[k]) for k in ("listed", "front", "full", "both"))
            frozen = tuple(e[k] for k in ("n", "a", "b", "actual"))
            if e["round"] == 22:
                assert counts == (20,10,13,7) and frozen == (20,10,15,9)
            else:
                assert counts == frozen
    unknown = [observed[r["id"]] for r in ROWS if r["label"] == "INSUFFICIENT"]
    print("Underdetermined headlines in driver records:", sum(unknown), "true and", len(unknown)-sum(unknown), "false.")


def check_tokens():
    with (HERE / "tokens.csv").open() as f:
        counts = list(csv.DictReader(f))
    assert [r["id"] for r in counts] == [r["id"] for r in ROWS]
    for k, amount in [("no_examples",17266),("three",76666),("matched",75730)]:
        assert sum(int(row[k]) for row in counts) == amount
    assert all(int(r["matched"]) - int(r["no_examples"]) == 812 for r in counts)


def main():
    if not __debug__ or sys.version_info < (3, 12):
        raise SystemExit("Use Python 3.12+ with assertions.")
    locks()
    independently_check()
    check_tokens()
    html, stats = render()
    assert (ROOT / "grid.html").read_text() == html
    with (HERE / "results.csv").open() as f:
        assert list(csv.DictReader(f)) == [{k:str(v) for k,v in s.items()} for s in stats]
    for key, label in NAMES.items():
        rec = results(ROWS, key)
        if key in ("specialist", "three"):
            miami = next(x for x in rec if x["id"] == "gp-06-1")
            assert miami["verdict"] == ("SUPPORTED" if key == "three" else "CONTRADICTED")
        print(label, metrics(rec))
    print("Verified inputs, 72 labels, nine result sets and the published page.")


if __name__ == "__main__":
    main()
