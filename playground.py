"""Generate a Colab form from the tested, hash-checked local inference files."""

from pathlib import Path
import hashlib, json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def md(text):
    return dict(cell_type="markdown", metadata={}, source=text.splitlines(True))


def cell(text, form=False):
    compile(text, "<notebook>", "exec")
    return dict(
        cell_type="code",
        execution_count=None,
        outputs=[],
        metadata={"cellView": "form"} if form else {},
        source=text.splitlines(True),
    )


def create():
    nb = dict(
        nbformat=4,
        nbformat_minor=5,
        metadata=dict(
            accelerator="GPU",
            colab={"gpuType": "L4"},
            kernelspec={"name": "python3", "display_name": "Python 3"},
        ),
    )
    paths = [
        "gate.py",
        "editor.py",
        "proof.py",
        "submission/adaption/infer.py",
        "submission/adaption/checkpoint.json",
        "submission/independent/infer.py",
    ]
    sources = {p: Path(p).read_text() for p in paths}
    weights = {
        name: {
            file: sha(Path("submission") / name / file)
            for file in ("adapter_config.json", "adapter_model.safetensors")
        }
        for name in ("adaption", "independent")
    }
    cells = [
        md("""# Two Worlds · Bring a headline

Choose an L4 or other GPU with BF16 support. Use the Files panel to upload both model archives, **Two-Worlds-Adaption.zip** and **Two-Worlds-Companion.zip**. Run setup once. Change the evidence or draft in the last cell and run that cell again. Each inference pass loads two adapters in sequence to limit GPU memory use.

This notebook uses Colab compute and downloads the pinned Qwen base. Use public or fictional material. Nothing is posted to any platform. The evidence below is a fictional example. Results are conditional on faithful translation and exact inputs. Check every figure against the original source."""),
        cell(
            """from pathlib import Path
import importlib.util, hashlib, os, zipfile, subprocess, sys, json
os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"]="1"
import torch
if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
    raise RuntimeError("Choose a GPU with BF16 support.")
subprocess.run([sys.executable,"-m","pip","install","-q","transformers==5.24.1","peft==0.22.0","accelerate>=1.1","safetensors>=0.6","zstandard>=0.22"], check=True)
sources="""
            + repr(sources)
            + """
expected="""
            + repr(weights)
            + """
for name, code in sources.items():
    p=Path("two_worlds_play")/name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(code)
for name, tag in (("adaption","Adaption"),("independent","Companion")):
    with zipfile.ZipFile("Two-Worlds-"+tag+".zip") as archive:
        for file,digest in expected[name].items():
            if archive.namelist().count(file)!=1 or archive.getinfo(file).file_size>400*1024**2:
                raise ValueError("Unexpected model archive")
            with archive.open(file) as src:
                if hashlib.file_digest(src,"sha256").hexdigest()!=digest:
                    raise ValueError("Weight checksum failed")
            archive.extract(file,Path("two_worlds_play/submission")/name)
sys.path.insert(0,str(Path("two_worlds_play").resolve()))
from editor import live,check
print("Both downloads match the evaluated models.")"""
        ),
        cell(
            """# @title Check a numerical claim
evidence = "The share of returning readers rose from 20% to 30%. Both readership totals are unavailable." # @param {type:"string"}
claim = "More readers returned." # @param {type:"string"}
layout = "[earlier total, later total, earlier count, later count]." # @param {type:"string"}
a,b=live(evidence,claim,layout)
result=check(evidence,claim,a,b)
print(result['caution'])
print(json.dumps(result["result"],indent=2,ensure_ascii=False))
print("Unedited Adaption audit",a)
print("Colab extraction",b)""",
            True,
        ),
        md(
            """**Try it.** Replace the final sentence of the evidence with “The readership totals were 500 and 500 respectively.” Then try 1,000 and 500. Compare the proposed decisions with the counts you calculate yourself. For two sets change the layout to the appropriate four cells such as [both, chess only, rowing only, neither]. The independent extraction is shown as reserialized JSON. An alert means the two readings diverge or a validation check failed. Agreement can still be wrong."""
        ),
    ]
    for i, c in enumerate(cells):
        c["id"] = f"tw-{i}"
    nb["cells"] = cells
    Path("TwoWorlds-Playground.ipynb").write_text(json.dumps(nb, indent=1))


if __name__ == "__main__":
    create()
