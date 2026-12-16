from engine import Reader, here, checksum
from mlx.utils import tree_unflatten
import mlx.core as mx
from mlx_lm import batch_generate
import time, json, sys

folder = here / "editorial"


def read(f):
    return [json.loads(x) for x in (folder / f).read_text().splitlines()]


for name, digest in read("lock.json")[0].items():
    assert checksum(folder / name) == digest
rows = read("prompts.jsonl")
mx.set_cache_limit(256 * 1024**2)
labels = ["plain", "three"] if "--base" in sys.argv else ["editorial"]
if "editorial" in labels:
    ref = json.loads((folder / "checkpoint.json").read_text())
    model = Reader(
        mode="single", single=folder, pinned=ref["adapter_model.safetensors"]
    )
else:
    model = Reader(mode="single")
for label in labels:
    model.model.update_modules(
        tree_unflatten(
            list(
                model.layers["specialist" if label == "editorial" else "plain"].items()
            )
        )
    )
    demos = read("demos.jsonl") if label == "three" else []
    f = folder / (label + ".jsonl")
    t = time.monotonic()
    n = len(f.read_text().splitlines()) if f.exists() else 0
    with f.open("a") as out:
        for i in range(n, len(rows), 6):
            part = rows[i : i + 6]
            prompts = [
                model.tok.encode(
                    model.tok.apply_chat_template(
                        demos + [dict(role="user", content=r["prompt"])],
                        tokenize=False,
                        add_generation_prompt=True,
                        enable_thinking=False,
                    ),
                    add_special_tokens=False,
                )
                for r in part
            ]
            resp = batch_generate(model.model, model.tok, prompts, max_tokens=240)
            for r, y in zip(part, resp.texts, strict=True):
                print(json.dumps(dict(id=r["id"], output=y)), file=out)
            out.flush()
            print(label, i + len(part), round(time.monotonic() - t, 1), flush=True)
