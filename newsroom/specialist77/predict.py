"""Run the exact Adaption translator alone on Apple Silicon."""

import json, argparse, sys
from pathlib import Path

folder = Path(__file__).resolve().parent
if not (folder / "engine.py").exists():
    sys.path.insert(0, str(folder.parent))
from engine import Reader
from proof import SCHEMA
from precision_safe import review as review_reading


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions for file checks")
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--claim", required=True)
    args = parser.parse_args()
    if len(args.evidence) + len(args.claim) > 2000:
        raise SystemExit("Use one short excerpt.")
    model = Reader(mode="single", single=folder)
    raw = model.decode(
        "specialist",
        SCHEMA + "\nEvidence: " + args.evidence + "\nClaim: " + args.claim,
        160,
    )
    result = review_reading(
        raw,
        args.evidence,
        args.claim,
        lambda query: model.decode("specialist", query, 160),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if "hold" in result:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
