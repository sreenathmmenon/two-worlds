from acs_review_score import folder, read, selected, tags
from acs_score import root, check_lock
from engine import Reader
from mlx.utils import tree_unflatten
from mlx_lm import batch_generate
import mlx.core as mx
import json

check_lock()
mx.set_cache_limit(256 * 1024**2)
m = Reader(mode="single")
for tag in tags:
    rows = selected(tag)
    print(tag, len(rows), flush=True)
    m.model.update_modules(
        tree_unflatten(
            list(m.layers["specialist" if tag == "specialist" else "plain"].items())
        )
    )
    demos = (
        json.loads((root / "data/examples.json").read_text())["translate"]
        if tag == "three"
        else []
    )
    f = folder / (tag + ".jsonl")
    prev = read(f) if f.exists() else []
    assert [r["id"] for r in prev] == [r["id"] for r in rows[: len(prev)]] and (
        len(prev) == len(rows) or len(prev) % 6 == 0
    )
    with f.open("a") as out:
        for i in range(len(prev), len(rows), 6):
            part = rows[i : i + 6]
            queries = [
                m.tok.encode(
                    m.tok.apply_chat_template(
                        demos + [dict(role="user", content=r["prompt"])],
                        tokenize=False,
                        add_generation_prompt=True,
                        enable_thinking=False,
                    ),
                    add_special_tokens=False,
                )
                for r in part
            ]
            gen = batch_generate(m.model, m.tok, queries, max_tokens=160)
            for row, answer in zip(part, gen.texts, strict=True):
                print(json.dumps(dict(id=row["id"], output=answer)), file=out)
            out.flush()
            print(tag, i + len(part), flush=True)
