"""Question answering with the independently trained Two Worlds adapter."""

import argparse, hashlib, json, zipfile, tempfile, shutil
from pathlib import Path
from proof import SCHEMA, solve, parse

BASE = "Qwen/Qwen3.5-4B"
REV = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
EXPECTED = {
    "adapter_model.safetensors": "c8b8eee7f11936b30b08b58cb0a70d92f7577948c8265070a24a56ab69e59103",
    "adapter_config.json": "267820b149449eaba40772c66e0439f4b74abd93fe22ee3e18fcaa9d09dcdb10",
}


def validate(path):
    if path.is_file():
        with zipfile.ZipFile(path) as z:
            for file, digest in EXPECTED.items():
                if (
                    z.namelist().count(file) != 1
                    or z.getinfo(file).file_size > 128 * 1024**2
                ):
                    raise ValueError("Check archive")
                with z.open(file) as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                        raise ValueError(file + " hash mismatch")
    else:
        for file, digest in EXPECTED.items():
            with (path / file).open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(file + " hash mismatch")


def load(path):
    validate(path)
    import torch
    from transformers import AutoTokenizer, Qwen3_5ForCausalLM
    from peft import PeftModel

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("Use a GPU with BF16 support.")
    tok = AutoTokenizer.from_pretrained(
        BASE, revision=REV, token=False, padding_side="left"
    )
    base = Qwen3_5ForCausalLM.from_pretrained(
        BASE,
        revision=REV,
        token=False,
        dtype=torch.bfloat16,
        device_map={"": 0},
        use_safetensors=True,
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = path
        if path.is_file():
            folder = Path(tmp)
            with zipfile.ZipFile(path) as z:
                for name in EXPECTED:
                    with z.open(name) as src, (folder / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
        model = PeftModel.from_pretrained(
            base, str(folder), local_files_only=True
        ).eval()
        from safetensors import safe_open

        def norm(k):
            return k.replace(".default.", ".")

        params = {norm(k): w for k, w in model.named_parameters() if ".lora_" in k}
        with safe_open(
            str(folder / "adapter_model.safetensors"), framework="pt", device="cpu"
        ) as sf:
            if not params or set(params) != {norm(k) for k in sf.keys()}:
                raise ValueError("Adapter key mismatch")
            for k in sf.keys():
                p = params[norm(k)]
                if not torch.equal(p.detach().cpu(), sf.get_tensor(k).to(p.dtype)):
                    raise ValueError("Adapter parameter mismatch")
    return tok, model


def inspect_claim(tok, model, evidence, claim):
    import torch

    text = SCHEMA + "\nEvidence: " + evidence + "\nClaim: " + claim
    formatted = tok.apply_chat_template(
        [dict(role="user", content=text)],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    x = tok(formatted, return_tensors="pt", add_special_tokens=False).to(model.device)
    if x.input_ids.shape[1] > 4096:
        raise ValueError("Choose a short, relevant excerpt.")
    with torch.inference_mode():
        out = model.generate(
            **x, do_sample=False, max_new_tokens=160, pad_token_id=tok.pad_token_id
        )
    raw = tok.decode(out[0, x.input_ids.shape[1] :], skip_special_tokens=True)
    try:
        obj = parse(raw)
        answer = solve(obj)
    except (ValueError, KeyError, TypeError, ArithmeticError, RecursionError):
        return dict(status="Manual review required", raw=raw)
    return dict(
        status="Check interpretation against source before publishing",
        interpretation=obj,
        conditional_result=answer,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument(
        "--evidence",
        default="The share of returning readers rose from 20% to 30%. Both readership totals are unavailable.",
    )
    ap.add_argument("--claim", default="More readers returned.")
    args = ap.parse_args()
    if args.verify_only:
        validate(args.weights)
        print("Verified both adapter files.")
    else:
        print(
            json.dumps(
                inspect_claim(*load(args.weights), args.evidence, args.claim),
                indent=2,
                ensure_ascii=False,
            )
        )
