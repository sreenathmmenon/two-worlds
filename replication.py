"""Re-run the original decoders from release ZIPs without training or exporting."""

from pathlib import Path
import json
from make_notebooks import code


def build():
    nb = json.loads(Path("TwoWorlds-Controls.ipynb").read_text())
    cells = nb["cells"]
    cells[0]["source"] = [
        "# Two Worlds · Repeat the comparisons from saved weights\n",
        "Use a fresh L4 or A100 runtime. Before running, upload Two-Worlds-Adaption.zip and Two-Worlds-Companion.zip through Files. Only prompts and the fixed training demonstrations enter the inference code. No gold answers are embedded. This runs both baselines, both adapters and a public comparison. The results archive is rewritten after each completed mode. Download tw2-Replicate.zip when done. GPU inference can take several hours.\n",
    ]
    cells[1] = code(
        "".join(cells[1]["source"]).split("specs=")[0]
        + """
assert Path('Two-Worlds-Adaption.zip').is_file() and Path('Two-Worlds-Companion.zip').is_file()
print({k:len(v) for k,v in rows.items()})""".replace(
            "assert Path", "from pathlib import Path\nassert Path"
        )
    )
    cells[2] = code(
        "".join(cells[2]["source"]).replace("tw2-Controls", "tw2-Replicate")
    )
    src = "".join(cells[4]["source"])
    adapter = src[src.index("    config=LoraConfig") : src.index("for label,(filename")]
    manifest = json.loads(Path("reference/incumbent.json").read_text())
    rec = json.loads(Path("reference/recovery.json").read_text())
    cells[4] = code(
        src[: src.index("def attach")]
        + """
import zipfile
def files(tag,info):
    directory=Path(tempfile.mkdtemp())
    with zipfile.ZipFile('Two-Worlds-'+tag+'.zip') as z:
        for name in (CONFIG,WEIGHTS):
            assert z.namelist().count(name)==1 and z.getinfo(name).file_size<400*1024**2
            with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==info[name]
            z.extract(name,directory)
    return directory

def attach(base,meta):
    info="""
        + repr(manifest)
        + """
    directory=files('Adaption',info)
"""
        + adapter
        + """
tuned,model_meta=attach(base,meta)
suite(tuned,model_meta,'incumbent')
"""
    )
    third = code(
        """
del tuned,base
gc.collect()
torch.cuda.empty_cache()
from peft import PeftModel
base,tok,meta=load_model()
info="""
        + repr(
            {
                "adapter_config.json": rec["adapter_config_sha256"],
                "adapter_model.safetensors": rec["adapter_sha256"],
            }
        )
        + """
directory=files('Companion',info)
tuned=PeftModel.from_pretrained(base,str(directory),local_files_only=True).eval()
def norm(k):return k.replace('.default.','.')
params={norm(k):w for k,w in tuned.named_parameters() if '.lora_' in k}
with safe_open(str(directory/WEIGHTS),framework='pt',device='cpu') as sf:
    assert params and set(params)=={norm(k) for k in sf.keys()}
    for k in sf.keys():
        p=params[norm(k)]
        assert torch.equal(p.detach().cpu(),sf.get_tensor(k).to(p.dtype))
del p,params
suite(tuned,dict(meta,adapter_sha256=info[WEIGHTS],adapter_config_sha256=info[CONFIG]),'rescue')
"""
    )
    cells.insert(5, third)
    for i, c in enumerate(cells):
        c["id"] = "repeat-" + str(i)
        if i:
            compile("".join(c["source"]), "cell", "exec")
    assert "specs=" not in "".join(cells[1]["source"])
    nb["metadata"]["colab"]["gpuType"] = "L4"
    Path("TwoWorlds-Replicate.ipynb").write_text(json.dumps(nb, indent=1))


if __name__ == "__main__":
    build()
