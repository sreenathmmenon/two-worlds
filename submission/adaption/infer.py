"""Two Worlds A • load the original Adaption adapter for direct audits."""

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



import argparse
import tempfile
from peft import LoraConfig,get_peft_model
import torch
from safetensors import safe_open
from proof import AUDIT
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


def attach(base,meta,directory):
    info=json.loads(Path(__file__).with_name("checkpoint.json").read_text())
    for file in [CONFIG,WEIGHTS]:
        with (directory/file).open("rb") as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=info[file]:
                raise ValueError("Checkpoint hash mismatch")
    config=LoraConfig.from_pretrained(str(directory),local_files_only=True)
    tuned=get_peft_model(base,config).eval()
    actual={k:v for k,v in tuned.named_parameters() if '.lora_' in k}
    def norm(k):
        return k.replace('.language_model.', '.').replace('.default.', '.')
    values={norm(k):v for k,v in actual.items()}
    assert len(values)==len(actual)==info['tensor_count']
    with safe_open(str(directory/WEIGHTS),framework='pt',device='cpu') as sf:
        assert set(values)=={norm(k) for k in sf.keys()}
        for k in sf.keys():
            t=sf.get_tensor(k)
            parameter=values[norm(k)]
            assert parameter.shape==t.shape and torch.isfinite(t).all()
            with torch.no_grad():
                parameter.copy_(t)
            v=parameter.detach().cpu()
            if not torch.equal(v,t.to(v.dtype)):raise ValueError('Adapter tensor mismatch: '+k)
    print('Verified every loaded adapter tensor.',flush=True)
    return tuned,dict(meta,adapter_sha256=info[WEIGHTS],adapter_config_sha256=info[CONFIG],peft=importlib.metadata.version('peft'))

def ask(tok,model,evidence,claim,layout):
    text=AUDIT+layout+'\nEvidence: '+evidence+'\nClaim: '+claim
    prompt=tok.apply_chat_template([dict(role='user',content=text)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    x=tok(prompt,return_tensors="pt",add_special_tokens=False).to(model.device)
    if x.input_ids.shape[1]>4096:raise ValueError('Choose a short, relevant excerpt.')
    with torch.inference_mode():
        out=model.generate(**x,do_sample=False,max_new_tokens=320,pad_token_id=tok.pad_token_id)
    return tok.decode(out[0,x.input_ids.shape[1]:],skip_special_tokens=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,default=Path(__file__).parent)
    p.add_argument('--evidence',required=True)
    p.add_argument('--claim',required=True)
    p.add_argument('--layout',default='[earlier total, later total, earlier count, later count].')
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Enable Python assertions.')
    base,tok,meta=load_model()
    with tempfile.TemporaryDirectory() as tmp:
        root=args.weights
        if root.is_file():
            import zstandard
            with root.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!='9d83463557d6c0e30af9543fa65c64b8f1de5de04ef23840a6cc8a63526eabd4':raise ValueError('Archive mismatch')
            with root.open('rb') as src,(Path(tmp)/'weights.tar').open('wb') as dst:
                zstandard.ZstdDecompressor().copy_stream(src,dst)
            root=Path(tmp)
            extract_adapter(root/'weights.tar',root)
        model,_=attach(base,meta,root)
    print(ask(tok,model,args.evidence,args.claim,args.layout))
if __name__=='__main__':main()
