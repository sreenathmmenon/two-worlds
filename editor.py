"""Run both adapters sequentially on one GPU, or inspect a recorded pair offline."""

import argparse
import gc
import json
from pathlib import Path
from gate import inspect_pair
from proof import dumps

ROOT = Path(__file__).resolve().parent


def live(evidence, claim, layout):
    import torch
    from submission.adaption import infer as a
    from submission.independent import infer as b

    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    base, tok, meta = a.load_model()
    model, _ = a.attach(base, meta, ROOT / "submission/adaption")
    audit = a.ask(tok, model, evidence, claim, layout)
    del model, base, tok
    gc.collect()
    torch.cuda.empty_cache()
    result = b.inspect_claim(*b.load(ROOT / "submission/independent"), evidence, claim)
    raw = (
        dumps(result["interpretation"]) if "interpretation" in result else result["raw"]
    )
    return audit, raw


def recorded(ident):
    def find(path):
        with (ROOT / path).open() as f:
            for line in f:
                row = json.loads(line)
                if row["id"] == ident:
                    return row
        raise ValueError(f"Unknown example {ident} for {path}")

    row = find("data/gold.jsonl")
    return (
        row["evidence"],
        row["claim"],
        find("results/incumbent-audit.jsonl")["output"],
        find("results/rescue-translate.jsonl")["output"],
    )


def check(evidence, claim, audit, raw):
    return dict(
        evidence=evidence,
        claim=claim,
        raw_adaption=audit,
        raw_colab=raw,
        result=inspect_pair(audit, raw),
        caution="Check figures and interpretation against the source. Both models can agree on an error. Review every draft before publication.",
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--replay", metavar="CASE_ID")
    group.add_argument("--evidence")
    p.add_argument("--claim")
    p.add_argument(
        "--layout", default="[earlier total, later total, earlier count, later count]."
    )
    args = p.parse_args()
    if args.replay:
        row = recorded(args.replay)
    else:
        if not args.claim or not args.evidence:
            p.error("Supply both evidence and claim.")
        row = (args.evidence, args.claim, *live(args.evidence, args.claim, args.layout))
    print(json.dumps(check(*row), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
