"""Score original first answers only, no retry or editing."""
from design import HERE, ROOT, examples, json, make, parser, questions
from proof import parse, solve
from verify import verify
from pathlib import Path
import sys

SEASON = json.loads((HERE / "season.json").read_bytes())
ROWS = make(SEASON)
READERS = ("plain", "three", "matched", "specialist", "rules")


def results(rows, name, directory=HERE):
    if name == "rules":
        outputs = [dict(id=r["id"], output=json.dumps(parser(r["evidence"], r["claim"]))) for r in rows]
    else:
        path = directory / (name + "-first.jsonl")
        outputs = [json.loads(s) for s in path.read_text().splitlines()]
    records = []
    for r, output in zip(rows, outputs, strict=True):
        assert output["id"] == r["id"]
        try:
            program = parse(output["output"])
            proof = solve(program)
        except (ValueError, TypeError, KeyError, ArithmeticError, RecursionError):
            verdict, exact = "INVALID", False
        else:
            verify(program, proof)
            verdict, exact = proof["verdict"], program == r["ref"]
        records.append(dict(id=r["id"], group=r["group"], raw=output["output"], exact=exact,
                            verdict=verdict, correct=verdict == r["label"], label=r["label"]))
    return records


def metrics(rs):
    assert len(rs) == 72
    return dict(exact=sum(r["exact"] for r in rs), correct=sum(r["correct"] for r in rs),
                complete=sum(all(r["correct"] for r in rs if r["group"] == i) for i in range(1, 25)),
                invalid=sum(r["verdict"] == "INVALID" for r in rs),
                justified=sum(r["verdict"] == r["label"] == "SUPPORTED" for r in rs),
                unsupported=sum(r["verdict"] == "SUPPORTED" != r["label"] for r in rs),
                uncertain=sum(r["verdict"] == r["label"] == "INSUFFICIENT" for r in rs))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    assert examples() == json.loads((HERE / "matched.json").read_bytes())
    if len(sys.argv) > 1:
        assert ROWS == list(map(json.loads, Path("gold.jsonl").read_text().splitlines()))
        assert questions(ROWS) == list(map(json.loads, Path("questions.jsonl").read_text().splitlines()))
        for name in sys.argv[1:]:
            assert name in READERS
            print(name, metrics(results(ROWS, name, Path("."))))
    else:
        for name in READERS:
            print(name, metrics(results(ROWS, name)))
