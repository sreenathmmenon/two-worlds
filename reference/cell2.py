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


"""Inspect only the two PEFT files, without unpacking any archive paths or Python."""

import hashlib
import json
import struct
import tarfile
from pathlib import Path

CONFIG = "adapter_config.json"
WEIGHTS = "adapter_model.safetensors"


def extract_adapter(archive, out=None):
    info = {}
    with tarfile.open(archive, "r|*") as t:
        for member in t:
            key = Path(member.name).name
            if key not in (CONFIG, WEIGHTS):
                continue
            if key in info or not member.isfile() or member.size > 2**31:
                raise ValueError("Ambiguous or unsafe adapter archive")
            src = t.extractfile(member)
            h = hashlib.sha256()
            if key == CONFIG:
                if member.size > 2**20:
                    raise ValueError("Config too large")
                data = src.read()
                cfg = json.loads(data)
                if (
                    cfg.get("peft_type") != "LORA"
                    or cfg.get("auto_mapping")
                    and cfg["auto_mapping"].get("parent_library", "").split(".")[0]
                    != "transformers"
                ):
                    raise ValueError("Inspect adapter configuration")
                if out is not None:
                    (out / key).write_bytes(data)
                h.update(data)
                info["settings"] = {
                    k: cfg.get(k)
                    for k in [
                        "base_model_name_or_path",
                        "peft_type",
                        "r",
                        "lora_alpha",
                        "target_modules",
                        "task_type",
                    ]
                }
            else:
                prefix = src.read(8)
                n = struct.unpack("<Q", prefix)[0]
                if not 2 < n <= 32 * 1024**2:
                    raise ValueError("Unexpected header")
                header = src.read(n)
                params = json.loads(header)
                keys = sorted(k for k in params if k != "__metadata__")
                if not keys or not all(".lora_" in k for k in keys):
                    raise ValueError("Inspect non-LoRA tensors before loading")
                info["tensor_count"] = len(keys)
                info["sample_keys"] = keys[:2]
                h.update(prefix + header)
                dst = (out / key).open("wb") if out is not None else None
                try:
                    if dst:
                        dst.write(prefix + header)
                    while chunk := src.read(2**20):
                        h.update(chunk)
                        if dst:
                            dst.write(chunk)
                finally:
                    if dst:
                        dst.close()
            info[key] = h.hexdigest()
    if WEIGHTS not in info or CONFIG not in info:
        raise ValueError("Adapter not present in archive")
    return info

import importlib.util, tempfile
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN']='1'
if not importlib.util.find_spec("peft"):
    subprocess.check_call([sys.executable,"-m","pip","install","-q","peft>=0.18,<1"])
base,tok,meta=load_model()

import torch
batch=32 if torch.cuda.get_device_properties(0).total_memory>36*2**30 else 12
for name,examples in [('plain',[]),('three',demos)]:
    run(base,tok,meta,inputs,examples,'short',name,batch=batch)
