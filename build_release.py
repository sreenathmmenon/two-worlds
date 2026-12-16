"""Emit a Run A loader from the same attach code exercised in the controls notebook."""

from pathlib import Path
import json, shutil
from package_adapter import parts

dest = Path("submission/adaption")
checkpoint, body = parts()
src = Path("reference/cell2.py").read_text().split("def run(")[0]
src = src[: src.index("    if (")] + src[src.index("    import torch") :]
src = src.replace(
    '"""Greedy Two Worlds inference. Only prompts and training demonstrations enter this file."""',
    '"""Two Worlds A • load the original Adaption adapter for direct audits."""',
)
src += (
    """\nimport argparse
import tempfile
from peft import LoraConfig,get_peft_model
import torch
from safetensors import safe_open
from proof import AUDIT
"""
    + checkpoint
    + """
def attach(base,meta,directory):
    info=json.loads(Path(__file__).with_name("checkpoint.json").read_text())
    for file in [CONFIG,WEIGHTS]:
        with (directory/file).open("rb") as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=info[file]:
                raise ValueError("Checkpoint hash mismatch")
"""
    + body
    + """
def ask(tok,model,evidence,claim,layout):
    text=AUDIT+layout+'\\nEvidence: '+evidence+'\\nClaim: '+claim
    prompt=tok.apply_chat_template([dict(role='user',content=text)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
    x=tok(prompt,return_tensors="pt",add_special_tokens=False).to(model.device)
    if x.input_ids.shape[1]>4096:raise ValueError('Choose a short, relevant excerpt.')
    with torch.inference_mode():
        out=model.generate(**x,do_sample=False,max_new_tokens=320,pad_token_id=tok.pad_token_id)
    return tok.decode(out[0,x.input_ids.shape[1]:],skip_special_tokens=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,default=Path(__file__).parent)
    p.add_argument('--evidence',required=True)
    p.add_argument('--claim',required=True)
    p.add_argument('--layout',default='[earlier total, later total, earlier count, later count].')
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Enable Python assertions.')
    base,tok,meta=load_model()
    with tempfile.TemporaryDirectory() as tmp:
        root=args.weights
        if root.is_file():
            import zstandard
            with root.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!='9d83463557d6c0e30af9543fa65c64b8f1de5de04ef23840a6cc8a63526eabd4':raise ValueError('Archive mismatch')
            with root.open('rb') as src,(Path(tmp)/'weights.tar').open('wb') as dst:
                zstandard.ZstdDecompressor().copy_stream(src,dst)
            root=Path(tmp)
            extract_adapter(root/'weights.tar',root)
        model,_=attach(base,meta,root)
    print(ask(tok,model,args.evidence,args.claim,args.layout))
if __name__=='__main__':main()
"""
)
compile(src, "infer.py", "exec")
(dest / "infer.py").write_text(src)
shutil.copy("proof.py", dest)
shutil.copy("reference/incumbent.json", dest / "checkpoint.json")
(dest / "requirements.txt").write_text(
    Path("submission/independent/requirements.txt").read_text() + "zstandard>=0.22\n"
)
