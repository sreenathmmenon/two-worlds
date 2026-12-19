"""Count serialized input token IDs with the exact MLX tokenizer and chat settings."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from design import HERE, ROOT, examples, make, questions


def count(base):
    from mlx_lm.utils import load_tokenizer
    lock = json.loads((HERE / 'inputs.json').read_bytes())
    for n in ['chat_template.jinja', 'tokenizer.json', 'config.json']:
        path = base / n
        assert hashlib.sha256(path.read_bytes()).hexdigest() == lock['../newsroom/models/base/' + n]
    tok = load_tokenizer(base)
    prompts = questions(make(json.loads((HERE / "season.json").read_bytes())))
    sets = {"no_examples": [], "three": json.loads((ROOT / "data/examples.json").read_bytes())["translate"],
            "matched": examples()}
    for q in prompts:
        row = {"id": q["id"]}
        for key, demo in sets.items():
            text = tok.apply_chat_template(demo + [dict(role="user", content=q["prompt"])],
                                           tokenize=False, add_generation_prompt=True, enable_thinking=False)
            row[key] = len(tok.encode(text, add_special_tokens=False))
        yield row


if __name__ == "__main__":
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "newsroom/models/base"
    rows = list(count(base))
    assert len(rows) == 72
    for k in list(rows[0])[1:]:
        print(k, sum(r[k] for r in rows))
    if "--write" in sys.argv:
        with (HERE / "tokens.csv").open("w") as fp:
            w = csv.DictWriter(fp, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    else:
        with (HERE / "tokens.csv").open() as fp:
            assert list(csv.DictReader(fp)) == [{k:str(v) for k,v in r.items()} for r in rows]
