"""Generate an answer-free Colab notebook from the exact development prompts."""

import base64
import csv
import hashlib
import json
import zlib
from pathlib import Path

dev = Path("data/dev/inputs.jsonl").read_bytes()
with open("data/editorial/TwoWorlds-Editorial.csv", newline="") as f:
    pairs = list(csv.DictReader(f))
audit = list(
    map(json.loads, Path("data/editorial/audit.jsonl").read_text().splitlines())
)
examples = []
for label, family in [
    ("INSUFFICIENT", "counts"),
    ("SUPPORTED", "units"),
    ("CONTRADICTED", "overlap"),
]:
    sample = next(
        p
        for r, p in zip(audit, pairs, strict=True)
        if r["mode"] == "short" and r["family"] == family and p["completion"] == label
    )
    examples.extend(
        [
            dict(role="user", content=sample["prompt"]),
            dict(role="assistant", content=label),
        ]
    )
loader = f"""import base64, hashlib, json, zlib
# Compressed UTF-8 JSON Lines. Each entry has just an ID and two prompts.
raw=zlib.decompress(base64.b64decode({base64.b64encode(zlib.compress(dev, 9)).decode()!r}))
assert hashlib.sha256(raw).hexdigest()=={hashlib.sha256(dev).hexdigest()!r}
inputs=[json.loads(s) for s in raw.splitlines()]
assert len(inputs)==180 and all(set(r)=={{"id","short","audit"}} for r in inputs)
examples_short={examples!r}
print("Loaded",len(inputs),"development prompts and three demonstrations from training.")
"""
code = Path("scripts/inference.py").read_text()
for src in [loader, code]:
    compile(src, "colab", "exec")


def cell(source, kind="code"):
    out = dict(cell_type=kind, metadata={}, source=source.splitlines(keepends=True))
    if kind == "code":
        out.update(execution_count=None, outputs=[])
    return out


nb = dict(
    nbformat=4,
    nbformat_minor=0,
    metadata={
        "accelerator": "GPU",
        "colab": {"name": "Two Worlds - Development controls.ipynb", "gpuType": "T4"},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
    },
    cells=[
        cell(
            "# Two Worlds  |  How often does the base model get all three right?\n\nPrivate development run • 180 prompts • no answer key or blind test data. Compare plain and three-example greedy verdicts. Both use the same frozen Qwen revision and decoding. The notebook records raw answers in input order and writes per-example logs under results/. Score locally with the private key. Select a GPU runtime before running all cells.",
            "markdown",
        ),
        cell(loader),
        cell(code),
    ],
)
Path("notebooks/Two Worlds - Development controls.ipynb").write_text(
    json.dumps(nb, indent=1)
)
