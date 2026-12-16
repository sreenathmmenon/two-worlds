import hashlib, json
from score_field import locked, here, root, verify
from proof import AUDIT, MAYBE
from score import evaluate, valid_proof

folder = here / "proof100"


def save(p, b):
    if p.exists():
        assert p.read_bytes() == b
    else:
        p.write_bytes(b)


def build():
    _, gold = locked()
    selected = [r for r in gold if r["program"]["kind"] == "count"]
    assert len(selected) == 100
    rows = [
        dict(
            id=r["id"],
            prompt=AUDIT
            + "[earlier total, later total, earlier count, later count].\nEvidence: "
            + r["evidence"]
            + "\nClaim: "
            + r["claim"],
        )
        for r in selected
    ]
    data = "".join(json.dumps(r) + "\n" for r in rows).encode()
    save(folder / "prompts.jsonl", data)
    demos = json.loads((root / "data/examples.json").read_bytes())["audit"]
    save(folder / "demos.json", json.dumps(demos).encode())
    save(
        folder / "lock.json",
        json.dumps(
            {
                p: hashlib.sha256((folder / p).read_bytes()).hexdigest()
                for p in ["prompts.jsonl", "demos.json", "Protocol.md"]
            },
            indent=2,
        ).encode(),
    )
    return selected


if __name__ == "__main__":
    gold = build()
    summary = {}
    for model in ["plain", "three", "adaption"]:
        path = folder / (model + ".jsonl")
        if not path.exists():
            continue
        out = [json.loads(l) for l in path.read_text().splitlines()]
        if len(out) != 100:
            continue
        proof = correct = 0
        for r, t in zip(gold, out, strict=True):
            assert r["id"] == t["id"]
            lab, a, p = evaluate(t["output"], "audit")
            correct += lab == MAYBE
            if valid_proof(a, r["program"]):
                verify(r["program"], a)
                proof += 1
        summary[model] = dict(valid_proofs=proof, correct_in_format=correct, n=100)
    print(summary)
    if len(summary) == 3:
        (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
