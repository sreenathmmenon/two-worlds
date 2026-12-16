"""Check a downloaded AutoScientist archive, emit an inference kit without executing source from it."""

import ast
import json
import hashlib
import argparse
from pathlib import Path


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def parts():
    cell = Path("reference/cell2.py").read_text()
    checkpoint = cell[
        cell.index('"""Inspect only') : cell.index("import importlib.util, tempfile")
    ]
    attach = Path("reference/cell3.py").read_text()
    body = attach[
        attach.index("    config=LoraConfig") : attach.index("tuned,model_meta=attach")
    ]
    return checkpoint, body


def create(archive):
    checkpoint, body = parts()
    ns = {}
    exec(compile(checkpoint, "checkpoint", "exec"), ns)
    info = ns["extract_adapter"](archive)
    info["sha256"] = digest(archive)
    info["bytes"] = archive.stat().st_size
    info["archive"] = archive.name
    print(json.dumps(info, indent=2))
    assert info["tensor_count"] == 256 and info["settings"]["r"] == 64
    assert info["settings"]["base_model_name_or_path"].endswith("Qwen3.5-4B")
    if (
        info["sha256"]
        == "9d83463557d6c0e30af9543fa65c64b8f1de5de04ef23840a6cc8a63526eabd4"
    ):
        raise ValueError("Run A archive supplied for B")
    Path("reference/checkpoint.json").write_text(json.dumps(info, indent=2))
    Path("reference/b.json").write_text(
        json.dumps(dict(challenger=[archive.name, info["bytes"], info["sha256"]]))
    )
    src = Path("reference/cell2.py").read_text().split("def run(")[0]
    src = src[: src.index("    if (")] + src[src.index("    import torch") :]
    src = src.replace(
        '"""Greedy Two Worlds inference. Only prompts and training demonstrations enter this file."""',
        '"""Two Worlds B • local inference with a verified language adapter."""',
    )
    src += (
        """\nimport argparse
import torch
from peft import LoraConfig, get_peft_model
from safetensors import safe_open
from proof import solve, parse, SCHEMA
CONFIG='adapter_config.json'
WEIGHTS='adapter_model.safetensors'
def attach(base,meta,directory):
    info=json.loads(Path(__file__).with_name("checkpoint.json").read_text())
    for file in [CONFIG,WEIGHTS]:
        with (directory/file).open("rb") as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=info[file]:
                raise ValueError("Checkpoint hash mismatch")
"""
        + body
        + """
def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("--weights",type=Path,default=Path(__file__).parent)
    arg.add_argument("--evidence",required=True)
    arg.add_argument("--claim",required=True)
    args=arg.parse_args()
    if not __debug__:raise RuntimeError("Run with Python assertions enabled")
    base,tok,meta=load_model()
    model,meta=attach(base,meta,args.weights)
    prompt=SCHEMA+"\\nEvidence: "+args.evidence+"\\nClaim: "+args.claim
    messages=[dict(role='user',content=prompt)]
    text=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
    x=tok(text,return_tensors='pt',add_special_tokens=False).to(model.device)
    if x.input_ids.shape[-1]>4096:raise ValueError("Use a short excerpt")
    with torch.inference_mode():
        y=model.generate(**x,do_sample=False,max_new_tokens=160,pad_token_id=tok.pad_token_id)
    raw=tok.decode(y[0,x.input_ids.shape[-1]:],skip_special_tokens=True)
    print("Proposed interpretation",raw)
    try:proof=solve(parse(raw))
    except (KeyError,ValueError,TypeError,ArithmeticError,RecursionError):
        raise SystemExit("Review needed. The translation does not define valid arithmetic.")
    print("Check the proposed facts against the source before using this conditional result.")
    print(json.dumps(proof,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
"""
    )
    ast.parse(src)
    Path("submission/infer.py").write_text(src)
    for path in ["reference/checkpoint.json", "proof.py"]:
        (Path("submission") / Path(path).name).write_bytes(Path(path).read_bytes())
    Path("submission/requirements.txt").write_text(
        "torch>=2.7\ntransformers==5.24.1\npeft>=0.18,<1\naccelerate>=1.1\nsafetensors>=0.6\n"
    )
    Path("submission/unpack.py").write_text(
        checkpoint
        + """
if __name__=="__main__":
    import sys
    if sys.version_info<(3,14):raise SystemExit('Python 3.14 or later with zstd is required for this archive')
    folder=Path(__file__).resolve().parent
    src=Path(sys.argv[1])
    info=json.loads((folder/'checkpoint.json').read_text())
    with src.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['sha256']:raise ValueError('Unexpected archive')
    for name in (CONFIG,WEIGHTS):
        if (folder/name).exists():raise FileExistsError('Move existing adapter files first')
    print(extract_adapter(src,folder))
"""
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    create(parser.parse_args().file)
