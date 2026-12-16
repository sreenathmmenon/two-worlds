"""Use the original Adaption graders and input hashes when showing the first study."""

import sys, hashlib, json
from pathlib import Path
from verify import read


def append(data):
    root = Path("prior")
    sys.path.insert(0, str(root.resolve()))
    from twoworlds.score import score, load_predictions

    for path, h in json.loads((root / "evidence/blind.json").read_text())[
        "sha256"
    ].items():
        assert hashlib.sha256((root / path).read_bytes()).hexdigest() == h, path
    rows = read(root / "data/blind/records.jsonl")
    prompts = read(root / "data/blind/inputs.jsonl")
    sample = json.loads((root / "notebooks/audit-sample.json").read_text())
    for mode, name in (("short", "blind"), ("audit", "sample")):
        indices = range(len(rows)) if name == "blind" else sample["indices"]
        cases = [rows[i] for i in indices]
        inputs = [prompts[i] for i in indices]
        data["rows"][name] = [
            dict(
                id=r["id"],
                group=r["group"],
                ev=r["evidence"],
                claim=r["claim"],
                truth=r["target"]["verdict"],
                ref=r["target"],
            )
            for r in cases
        ]
        for label, key in [
            ("plain", "plain"),
            ("three", "three"),
            ("adapted", "incumbent"),
        ]:
            f = root / "results/blind" / (label + "-" + mode + ".jsonl")
            c = json.loads(f.with_suffix(".config.json").read_text())
            h = c.pop("run_hash")
            assert (
                c["condition"] == label
                and c["mode"] == mode
                and c["revision"] == "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
            )
            if label == "adapted":
                assert (
                    c["adapter_sha256"]
                    == json.loads(Path("reference/incumbent.json").read_text())[
                        "adapter_model.safetensors"
                    ]
                )
            assert (
                hashlib.sha256(
                    json.dumps([c, inputs], sort_keys=True).encode()
                ).hexdigest()
                == h
            )
            assert all(
                a["run_hash"] == h and a["id"] == r["id"]
                for a, r in zip(read(f), cases, strict=True)
            )
            raw = load_predictions(f, cases)
            s, _, m = score(cases, raw, mode)
            ref = "first-" + key + "-" + mode
            data["a"][ref] = {k: dict(pred=m[k], raw=v) for k, v in raw.items()}
            data["m"][name + "-" + key + "-" + mode] = dict(
                n=len(cases),
                positive=len(cases) // 3,
                unknown=len(cases) // 3,
                groups=len(cases) // 3,
                perfect=s["complete_groups"]["count"],
                correct=s["accuracy"]["count"],
                proof=s.get("opposite_worlds", {}).get("count"),
                false_approval=s["false_approvals"]["count"],
                missed=s["missed_approvals"]["count"],
                invalid=s["invalid_or_missing"]["count"],
            )
