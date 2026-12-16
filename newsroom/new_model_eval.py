"""Post-training trials on the same inputs, local MLX precision throughout."""

from engine import Reader, here, root
import mlx.core as mx
from mlx_lm import batch_generate
from mlx.utils import tree_unflatten
import json, time, hashlib


def read(file):
    return [json.loads(l) for l in file.read_text().splitlines()]


folder = here / "specialist77"
weights = json.loads((folder / "checkpoint.json").read_bytes())
assert (
    weights["adapter_model.safetensors"]
    == "d487227bce74abf34c9bec69ceff91d98fe1152754aa8811514bec636475e8ae"
)
mx.set_cache_limit(256 * 1024**2)
reader = Reader(mode="single", single=folder)
demos = json.loads((root / "data/examples.json").read_text())["translate"]
tests = {
    "heldout": [
        dict(id=r["id"], prompt=r["translate"])
        for r in read(root / "data/inputs.jsonl")
    ],
    "direction": read(here / "direction120/prompts.jsonl"),
    "counts": read(here / "proof100/translate.jsonl"),
}
assert [len(x) for x in tests.values()] == [204, 120, 100]
for task, label in [
    ("heldout", "specialist"),
    ("direction", "specialist"),
    ("counts", "specialist"),
    ("heldout", "plain"),
    ("heldout", "three"),
    ("direction", "three"),
]:
    rows = tests[task]
    reader.model.update_modules(
        tree_unflatten(
            list(reader.layers["plain" if label == "three" else label].items())
        )
    )
    output = folder / (task + "-" + label + ".jsonl")
    prev = read(output) if output.exists() else []
    prefix = demos if label == "three" else []
    digest = hashlib.sha256(
        json.dumps([rows, prefix, label, 160, 8], sort_keys=True).encode()
    ).hexdigest()
    assert [r["id"] for r in prev] == [r["id"] for r in rows[: len(prev)]] and all(
        r["run"] == digest for r in prev
    )
    t = time.monotonic()
    with output.open("a") as f:
        for i in range(len(prev), len(rows), 8):
            part = rows[i : i + 8]
            prompts = []
            for row in part:
                text = reader.tok.apply_chat_template(
                    prefix + [dict(role="user", content=row["prompt"])],
                    tokenize=False,
                    add_generation_prompt=True,
                    enable_thinking=False,
                )
                prompts.append(reader.tok.encode(text, add_special_tokens=False))
            generation = batch_generate(
                reader.model, reader.tok, prompts, max_tokens=160
            )
            for r, reply in zip(part, generation.texts, strict=True):
                print(json.dumps(dict(id=r["id"], output=reply, run=digest)), file=f)
            f.flush()
            print(
                task, label, i + len(part), round(time.monotonic() - t, 2), flush=True
            )
