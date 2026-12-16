"""Assemble a portable GPU evaluation from the locked inference source and prompts."""

import base64
import hashlib
import json
import zlib
from pathlib import Path


def code(text):
    compile(text, "adapted", "exec")
    return dict(
        cell_type="code",
        metadata={},
        source=text.splitlines(keepends=True),
        execution_count=None,
        outputs=[],
    )


def notebook(split="dev", hardware="T4"):
    manifest = Path(
        "evidence/blind.json" if split == "blind" else "evidence/verification.json"
    )
    data = Path("data", split, "inputs.jsonl")
    payload = data.read_bytes()
    pin = json.loads(manifest.read_text())["sha256"][str(data)]
    if hashlib.sha256(payload).hexdigest() != pin:
        raise ValueError("Changed inputs")
    prior = json.loads(Path("results/dev/three-short.config.json").read_text())
    material = base64.b64encode(zlib.compress(payload, 9)).decode()
    pre = f"""import base64, zlib, json, hashlib
raw=zlib.decompress(base64.b64decode({material!r}))
assert hashlib.sha256(raw).hexdigest()=={pin!r}
inputs=[json.loads(line) for line in raw.splitlines()]
assert all(set(r)=={{"id","short","audit"}} for r in inputs)
demos={prior["demos"]!r}
print("Verified",len(inputs),"prompts. No answer key loaded.")
"""
    inference = Path("scripts/inference.py").read_text().split("if __name__ ==")[0]
    loader = Path("scripts/checkpoint.py").read_text()
    runtime = """
import importlib.util, tempfile
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN']='1'
if not importlib.util.find_spec("peft"):
    subprocess.check_call([sys.executable,"-m","pip","install","-q","peft>=0.18,<1"])
base,tok,meta=load_model()
"""
    info = json.loads(Path("evidence/adapter.json").read_text())
    verify = f"""from pathlib import Path
import time, hashlib
archive=Path('{info["archive_name"]}')
for step in range(120):
    size=archive.stat().st_size if archive.exists() else 0
    if size==317270698:break
    if step%6==0:print('Transfer bytes',size,flush=True)
    time.sleep(5)
assert size==317270698
with archive.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='{info["archive_hash"]}'
print('Archive verified',flush=True)
"""
    attach = (
        verify
        + """from peft import LoraConfig, get_peft_model
import torch
from safetensors import safe_open


def attach(base,meta):
    directory=Path(tempfile.mkdtemp())
    # Adaption uses zstd despite the .tgz suffix. Colab Python needs a decoder.
    import importlib.util, shutil
    if importlib.util.find_spec('zstandard') is None:
        subprocess.check_call([sys.executable,'-m','pip','install','-q','zstandard'])
    import zstandard
    uncompressed=directory/'checkpoint.tar'
    with archive.open('rb') as src, uncompressed.open('wb') as out:
        zstandard.ZstdDecompressor().copy_stream(src,out)
    info=extract_adapter(uncompressed,directory)
    print(info,flush=True)
    assert info['tensor_count']==256 and info['settings']['r']==64
    source=info['settings']['base_model_name_or_path'] or ''
    if source and 'Qwen3.5-4B' not in source:raise ValueError('Check adapter backbone')
    # The exported multimodal adapter includes language_model in each key.
    # Match the text-only model via canonical names. Copy, then compare all tensors.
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
tuned,model_meta=attach(base,meta)
"""
    )
    evaluation = """
run(tuned,tok,model_meta,inputs,[],'short','adapted')
"""
    if split == "blind":
        runtime += """
import torch
batch=32 if torch.cuda.get_device_properties(0).total_memory>36*2**30 else 12
for name,examples in [('plain',[]),('three',demos)]:
    run(base,tok,meta,inputs,examples,'short',name,batch=batch)
"""
        evaluation = evaluation.replace("'adapted')", "'adapted',batch=batch)")
    evaluation += """
import shutil
shutil.make_archive("tw-results","zip","results")
print("Saved tw-results.zip",flush=True)
"""
    title = "Two Worlds - " + split + " checkpoint.ipynb"
    desc = (
        "# Two Worlds  /  "
        + split
        + " evaluation\n\nPrivate session. Upload the AutoScientist archive into the runtime Files panel while the base loads. Startup verifies the prompt hash. Load only adapter weights and verify each tensor before decoding. Download tw-results.zip to score locally."
    )
    cells = [dict(cell_type="markdown", metadata={}, source=[desc])] + [
        code(s) for s in (pre, inference + loader + runtime, attach, evaluation)
    ]
    if split == "blind":
        cells.append(
            code(
                Path("scripts/audit_cell.py").read_text()
                + "\naudit_sample(run,tuned,tok,model_meta,meta,inputs)"
            )
        )
    nb = dict(
        nbformat=4,
        nbformat_minor=0,
        metadata=dict(
            accelerator="GPU",
            colab=dict(name=title, gpuType=hardware),
            kernelspec=dict(name="python3", display_name="Python 3"),
        ),
        cells=cells,
    )
    Path("notebooks", title).write_text(json.dumps(nb, indent=1))
    print(title)


if __name__ == "__main__":
    notebook()
