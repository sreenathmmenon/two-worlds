"""Generate from prompts and frozen weights alone. No reference labels."""

from engine import Reader, here, checksum
from mlx_lm import batch_generate
from mlx.utils import tree_unflatten
import json, time

path = here / "direction120"
file = path / "prompts.jsonl"
assert checksum(file) == json.loads((path / "lock.json").read_bytes())[file.name]
rows = [json.loads(l) for l in file.read_text().splitlines()]
reader = Reader()
for label in ["independent", "plain"]:
    reader.model.update_modules(tree_unflatten(list(reader.layers[label].items())))
    output = path / (label + ".jsonl")
    offset = len(output.read_text().splitlines()) if output.exists() else 0
    t = time.monotonic()
    with output.open("a") as f:
        for i in range(offset, len(rows), 6):
            part = rows[i : i + 6]
            prompts = []
            for row in part:
                text = reader.tok.apply_chat_template(
                    [dict(role="user", content=row["prompt"])],
                    tokenize=False,
                    add_generation_prompt=True,
                    enable_thinking=False,
                )
                prompts.append(reader.tok.encode(text, add_special_tokens=False))
            generation = batch_generate(
                reader.model, reader.tok, prompts, max_tokens=160
            )
            for r, reply in zip(part, generation.texts, strict=True):
                print(json.dumps(dict(id=r["id"], output=reply)), file=f)
            f.flush()
            print(label, i + len(part), round(time.monotonic() - t, 2), flush=True)
