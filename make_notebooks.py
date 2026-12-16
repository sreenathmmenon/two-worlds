import base64
import hashlib
import json
import zlib
from pathlib import Path

from proof import dumps
from score import cohorts


def code(s):
    compile(s, "<cell>", "exec")
    return dict(
        cell_type="code",
        execution_count=None,
        metadata={},
        outputs=[],
        source=s.splitlines(True),
    )


def make(tag, specs):
    sets = cohorts()
    rows = {
        m: [
            dict(id=r["id"], **{m: r["input"][m]})
            for name, records in sets.items()
            if m != "audit" or name != "bridge"
            for r in records
        ]
        for m in ["translate", "short", "audit"]
    }
    if tag == "Controls":
        rows["native"] = [
            dict(id=r["id"], native=r["input"]["native"]) for r in sets["bridge"]
        ]
        rows["examples"] = json.loads(Path("data/examples.json").read_text())
    raw = dumps(rows).encode()
    enc = base64.b64encode(zlib.compress(raw, 9)).decode()
    cells = [
        dict(
            cell_type="markdown",
            metadata={},
            source=[
                "# Two Worlds · "
                + tag
                + "\nPrivate inference on prompts only. Upload the indicated Adaption checkpoint using Files. Scores and expected answers remain outside this runtime. The ZIP contains each raw answer in question order."
            ],
        ),
        code(f"""import base64,hashlib,zlib,json,shutil,gc
raw=zlib.decompress(base64.b64decode('{enc}'))
assert hashlib.sha256(raw).hexdigest()=='{hashlib.sha256(raw).hexdigest()}'
rows=json.loads(raw)
specs={specs!r}
print({{k:len(v) for k,v in rows.items()}},list(specs))"""),
    ]
    src = (
        Path("reference/cell2.py")
        .read_text()
        .split("batch=32 if")[0]
        .replace(
            '12 if mode == "short" else 320',
            '{"short":12,"translate":160,"audit":320,"native":400}[mode]',
        )
        .replace(
            'print("OUTPUT", name, json.dumps(replies), flush=True)',
            'print("Saved", output, flush=True)',
        )
        .replace(
            "tokenizer.apply_chat_template(",
            """render_native(tokenizer,r[mode]) if mode=="native" else tokenizer.apply_chat_template(""",
        )
    )
    src += """
def render_native(tok,p):
    if tok.chat_template:
        return tok.apply_chat_template([dict(role='user',content=p)], tokenize=False, add_generation_prompt=True)
    return 'USER:\\n'+p+'\\n\\nASSISTANT:\\n'
def bundle():
    shutil.make_archive('tw2-TAG','zip','results')
    print("Bundle ready",flush=True)
batch=32 if torch.cuda.get_device_properties(0).total_memory>36*2**30 else (20 if torch.cuda.get_device_properties(0).total_memory>20*2**30 else 8)
def suite(model,metadata,label):
    for mode in ('translate','short','audit'):
        print(label,mode,flush=True)
        demos=rows['examples'][mode] if label=='three' else []
        run(model,tok,metadata,rows[mode],demos,mode,label,batch=batch)
        bundle()
""".replace("TAG", tag)
    cells.append(code(src))
    if tag == "Controls":
        cells.append(code("suite(base,meta,'plain')\nsuite(base,meta,'three')"))
    attach = Path("reference/cell3.py").read_text()
    attach = attach[attach.index("from peft") : attach.index("tuned,model_meta=attach")]
    cells.append(
        code(
            attach
            + """
for label,(filename,size,sha) in specs.items():
    archive=Path(filename)
    for i in range(360):
        if archive.exists() and archive.stat().st_size==size:break
        if i%24==0:print('Waiting for',filename,flush=True)
        time.sleep(5)
    if not archive.exists() or archive.stat().st_size!=size:raise RuntimeError('Upload incomplete')
    with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    tuned,model_meta=attach(base,meta)
    suite(tuned,model_meta,label)
print('Adapter evaluation complete',flush=True)
"""
        )
    )
    if tag == "Controls":
        cells.append(
            code("""del tuned,base
gc.collect()
torch.cuda.empty_cache()
from transformers import AutoTokenizer,AutoModelForCausalLM
from peft import PeftModel
name='Qwen/Qwen3-4B-Base'
revision='906bfd4b4dc7f14ee4320094d8b41684abff8539'
adapter='Padmini1/adaption_numeric_fact_checker_v3_augm'
version='36daff38e8ec6f1020512c5b57b5136375763c41'
native_tok=AutoTokenizer.from_pretrained(name,revision=revision,token=False,padding_side='left',trust_remote_code=False)
if native_tok.pad_token is None:native_tok.pad_token=native_tok.eos_token
rival_base=AutoModelForCausalLM.from_pretrained(name,revision=revision,token=False,dtype=torch.float16,device_map={'':0},trust_remote_code=False,use_safetensors=True)
rival=PeftModel.from_pretrained(rival_base,adapter,revision=version,token=False,autocast_adapter_dtype=False)
assert any('lora_' in k for k,_ in rival.named_parameters())
rival=rival.merge_and_unload(safe_merge=True).eval()
run(rival,native_tok,dict(name=name,revision=revision,adapter=adapter,adapter_revision=version,precision='fp16',sampling=False,template=bool(native_tok.chat_template)),rows['native'],[],'native','rival',batch=12)
bundle()
print('Controls complete',flush=True)
""")
        )
    nb = dict(
        nbformat=4,
        nbformat_minor=0,
        metadata=dict(
            accelerator="GPU",
            colab=dict(gpuType="A100"),
            kernelspec=dict(name="python3", display_name="Python 3"),
        ),
        cells=cells,
    )
    Path("TwoWorlds-" + tag + ".ipynb").write_text(json.dumps(nb, indent=1))


if __name__ == "__main__":
    make(
        "Controls",
        {
            "incumbent": (
                "adaption_qwen3_5_4b_fact_check_claims_eviden_70648e80.tgz",
                317270698,
                "9d83463557d6c0e30af9543fa65c64b8f1de5de04ef23840a6cc8a63526eabd4",
            )
        },
    )
    if Path("reference/b.json").exists():
        make("Challenger", json.loads(Path("reference/b.json").read_text()))
