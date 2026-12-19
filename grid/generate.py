"""Optional fresh MLX inference. Outputs go into a new directory outside the archive."""
import argparse
import json
import os
from pathlib import Path
import sys
from design import HERE, ROOT, examples, questions
from score_grid import ROWS, results, metrics


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("reader", choices=["specialist", "plain", "three", "matched"])
    parser.add_argument("directory", type=Path, help="New, empty output directory")
    args = parser.parse_args()
    dest = args.directory.resolve()
    if dest.is_relative_to(ROOT):
        raise SystemExit("Choose a fresh output location outside the project.")
    dest.mkdir(parents=True, exist_ok=False)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    sys.path.insert(0, str(ROOT / "newsroom"))
    from engine import Reader
    from mlx.utils import tree_unflatten
    from mlx_lm import batch_generate
    import mlx.core as mx
    mx.set_cache_limit(256 * 1024**2)
    model = Reader(mode="single", single=ROOT / "newsroom/specialist77")
    key = args.reader
    tag = "specialist" if key == "specialist" else "plain"
    model.model.update_modules(tree_unflatten(list(model.layers[tag].items())))
    demo = {"matched": examples(), "three": json.loads((ROOT / "data/examples.json").read_bytes())["translate"]}.get(key, [])
    prompts = questions(ROWS)
    with (dest / (key+"-first.jsonl")).open("x") as stream:
        for start in range(0, len(prompts), 12):
            block = prompts[start:start+12]
            tokens = []
            for q in block:
                text = model.tok.apply_chat_template(demo+[dict(role="user",content=q["prompt"])],
                                                     tokenize=False, add_generation_prompt=True, enable_thinking=False)
                tokens.append(model.tok.encode(text, add_special_tokens=False))
            output = batch_generate(model.model,model.tok,tokens,max_tokens=160)
            for q,v in zip(block,output.texts,strict=True):
                print(json.dumps(dict(id=q["id"],output=v)),file=stream)
            stream.flush()
            print(start+len(block), "/", len(prompts), flush=True)
    print(metrics(results(ROWS,key,dest)))


if __name__ == "__main__":
    run()
