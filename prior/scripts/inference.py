"""Greedy Two Worlds inference. Only prompts and training demonstrations enter this file."""

import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def load_model():
    from importlib.metadata import version

    if (
        importlib.metadata.packages_distributions().get("transformers") is None
        or version("transformers") != "5.24.1"
    ):
        subprocess.check_call(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "-q",
                "transformers==5.24.1",
                "accelerate>=1.1",
            ]
        )
    import torch
    from transformers import AutoTokenizer, Qwen3_5ForCausalLM

    if not torch.cuda.is_available():
        raise RuntimeError("Select a GPU runtime and restart.")
    name = "Qwen/Qwen3.5-4B"
    revision = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
    precision = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    meta = dict(
        name=name,
        revision=revision,
        gpu=torch.cuda.get_device_name(),
        precision=str(precision),
        torch=torch.__version__,
        transformers=version("transformers"),
        thinking=False,
        sampling=False,
    )
    print(meta, flush=True)
    tokenizer = AutoTokenizer.from_pretrained(
        name, revision=revision, token=False, padding_side="left"
    )
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    model = Qwen3_5ForCausalLM.from_pretrained(
        name, revision=revision, token=False, dtype=precision, device_map={"": 0}
    ).eval()
    print(
        "Loaded model",
        round(torch.cuda.memory_allocated() / 2**30, 2),
        "GiB",
        flush=True,
    )
    return model, tokenizer, meta


def run(model, tokenizer, meta, rows, demos, mode, name, batch=8):
    import torch

    cap = 12 if mode == "short" else 320
    config = dict(meta, condition=name, batch=batch, limit=cap, mode=mode, demos=demos)
    folder = Path("results")
    folder.mkdir(exist_ok=True)
    output = folder / (name + "-" + mode + ".jsonl")
    key = hashlib.sha256(
        json.dumps([config, rows], sort_keys=True).encode()
    ).hexdigest()
    config["run_hash"] = key
    prior = []
    if output.exists():
        prior = [json.loads(s) for s in output.read_text().splitlines()]
        if [p["id"] for p in prior] != [r["id"] for r in rows[: len(prior)]] or any(
            r["run_hash"] != key for r in prior
        ):
            raise ValueError("Run parameters changed. Use a fresh results folder.")
    output.with_suffix(".config.json").write_text(json.dumps(config, indent=2))
    start = time.monotonic()
    replies = [r["output"] for r in prior]
    with output.open("a") as f, torch.inference_mode():
        for i in range(len(prior), len(rows), batch):
            subset = rows[i : i + batch]
            texts = [
                tokenizer.apply_chat_template(
                    demos + [dict(role="user", content=r[mode])],
                    add_generation_prompt=True,
                    tokenize=False,
                    enable_thinking=False,
                )
                for r in subset
            ]
            x = tokenizer(
                texts, return_tensors="pt", padding=True, add_special_tokens=False
            ).to(model.device)
            ids = model.generate(
                **x,
                do_sample=False,
                max_new_tokens=cap,
                pad_token_id=tokenizer.pad_token_id,
            )
            decoded = tokenizer.batch_decode(
                ids[:, x.input_ids.shape[1] :], skip_special_tokens=True
            )
            for r, t, y in zip(subset, texts, decoded, strict=True):
                replies.append(y)
                rec = dict(
                    id=r["id"],
                    output=y,
                    run_hash=key,
                    prompt_sha256=hashlib.sha256(t.encode()).hexdigest(),
                )
                print(json.dumps(rec), file=f)
            f.flush()
            if len(replies) % 40 == 0 or len(replies) == len(rows):
                print(
                    name,
                    len(replies),
                    "of",
                    len(rows),
                    round(time.monotonic() - start, 1),
                    "seconds",
                    flush=True,
                )
    print("OUTPUT", name, json.dumps(replies), flush=True)
    return output


if __name__ == "__main__" and "inputs" in globals():
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    base, tok, metadata = load_model()
    for condition, examples in [("plain", []), ("three", globals()["examples_short"])]:
        run(base, tok, metadata, globals()["inputs"], examples, "short", condition)
    print("Both development runs complete.", flush=True)
