"""Select the single existing translation task. No evaluation examples."""

from pathlib import Path
import csv, hashlib, json
from collections import Counter
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proof import solve
from verify import verify, read

root = Path(__file__).resolve().parents[1]
src = root / "data/TwoWorlds-Editor.csv"
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "58056384c93b3cc3d30c9744751ca579cf36a0aaaa57a92571a5eba88c6b2917"
)
out = []
with src.open() as f:
    for row, ref in zip(
        csv.DictReader(f), read(root / "data/train.jsonl"), strict=True
    ):
        if ref["mode"] != "translate":
            continue
        d = json.loads(row["completion"])
        assert d == ref["program"]
        verify(d, solve(d))
        out.append(row)
assert len(out) == len(set(r["prompt"] for r in out)) == 1069
path = Path(__file__).with_name("Two-Worlds-Translator.csv")
with path.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
    w.writeheader()
    w.writerows(out)
print(
    Counter(json.loads(r["completion"])["kind"] for r in out),
    hashlib.sha256(path.read_bytes()).hexdigest(),
)
