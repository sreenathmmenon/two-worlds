"""Compare authored proofs and recovery on exactly the same 100 controlled inputs."""

import json, hashlib
from score_field import locked, here, read, verify
from gate import inspect_pair

root = here / "proof100"
prompts, gold = locked()
selected = [
    (p, r)
    for p, r in zip(prompts, gold, strict=True)
    if r["program"]["kind"] == "count"
]
assert len(selected) == 100
target = root / "translate.jsonl"
content = "".join(
    json.dumps(dict(id=p["id"], prompt=p["translate"])) + "\n" for p, r in selected
).encode()
if target.exists():
    assert target.read_bytes() == content
else:
    target.write_bytes(content)
lock = root / "translation-hash.txt"
if lock.exists():
    assert lock.read_text() == hashlib.sha256(content).hexdigest()
else:
    lock.write_text(hashlib.sha256(content).hexdigest())
for label, path in [
    ("paired", root / "independent.jsonl"),
    ("paired-adaption", here / "specialist77/counts-specialist.jsonl"),
]:
    if not path.exists() or len(read(path)) != 100:
        continue
    observations = []
    for (_, g), a, b in zip(
        selected,
        read(root / "adaption.jsonl"),
        read(path),
        strict=True,
    ):
        assert a["id"] == b["id"] == g["id"]
        result = inspect_pair(a["output"], b["output"])
        exact = result.get("facts") == g["program"]
        ok = False
        if "decision" in result:
            try:
                verify(g["program"], result["decision"])
                ok = True
            except (ValueError, KeyError, AssertionError, TypeError, ArithmeticError):
                pass
        observations.append(
            dict(
                id=g["id"],
                exact_program=exact,
                proof_valid=ok,
                verified=ok and exact,
                model_proof=result.get("proof_source") == "Adaption A, verified",
                review=result["review"],
            )
        )
    totals = {k: sum(r[k] for r in observations) for k in observations[0] if k != "id"}
    print(totals)
    (root / (label + ".json")).write_text(
        json.dumps(dict(totals=totals, rows=observations), indent=2) + "\n"
    )
