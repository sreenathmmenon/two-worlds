from pathlib import Path
import time, hashlib
archive=Path('adaption_qwen3_5_4b_fact_check_claims_eviden_70648e80.tgz')
for step in range(120):
    size=archive.stat().st_size if archive.exists() else 0
    if size==317270698:break
    if step%6==0:print('Transfer bytes',size,flush=True)
    time.sleep(5)
assert size==317270698
with archive.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='9d83463557d6c0e30af9543fa65c64b8f1de5de04ef23840a6cc8a63526eabd4'
print('Archive verified',flush=True)
from peft import LoraConfig, get_peft_model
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
