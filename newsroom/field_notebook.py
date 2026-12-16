from pathlib import Path
import base64, hashlib, json, zlib

here = Path(__file__).resolve().parent
root = here.parent
nb = json.loads((root / "TwoWorlds-Replicate.ipynb").read_bytes())
cells = nb["cells"]


def source(i):
    return "".join(cells[i]["source"])


def put(i, s):
    if i:
        compile(s, "cell", "exec")
    cells[i]["source"] = s.splitlines(True)


prompts = (here / "field500/prompts.jsonl").read_bytes()
assert (
    hashlib.sha256(prompts).hexdigest()
    == "37e3e85c9e839315736ce4def6c81da5dab55fce0abc568dc6c08594c50443ab"
)
rows = [json.loads(r) for r in prompts.splitlines()]
demos = json.loads((root / "data/examples.json").read_text())
raw = json.dumps(
    dict(
        short=rows,
        translate=rows,
        examples={k: demos[k] for k in ("short", "translate")},
    )
).encode()
put(
    0,
    "# Two Worlds · 500 new claims on World Bank figures\nRun all on L4 or A100. Upload Two-Worlds-Adaption.zip and Two-Worlds-Companion.zip into Files before the baseline finishes. No answer key in this file. Download tw2-Field500.zip at the end.",
)
put(
    1,
    f"""import base64,hashlib,zlib,json,shutil,gc
raw=zlib.decompress(base64.b64decode({base64.b64encode(zlib.compress(raw, 9)).decode()!r}))
assert hashlib.sha256(raw).hexdigest()=={hashlib.sha256(raw).hexdigest()!r}
rows=json.loads(raw)
print(len(rows['short']),'field questions')
""",
)
s = (
    source(2)
    .replace("tw2-Replicate", "tw2-Field500")
    .replace("def load_model():", "def load_model(large=False):")
    .replace(
        'name = "Qwen/Qwen3.5-4B"',
        'name = "Qwen/Qwen3.5-9B" if large else "Qwen/Qwen3.5-4B"',
    )
    .replace(
        'revision = "851',
        'revision = "c202236235762e1c871ad0ccb60c8ee5ba337b9a" if large else "851',
    )
)
s = s.replace(
    "for mode in ('translate','short','audit'):",
    "for mode in (['short'] if label=='incumbent' else ['translate'] if label=='rescue' else ['short','translate']):",
)
s = s.replace("batch=32 if", "batch=40 if").replace(
    "batch=batch)\n        bundle()",
    """batch=batch)
        bundle()""",
)
put(2, s)
put(
    6,
    """del tuned,base
gc.collect()
torch.cuda.empty_cache()
if torch.cuda.get_device_properties(0).total_memory>20*2**30:
    base,tok,meta=load_model(large=True)
    batch=24 if torch.cuda.get_device_properties(0).total_memory>36*2**30 else 6
    suite(base,meta,'large')
else:
    print('9B requires a larger GPU')
bundle()
print('FINISHED')""",
)
(here / "Two-Worlds-Field500.ipynb").write_text(json.dumps(nb, indent=1))
