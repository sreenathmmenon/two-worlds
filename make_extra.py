import json
from pathlib import Path
from verify import read

nb=json.loads(Path("TwoWorlds-Controls.ipynb").read_text())
cell="".join(nb['cells'][2]['source'])
decoder=cell[cell.index("def run("):cell.index("return output")+len("return output")]
assert 'native' in decoder
prompts=[dict(id=r['id'],audit=r["input"]["audit"]) for r in read('data/bridge.jsonl')]
demos=json.loads(Path("data/examples.json").read_text())['audit']
intro="""# Supplemental direct audits. Inputs fixed in data/bridge.jsonl.
from pathlib import Path
import os,gc,json,hashlib,time,shutil
os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"]="1"
import torch
from submission.adaption import infer as a
from submission.independent import infer as b
"""
body="""
def pack():
    shutil.make_archive('tw2-Extra','zip','results')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python assertions.')
    root=Path.cwd()
    os.makedirs('direct_audits',exist_ok=True)
    os.chdir('direct_audits')
    base,tok,meta=a.load_model()
    for label,examples in [('plain',[]),('three',demos)]:
        run(base,tok,meta,rows,examples,'audit',label,batch=12)
        pack()
        torch.cuda.empty_cache()
    tuned,info=a.attach(base,meta,root/'submission/adaption')
    run(tuned,tok,info,rows,[],'audit','incumbent',batch=12)
    pack()
    del tuned,base,tok
    gc.collect()
    torch.cuda.empty_cache()
    tok,tuned=b.load(root/'submission/independent')
    info=dict(meta,adapter_sha256=b.EXPECTED['adapter_model.safetensors'],adapter_config_sha256=b.EXPECTED['adapter_config.json'])
    run(tuned,tok,info,rows,[],'audit','rescue',batch=12)
    pack()
    print('All four supplemental runs complete')
"""
src=intro+decoder+"\nrows="+repr(prompts)+"\ndemos="+repr(demos)+"\n"+body
compile(src,'extra_audit.py','exec')
Path("extra_audit.py").write_text(src)
