"""Run only frozen prompts. No access to gold labels or scores."""

from pathlib import Path
import hashlib, json, sys

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root))
from engine import Reader
from mlx.utils import tree_unflatten
from mlx_lm import batch_generate
import mlx.core as mx
from reading import retry_prompt, usable


def read(f):
    return list(map(json.loads, f.read_text().splitlines()))


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    d = here / "precision" / sys.argv[1]
    for f, h in json.loads((d / "seal.json").read_bytes()).items():
        assert hashlib.sha256((root / f).read_bytes()).hexdigest() == h, f
    mx.set_cache_limit(256 * 1024**2)
    model = Reader(mode="single")
    for phase in sys.argv[2:]:
        name = phase.split("-")[0]
        use_adapter = name == "specialist"
        model.model.update_modules(
            tree_unflatten(
                list(model.layers["specialist" if use_adapter else "plain"].items())
            )
        )
        examples = (
            json.loads((root / "data/examples.json").read_bytes())["translate"]
            if name == "three"
            else []
        )
        rows = read(d / "prompts.jsonl")
        if phase.endswith("-retry"):
            inputs = read(d / (name + ".jsonl"))
            assert [r["id"] for r in inputs] == [r["id"] for r in rows]
            rows = [
                dict(
                    id=r["id"],
                    prompt=retry_prompt(
                        *r["prompt"].split("\nEvidence: ", 1)[1].split("\nClaim: ")
                    ),
                )
                for r, o in zip(rows, inputs, strict=True)
                if not usable(o["output"])
            ]
        path = d / (phase + ".jsonl")
        done = read(path) if path.is_file() else []
        assert done == [] or (len(done) % 6 == 0 or len(done) == len(rows))
        assert [x["id"] for x in done] == [x["id"] for x in rows[: len(done)]]
        with path.open("a") as fp:
            for i in range(len(done), len(rows), 6):
                chunk = rows[i : i + 6]
                batch = [
                    model.tok.encode(
                        model.tok.apply_chat_template(
                            examples + [dict(role="user", content=r["prompt"])],
                            tokenize=False,
                            add_generation_prompt=True,
                            enable_thinking=False,
                        ),
                        add_special_tokens=False,
                    )
                    for r in chunk
                ]
                out = batch_generate(model.model, model.tok, batch, max_tokens=160)
                for r, raw in zip(chunk, out.texts, strict=True):
                    print(json.dumps(dict(id=r["id"], output=raw)), file=fp)
                fp.flush()
                print(phase, i + len(chunk), "of", len(rows), flush=True)


if __name__ == "__main__":
    run()
