"""A small, separate system smoke test. No scores or expected answers go to the runtime."""

from pathlib import Path
import gc
import json
import os
from editor import check
from proof import dumps

QUESTIONS = [
    (
        "The share of returning readers rose from 20% to 30%. Both readership totals are unavailable.",
        "More readers returned.",
    ),
    (
        "The share of returning readers rose from 20% to 30%. The readership totals were 500 and 500 respectively.",
        "More readers returned.",
    ),
    (
        "The share of returning readers rose from 20% to 30%. The readership totals were 1000 and 500 respectively.",
        "More readers returned.",
    ),
    (
        "In 2011, 64.3% of households owned their home in England and Wales. By 2021 the share was 62.5%. The extract omits the total number of households in each census.",
        "The number of households owning their home fell.",
    ),
    (
        "In 2011, 64.3% of households owned their home in England and Wales. By 2021 the share was 62.5%. The extract omits the total number of households in each census.",
        "The share fell by 1.8 percentage points.",
    ),
    (
        "In 2011, 64.3% of households owned their home in England and Wales. By 2021 the share was 62.5%. The extract omits the total number of households in each census.",
        "The share fell by 1.8% relative to the 2011 share.",
    ),
]
LAYOUT = "[earlier total, later total, earlier count, later count]."


def run():
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    import torch
    from submission.adaption import infer as a
    from submission.independent import infer as b

    base, tok, meta = a.load_model()
    model, meta = a.attach(base, meta, Path("submission/adaption"))
    raw_a = []
    for ev, q in QUESTIONS:
        raw_a.append(a.ask(tok, model, ev, q, LAYOUT))
        print("Adaption audit", len(raw_a), flush=True)
    del model, base, tok
    gc.collect()
    torch.cuda.empty_cache()
    tok, model = b.load(Path("submission/independent"))
    data = {"adaption": meta, "independent": b.EXPECTED, "outputs": []}
    for (ev, q), audit in zip(QUESTIONS, raw_a, strict=True):
        x = b.inspect_claim(tok, model, ev, q)
        translation = dumps(x["interpretation"]) if "interpretation" in x else x["raw"]
        data["outputs"].append(check(ev, q, audit, translation))
        Path("tw2-Live.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
        print("Two Worlds", len(data["outputs"]), flush=True)
    print("Saved tw2-Live.json", flush=True)


if __name__ == "__main__":
    run()
