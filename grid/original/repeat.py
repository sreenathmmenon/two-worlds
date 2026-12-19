from pathlib import Path as P
import json,sys,hashlib,time,os
def read(p):return [json.loads(l) for l in P(p).read_text().splitlines()]
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
assert sha('frozen.json')==P('seal.txt').read_text().split()[0]
for f,h in json.load(open('frozen.json')).items():assert sha(f)==h,f
sys.path[:0]=['../newsroom','..']
from engine import Reader
from mlx.utils import tree_unflatten
from mlx_lm import batch_generate
import mlx.core as mx
mx.set_cache_limit(256*1024**2)
for name in sys.argv[1:]:
 assert name in ['repeat1', 'repeat2', 'repeat17121', 'repeat17122']
 folder=P('../private-replication')/name if name.startswith('repeat') else P('../newsroom/specialist77')
 pin=json.load(open(folder/'checkpoint.json'))['adapter_model.safetensors'] if name.startswith('repeat') else None
 model=Reader(mode='single',single=folder,pinned=pin)
 tag='plain' if name in ('plain','three','matched') else 'specialist'
 model.model.update_modules(tree_unflatten(list(model.layers[tag].items())))
 demo=json.load(open('../data/examples.json'))['translate'] if name=='three' else json.load(open('../publishing/repo/grid/matched.json')) if name=='matched' else []
 print(time.ctime(),name,tag,pin,flush=True)
 def decode(rows,suffix):
  p=P(name+'-'+suffix+'.jsonl')
  prev=read(p) if p.exists() else []
  assert len(prev)==len(rows) or len(prev)%12==0
  assert [r['id'] for r in prev]==[r['id'] for r in rows[:len(prev)]]
  with p.open('a') as f:
   for i in range(len(prev),len(rows),12):
    chunk=rows[i:i+12]
    tokens=[model.tok.encode(model.tok.apply_chat_template(demo+[dict(role='user',content=r['prompt'])],tokenize=False,add_generation_prompt=True,enable_thinking=False),add_special_tokens=False) for r in chunk]
    out=batch_generate(model.model,model.tok,tokens,max_tokens=160)
    for r,v in zip(chunk,out.texts,strict=True): print(json.dumps(dict(id=r['id'],output=v)),file=f)
    f.flush()
    print(time.strftime('%T'),name,suffix,i+len(chunk),'/',len(rows),flush=True)
  return read(p)
 decode(read('questions.jsonl'),'first')
 del model
 import gc
 gc.collect()
 mx.clear_cache()
