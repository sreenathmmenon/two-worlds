"""Contingency training on the exact uploaded CSV in a separate private runtime."""

from make_notebooks import code
import base64, json, hashlib, zlib
from pathlib import Path

data = Path("data/TwoWorlds-Proof.csv").read_bytes()
nb = json.loads(Path("TwoWorlds-Controls.ipynb").read_text())
nb["metadata"]["colab"]["gpuType"] = "L4"
c = nb["cells"]
intro = dict(
    cell_type="markdown",
    metadata={},
    source=[
        "# Two Worlds · Independent recovery run\nThe original training-only CSV is embedded in cell 2. Train masked LoRA against the same pinned backbone. Save weights before decoding independent prompts. No answer key is present. This is a separate Colab experiment."
    ],
)
inputs = code(f"""import hashlib,json,zlib,base64,csv,io
from pathlib import Path
training=zlib.decompress(base64.b64decode('{base64.b64encode(zlib.compress(data, 9)).decode()}'))
training_hash=hashlib.sha256(training).hexdigest()
assert training_hash=='f31ba1346d3baa9fe9769d96094c4fb99663868ff93619779fbc3c015ab2d6ec'
examples=list(csv.DictReader(io.StringIO(training.decode())))
assert len(examples)==2520
print('Training CSV verified',len(examples))""")
model = "".join(c[2]["source"]).replace("tw2-Controls", "tw2-Rescue")
model = model.replace(
    "base,tok,meta=load_model()",
    """import torch
print(torch.cuda.get_device_name(),torch.cuda.get_device_capability(),flush=True)
if torch.cuda.get_device_capability()[0]<8: raise RuntimeError("Choose a GPU with native BF16 for training")
base,tok,meta=load_model()""",
)
prep = code("""from peft import LoraConfig,get_peft_model
from torch.nn.utils.rnn import pad_sequence
import math,random,time
from transformers import get_cosine_schedule_with_warmup
import numpy as np
random.seed(20261215)
np.random.seed(20261215)
torch.manual_seed(20261215)
def tokenize_pair(row):
    user=[dict(role="user",content=row['prompt'])]
    start=tok.apply_chat_template(user,tokenize=False,add_generation_prompt=True,enable_thinking=False)
    x=tok.encode(start,add_special_tokens=False)
    y=tok.encode(row['completion'],add_special_tokens=False)+[tok.eos_token_id]
    return torch.tensor(x+y),torch.tensor([-100]*len(x)+y)
dataset=[tokenize_pair(row) for row in examples]
lengths=[len(x) for x,y in dataset]
assert max(lengths)<1024
print('Sequence lengths',min(lengths),max(lengths),sum(lengths),flush=True)
config=LoraConfig(r=16,lora_alpha=32,lora_dropout=0.0,task_type="CAUSAL_LM",target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'],bias="none")
tuned=get_peft_model(base,config)
tuned.print_trainable_parameters()
tuned.config.use_cache=False
tuned.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
tuned.enable_input_require_grads()
capacity=torch.cuda.get_device_properties(0).total_memory/2**30
micro=16 if capacity>60 else 8 if capacity>32 else 4
accum=32//micro
epochs=3
blocks=sorted(range(len(dataset)),key=lambda i:lengths[i])
buckets=[blocks[j:j+32] for j in range(0,len(blocks),32)]
params=[p for p in tuned.parameters() if p.requires_grad]
opt=torch.optim.AdamW(params,lr=1e-4,weight_decay=.01,fused=True)
sched=get_cosine_schedule_with_warmup(opt,num_warmup_steps=15,num_training_steps=len(buckets)*epochs)
print('GPU GiB',capacity,'Microbatch',micro,'Steps',len(buckets)*epochs,flush=True)
""")
train = code("""import zipfile, shutil, gc
if sched.last_epoch == 0:
    logs=[]
    start=time.monotonic()
else:
    assert sched.last_epoch==len(logs)==len(buckets)
    shutil.make_archive('tw2-weights','zip',folder)
    print('Resuming after',len(logs),'completed optimizer steps',flush=True)
tuned.train()
for epoch in range(len(logs)//len(buckets),epochs):
    random.shuffle(buckets)
    for block in buckets:
        opt.zero_grad(set_to_none=True)
        batchloss=0.
        targets=sum(int((dataset[j][1]!=-100).sum()) for j in block)
        for pos in range(0,len(block),micro):
            xs,ys=zip(*(dataset[j] for j in block[pos:pos+micro]))
            input_ids=pad_sequence(xs,batch_first=True,padding_value=tok.pad_token_id).cuda()
            labels=pad_sequence(ys,batch_first=True,padding_value=-100).cuda()
            mask=(torch.arange(input_ids.shape[1])[None,:]<torch.tensor([len(x) for x in xs])[:,None]).long().cuda()
            with torch.autocast(device_type='cuda',dtype=torch.bfloat16):
                loss=tuned(input_ids=input_ids,attention_mask=mask,labels=labels,use_cache=False).loss
                loss=loss*(labels!=-100).sum()/targets
            loss.backward()
            batchloss+=loss.item()
        norm=torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True)
        opt.step()
        sched.step()
        logs.append(dict(epoch=epoch+1,loss=batchloss,grad=float(norm),lr=sched.get_last_lr()[0],seconds=round(time.monotonic()-start,1)))
        if len(logs)%10==0 or len(logs)==1:print(len(logs),logs[-1],flush=True)
    folder=Path('rescue')
    tuned.save_pretrained(folder,safe_serialization=True)
    (folder/'recipe.json').write_text(json.dumps(dict(meta=meta,hash=training_hash,epoch=epoch+1,logs=logs)))
    shutil.make_archive('tw2-weights','zip',folder)
    print("Saved epoch",epoch+1,flush=True)
del opt,sched,params,loss,input_ids,labels,mask
gc.collect()
torch.cuda.empty_cache()
tuned.gradient_checkpointing_disable()
tuned.config.use_cache=True
tuned.eval()
def digest(f):
    with Path(f).open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
model_meta=dict(meta,adapter_sha256=digest('rescue/adapter_model.safetensors'),adapter_config_sha256=digest('rescue/adapter_config.json'),training_csv=training_hash)
print("Recovery training complete",model_meta,flush=True)
""")
evalcode = code("""suite(tuned,model_meta,'rescue')
print('Recovery evaluation complete',flush=True)""")
nb["cells"] = [intro, inputs, code(model), prep, train, c[1], evalcode]
Path("TwoWorlds-Recovery.ipynb").write_text(json.dumps(nb, indent=1))
